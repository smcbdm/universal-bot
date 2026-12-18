"""Redis Streams worker. External Meta writes are intentionally not implemented here."""
import asyncio
import logging
import os
from sqlalchemy import select
from app.database import SessionLocal
from app.models import Job, JobStatus, ContentItem, SourceRecord, MediaRights
from app.queue import redis_client, ensure_consumer_group, STREAM, GROUP

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("universal_bot.worker")
CONSUMER = os.getenv("WORKER_NAME", "worker-1")

def process_job(job_id: int, job_type: str) -> None:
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
        elif job_type == "research.request":
            job.status = JobStatus.BLOCKED
            job.last_error_code = "research_provider_not_configured"
        else:
            job.status = JobStatus.BLOCKED
            job.last_error_code = "unsupported_job_type"
        db.commit()
    except Exception:
        db.rollback()
        logger.exception("Job processing failed; job_id=%s", job_id)
        raise
    finally:
        db.close()

async def run_worker():
    client = redis_client()
    await ensure_consumer_group(client)
    logger.info("Worker started: %s", CONSUMER)
    try:
        while True:
            # Reclaim messages abandoned by a worker for at least one minute.
            cursor = "0-0"
            claimed = await client.xautoclaim(STREAM, GROUP, CONSUMER, min_idle_time=60000,
                                               start_id=cursor, count=10)
            for message_id, fields in claimed[1]:
                try:
                    process_job(int(fields["job_id"]), fields["job_type"])
                    await client.xack(STREAM, GROUP, message_id)
                except Exception:
                    logger.exception("Reclaimed message failed; message_id=%s", message_id)
            batches = await client.xreadgroup(GROUP, CONSUMER, {STREAM: ">"}, count=10, block=5000)
            for _, messages in batches:
                for message_id, fields in messages:
                    try:
                        process_job(int(fields["job_id"]), fields["job_type"])
                        await client.xack(STREAM, GROUP, message_id)
                    except Exception:
                        logger.exception("Message processing error; message_id=%s", message_id)
    finally:
        await client.aclose()

if __name__ == "__main__":
    asyncio.run(run_worker())
