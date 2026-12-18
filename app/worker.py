"""Redis Streams worker. External Meta writes are intentionally not implemented here."""
import asyncio
import logging
import os
from sqlalchemy import select
from app.database import SessionLocal
from app.models import Job, JobStatus, ContentItem, SourceRecord, MediaRights, WebhookEvent
from app.queue import redis_client, ensure_consumer_group, STREAM, GROUP
from app.search_provider import SearXNGProvider, SearchProviderError
from app.services.publisher import publish_approved_text_post, PublicationBlocked, PublicationUncertain
from app.ai_provider import ChatCompletionsProvider, AIProviderError
from app.services.content import content_fingerprint

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("universal_bot.worker")
CONSUMER = os.getenv("WORKER_NAME", "worker-1")
MAX_ATTEMPTS = 5

async def process_job(job_id: int, job_type: str) -> None:
    db = SessionLocal()
    try:
        job = db.get(Job, job_id)
        if not job or job.status in {JobStatus.SUCCEEDED, JobStatus.BLOCKED}:
            return
        job.status = JobStatus.RUNNING
        job.attempts += 1
        db.commit()
        if job_type == "content.validate":
            content_id = int(job.payload.get("content_id", 0))
            item = db.get(ContentItem, content_id)
            if not item:
                job.status = JobStatus.BLOCKED
                job.last_error_code = "content_not_found"
            else:
                sources = db.scalars(select(SourceRecord).where(SourceRecord.id.in_(item.source_ids))).all()
                rights = db.scalars(select(MediaRights).where(MediaRights.id.in_(item.media_right_ids))).all() if item.media_right_ids else []
                if not sources or any((s.verification or {}).get("status") != "corroborated" for s in sources):
                    job.status = JobStatus.BLOCKED
                    job.last_error_code = "sources_not_corroborated"
                elif len(rights) != len(item.media_right_ids) or any(not r.approved_for_publication for r in rights):
                    job.status = JobStatus.BLOCKED
                    job.last_error_code = "media_rights_not_approved"
                else:
                    item.status = "ready_for_review"
                    job.status = JobStatus.SUCCEEDED
                    job.last_error_code = ""
        elif job_type == "meta.feed_event":
            event_id = int(job.payload.get("event_id", 0))
            event = db.get(WebhookEvent, event_id)
            if not event:
                job.status = JobStatus.BLOCKED
                job.last_error_code = "webhook_event_not_found"
            else:
                entries = event.payload.get("entry", [])
                feed_changes = sum(1 for entry in entries for change in entry.get("changes", [])
                                   if change.get("field") == "feed")
                event.status = "processed"
                event.processed_at = __import__("datetime").datetime.now(__import__("datetime").timezone.utc)
                job.payload = {**job.payload, "feed_changes": feed_changes}
                job.status = JobStatus.SUCCEEDED
                job.last_error_code = ""
        elif job_type == "content.draft":
            source_ids = job.payload.get("source_ids", [])
            source_rows = db.scalars(select(SourceRecord).where(SourceRecord.id.in_(source_ids))).all() if source_ids else []
            if not source_ids or len(source_rows) != len(set(source_ids)):
                job.status = JobStatus.BLOCKED
                job.last_error_code = "source_records_missing"
            else:
                source_data = [{"id": row.id, "url": row.url, "title": row.title,
                    "publisher": row.publisher, "snippet": (row.verification or {}).get("snippet", "")}
                    for row in source_rows]
                try:
                    draft = await ChatCompletionsProvider().draft_content(
                        query=str(job.payload.get("query", "")), sources=source_data)
                    item = ContentItem(title=draft["title"], body=draft["body"],
                        source_ids=[row.id for row in source_rows], media_right_ids=[],
                        evidence_map=draft["evidence_map"],
                        content_hash=content_fingerprint(draft["title"], draft["body"]),
                        status="draft")
                    db.add(item)
                    db.flush()
                    job.payload = {**job.payload, "content_id": item.id}
                    job.status = JobStatus.SUCCEEDED
                    job.last_error_code = ""
                except AIProviderError as exc:
                    job.status = JobStatus.BLOCKED
                    job.last_error_code = str(exc)[:64]
        elif job_type == "publish.content":
            try:
                publication = await publish_approved_text_post(db,
                    asset_id=int(job.payload["asset_id"]), content_id=int(job.payload["content_id"]))
                job.status = JobStatus.SUCCEEDED
                job.last_error_code = ""
                job.payload = {**job.payload, "publication_id": publication.id,
                               "platform_post_id": publication.platform_post_id}
            except PublicationBlocked as exc:
                job.status = JobStatus.BLOCKED
                job.last_error_code = str(exc)[:64]
            except PublicationUncertain as exc:
                job.status = JobStatus.FAILED
                job.last_error_code = str(exc)[:64]
        elif job_type == "research.request":
            query = str(job.payload.get("query", "")).strip()
            try:
                results = await SearXNGProvider().search(query, limit=10)
            except SearchProviderError as exc:
                job.status = JobStatus.BLOCKED
                job.last_error_code = str(exc)[:64]
                db.commit()
                return
            inserted = 0
            for result in results:
                existing = db.scalar(select(SourceRecord).where(SourceRecord.canonical_url == result["canonical_url"]))
                if existing:
                    continue
                db.add(SourceRecord(url=result["url"], canonical_url=result["canonical_url"],
                    title=result["title"], publisher=result["publisher"], author="",
                    verification={"status": "unverified", "search_query": query,
                                  "snippet": result["content"]}))
                inserted += 1
            job.status = JobStatus.SUCCEEDED if inserted else JobStatus.BLOCKED
            job.last_error_code = "" if inserted else "no_new_search_results"
            job.payload = {**job.payload, "results_saved": inserted}
        else:
            job.status = JobStatus.BLOCKED
            job.last_error_code = "unsupported_job_type"
        db.commit()
    except Exception:
        db.rollback()
        logger.exception("Job processing failed; job_id=%s", job_id)
        failed_job = db.get(Job, job_id)
        if failed_job:
            if failed_job.attempts >= MAX_ATTEMPTS:
                failed_job.status = JobStatus.FAILED
                failed_job.last_error_code = "worker_max_attempts"
                db.commit()
                return
            failed_job.status = JobStatus.RETRY_WAIT
            failed_job.last_error_code = "worker_transient_error"
            db.commit()
        raise
    finally:
        db.close()

async def run_worker():
    client = redis_client()
    await ensure_consumer_group(client)
    logger.info("Worker started: %s", CONSUMER)
    try:
        while True:
            claimed = await client.xautoclaim(STREAM, GROUP, CONSUMER,
                min_idle_time=60000, start_id="0-0", count=10)
            for message_id, fields in claimed[1]:
                try:
                    await process_job(int(fields["job_id"]), fields["job_type"])
                    await client.xack(STREAM, GROUP, message_id)
                except Exception:
                    logger.exception("Reclaimed message failed; message_id=%s", message_id)
            batches = await client.xreadgroup(GROUP, CONSUMER, {STREAM: ">"}, count=10, block=5000)
            for _, messages in batches:
                for message_id, fields in messages:
                    try:
                        await process_job(int(fields["job_id"]), fields["job_type"])
                        await client.xack(STREAM, GROUP, message_id)
                    except Exception:
                        logger.exception("Message processing error; message_id=%s", message_id)
    finally:
        await client.aclose()

if __name__ == "__main__":
    asyncio.run(run_worker())
