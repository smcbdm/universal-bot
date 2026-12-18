"""Redis Streams worker for research, AI drafts, guarded publishing and interactions."""
import asyncio
import logging
import os
import hashlib
from datetime import datetime, timedelta, timezone
from sqlalchemy import select
from app.database import SessionLocal
from app.config import get_settings
from app.models import Job, JobStatus, ContentItem, SourceRecord, MediaRights, WebhookEvent, Asset, AssetType, MetaToken, SystemControl, InteractionAction, ProfilePost, PageStrategy, Publication
from app.queue import redis_client, ensure_consumer_group, enqueue_job, STREAM, GROUP
from app.search_provider import SearXNGProvider, SearchProviderError
from app.services.publisher import publish_approved_post, PublicationBlocked, PublicationUncertain
from app.ai_provider import ChatCompletionsProvider, AIProviderError
from app.services.content import content_fingerprint
from app.services.interactions import create_page_comment, InteractionBlocked, InteractionUncertain
from app.meta_client import MetaGraphClient, MetaAPIError, MetaTransportError
from app.token_vault import decrypt_token

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("universal_bot.worker")
CONSUMER = os.getenv("WORKER_NAME", "worker-1")
MAX_ATTEMPTS = 5

async def process_job(job_id: int, job_type: str) -> None:
    db = SessionLocal()
    follow_up_job_id = None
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
        elif job_type == "meta.user_feed_event":
            event_id = int(job.payload.get("event_id", 0))
            event = db.get(WebhookEvent, event_id)
            if not event:
                job.status = JobStatus.BLOCKED
                job.last_error_code = "webhook_event_not_found"
            else:
                saved = 0
                for entry in event.payload.get("entry", []):
                    profile_id = str(entry.get("id", ""))
                    profile_token = db.scalar(select(MetaToken).where(
                        MetaToken.asset_external_id == profile_id, MetaToken.token_type == "user"))
                    if not profile_token or "user_posts" not in set(profile_token.granted_scopes or []):
                        job.status = JobStatus.BLOCKED
                        job.last_error_code = "user_posts_permission_missing"
                        break
                    token = decrypt_token(profile_token.token_ciphertext)
                    for change in entry.get("changes", []):
                        if change.get("field") != "feed":
                            continue
                        value = change.get("value", {})
                        post_id = str(value.get("post_id") or value.get("id") or value.get("object_id") or change.get("id") or "")
                        if not post_id:
                            continue
                        existing = db.scalar(select(ProfilePost).where(ProfilePost.platform_post_id == post_id))
                        if existing:
                            continue
                        try:
                            details = await MetaGraphClient(token).get(post_id, {
                                "fields": "id,message,permalink_url,created_time"})
                        except (MetaAPIError, MetaTransportError):
                            continue
                        created_at = None
                        raw_created = details.get("created_time")
                        if raw_created:
                            try:
                                created_at = datetime.fromisoformat(str(raw_created).replace("Z", "+00:00"))
                            except ValueError:
                                created_at = None
                        db.add(ProfilePost(profile_external_id=profile_id,
                            platform_post_id=str(details.get("id", post_id)),
                            message=str(details.get("message", "")),
                            permalink_url=str(details.get("permalink_url", "")),
                            platform_created_at=created_at, source_event_id=event.id,
                            status="captured"))
                        saved += 1
                if job.status != JobStatus.BLOCKED:
                    event.status = "processed"
                    event.processed_at = datetime.now(timezone.utc)
                    job.payload = {**job.payload, "profile_posts_saved": saved}
                    job.status = JobStatus.SUCCEEDED
                    job.last_error_code = ""
        elif job_type == "meta.feed_event":
            event_id = int(job.payload.get("event_id", 0))
            event = db.get(WebhookEvent, event_id)
            if not event:
                job.status = JobStatus.BLOCKED
                job.last_error_code = "webhook_event_not_found"
            else:
                generated = 0
                control = db.get(SystemControl, 1)
                if (control and not control.emergency_stop and control.automation_enabled and
                    control.interaction_enabled and get_settings().global_automation_enabled and
                    get_settings().interaction_enabled):
                    for entry in event.payload.get("entry", []):
                        target = db.scalar(select(Asset).where(
                            Asset.external_id == str(entry.get("id", "")),
                            Asset.asset_type == AssetType.PAGE, Asset.is_enabled.is_(True)))
                        if not target:
                            continue
                        target_token = db.scalar(select(MetaToken).where(
                            MetaToken.asset_external_id == target.external_id))
                        if (not target_token or "MODERATE" not in set(target_token.page_tasks or []) or
                            "pages_manage_engagement" not in set(target_token.granted_scopes or [])):
                            continue
                        owner_id = (target.permission_snapshot or {}).get("connected_user_id")
                        if not owner_id:
                            continue
                        source_pages = db.scalars(select(Asset).where(
                            Asset.asset_type == AssetType.PAGE, Asset.is_enabled.is_(True),
                            Asset.external_id != target.external_id)).all()
                        eligible = []
                        for source in source_pages:
                            if (source.permission_snapshot or {}).get("connected_user_id") != owner_id:
                                continue
                            source_token = db.scalar(select(MetaToken).where(
                                MetaToken.asset_external_id == source.external_id))
                            if (source_token and "pages_manage_engagement" in set(source_token.granted_scopes or [])
                                and "MODERATE" in set(source_token.page_tasks or [])
                                and "MODERATE" in set(target_token.page_tasks or [])):
                                eligible.append(source)
                        if not eligible:
                            continue
                        for change in entry.get("changes", []):
                            value = change.get("value", {})
                            if change.get("field") != "feed" or value.get("item") != "post" or value.get("verb") != "add":
                                continue
                            post_id = str(value.get("post_id", ""))
                            post_text = str(value.get("message", "")).strip()
                            if not post_id.startswith(target.external_id + "_") or len(post_text) < 20:
                                continue
                            source = eligible[int(hashlib.sha256(post_id.encode()).hexdigest(), 16) % len(eligible)]
                            try:
                                suggestion = await ChatCompletionsProvider().draft_comment(
                                    post_message=post_text, source_page_name=source.name,
                                    target_page_name=target.name)
                            except AIProviderError:
                                continue
                            if suggestion["skip"]:
                                continue
                            key = hashlib.sha256(f"{source.external_id}:{post_id}".encode()).hexdigest()
                            exists = db.scalar(select(InteractionAction).where(
                                InteractionAction.idempotency_key == key))
                            if exists:
                                continue
                            comment_job = Job(job_type="comment.create",
                                payload={"source_asset_id": source.id, "target_asset_id": target.id,
                                         "target_post_id": post_id, "message": suggestion["comment"]},
                                idempotency_key=f"comment:{key}", status=JobStatus.QUEUED)
                            db.add(comment_job)
                            db.flush()
                            try:
                                await enqueue_job(comment_job.id, comment_job.job_type)
                            except Exception:
                                comment_job.status = JobStatus.RETRY_WAIT
                                comment_job.last_error_code = "queue_unavailable"
                            generated += 1
                event.status = "processed"
                event.processed_at = datetime.now(timezone.utc)
                job.payload = {**job.payload, "comment_jobs_created": generated}
                job.status = JobStatus.SUCCEEDED
                job.last_error_code = ""
        elif job_type == "comment.create":
            try:
                action = await create_page_comment(db,
                    source_asset_id=int(job.payload["source_asset_id"]),
                    target_asset_id=int(job.payload["target_asset_id"]),
                    target_post_id=str(job.payload["target_post_id"]),
                    message=str(job.payload["message"]))
                job.status = JobStatus.SUCCEEDED
                job.payload = {**job.payload, "interaction_id": action.id,
                               "platform_action_id": action.platform_action_id}
                job.last_error_code = ""
            except InteractionBlocked as exc:
                job.status = JobStatus.BLOCKED
                job.last_error_code = str(exc)[:64]
            except InteractionUncertain as exc:
                job.status = JobStatus.FAILED
                job.last_error_code = str(exc)[:64]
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
                    target_asset = db.get(Asset, int(job.payload["target_asset_id"])) if job.payload.get("target_asset_id") else None
                    strategy = db.scalar(select(PageStrategy).where(
                        PageStrategy.asset_external_id == target_asset.external_id)) if target_asset else None
                    editorial_context = ({
                        "role": strategy.editorial_role, "audience": strategy.audience,
                        "tone": strategy.tone, "topics": strategy.topics,
                        "prohibited_topics": strategy.prohibited_topics
                    } if strategy else {})
                    draft = await ChatCompletionsProvider().draft_content(
                        query=str(job.payload.get("query", "")), sources=source_data,
                        editorial_context=editorial_context)
                    item = ContentItem(title=draft["title"], body=draft["body"],
                        source_ids=[row.id for row in source_rows], media_right_ids=[],
                        evidence_map=draft["evidence_map"],
                        target_asset_ids=[target_asset.external_id] if target_asset else [],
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
            source_ids = []
            for result in results:
                existing = db.scalar(select(SourceRecord).where(SourceRecord.canonical_url == result["canonical_url"]))
                if existing:
                    source_ids.append(existing.id)
                    continue
                row = SourceRecord(url=result["url"], canonical_url=result["canonical_url"],
                    title=result["title"], publisher=result["publisher"], author="",
                    verification={"status": "unverified", "search_query": query,
                                  "snippet": result["content"]})
                db.add(row)
                db.flush()
                source_ids.append(row.id)
                inserted += 1
            job.status = JobStatus.SUCCEEDED if source_ids else JobStatus.BLOCKED
            job.last_error_code = "" if source_ids else "no_search_results"
            job.payload = {**job.payload, "results_saved": inserted, "source_ids": source_ids}
            if source_ids and job.payload.get("auto_draft"):
                draft_job = Job(job_type="content.draft",
                    payload={"query": query, "source_ids": source_ids,
                             "target_asset_id": job.payload.get("target_asset_id")},
                    idempotency_key=f"research-draft:{job.id}", status=JobStatus.QUEUED)
                db.add(draft_job)
                db.flush()
                follow_up_job_id = draft_job.id
                job.payload = {**job.payload, "draft_job_id": draft_job.id}
        else:
            job.status = JobStatus.BLOCKED
            job.last_error_code = "unsupported_job_type"
        db.commit()
        if follow_up_job_id:
            try:
                await enqueue_job(follow_up_job_id, "content.draft")
            except Exception:
                follow_up = db.get(Job, follow_up_job_id)
                if follow_up:
                    follow_up.status = JobStatus.RETRY_WAIT
                    follow_up.last_error_code = "queue_unavailable"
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

async def dispatch_due_jobs():
    db = SessionLocal()
    dispatch_ids = []
    try:
        now = datetime.now(timezone.utc)
        settings = get_settings()
        due = db.scalars(select(Job).where(
            Job.status.in_([JobStatus.PENDING, JobStatus.RETRY_WAIT, JobStatus.QUEUED]),
            Job.scheduled_for.is_not(None), Job.scheduled_for <= now
        ).order_by(Job.scheduled_for).limit(20)).all()
        queue_retries = db.scalars(select(Job).where(
            Job.status == JobStatus.RETRY_WAIT, Job.last_error_code == "queue_unavailable",
            Job.scheduled_for.is_(None)).order_by(Job.created_at).limit(20)).all()
        due.extend(queue_retries)
        for job in due:
            job.status = JobStatus.QUEUED
            dispatch_ids.append((job.id, job.job_type))

        control = db.get(SystemControl, 1)
        automation_allowed = bool(settings.global_automation_enabled and control and
            control.automation_enabled and not control.emergency_stop)
        if automation_allowed:
            strategies = db.scalars(select(PageStrategy).where(PageStrategy.is_enabled.is_(True))).all()
            for strategy in strategies:
                asset = db.scalar(select(Asset).where(
                    Asset.external_id == strategy.asset_external_id,
                    Asset.asset_type == AssetType.PAGE, Asset.is_enabled.is_(True)))
                if not asset:
                    continue
                if not strategy.next_research_at or strategy.next_research_at <= now:
                    slot = strategy.next_research_at.isoformat() if strategy.next_research_at else now.isoformat()
                    for index, topic in enumerate((strategy.topics or [])[:5]):
                        query = " ".join([topic, *(strategy.keywords or [])]).strip()
                        key_hash = hashlib.sha256(f"{strategy.id}:{slot}:{index}".encode()).hexdigest()
                        idempotency = f"strategy-research:{key_hash}"
                        existing = db.scalar(select(Job).where(Job.idempotency_key == idempotency))
                        if existing:
                            continue
                        job = Job(job_type="research.request",
                            payload={"query": query, "target_asset_id": asset.id,
                                     "auto_draft": True, "strategy_id": strategy.id},
                            idempotency_key=idempotency, status=JobStatus.QUEUED)
                        db.add(job)
                        db.flush()
                        dispatch_ids.append((job.id, job.job_type))
                    strategy.next_research_at = now + timedelta(hours=strategy.research_interval_hours)

                if (strategy.auto_publish and settings.publishing_enabled and control.publishing_enabled and
                    (not strategy.next_publish_at or strategy.next_publish_at <= now)):
                    candidates = db.scalars(select(ContentItem).where(
                        ContentItem.status == "approved").order_by(ContentItem.updated_at.desc()).limit(100)).all()
                    selected = None
                    for candidate in candidates:
                        if asset.external_id not in (candidate.target_asset_ids or []):
                            continue
                        previous = db.scalar(select(Publication).where(
                            Publication.asset_external_id == asset.external_id,
                            Publication.content_id == candidate.id))
                        if not previous:
                            selected = candidate
                            break
                    if selected:
                        key_hash = hashlib.sha256(
                            f"{strategy.id}:{asset.external_id}:{selected.id}:{now.date().isoformat()}".encode()
                        ).hexdigest()
                        idempotency = f"strategy-publish:{key_hash}"
                        existing = db.scalar(select(Job).where(Job.idempotency_key == idempotency))
                        if not existing:
                            job = Job(job_type="publish.content",
                                payload={"asset_id": asset.id, "content_id": selected.id},
                                idempotency_key=idempotency, status=JobStatus.PENDING,
                                scheduled_for=now)
                            db.add(job)
                            db.flush()
                    strategy.next_publish_at = now + timedelta(hours=strategy.post_interval_hours)
        db.commit()
        for job_id, job_type in dispatch_ids:
            try:
                await enqueue_job(job_id, job_type)
            except Exception:
                failed = db.get(Job, job_id)
                if failed:
                    failed.status = JobStatus.RETRY_WAIT
                    failed.last_error_code = "queue_unavailable"
                    db.commit()
    except Exception:
        db.rollback()
        logger.exception("Scheduler dispatch failed")
    finally:
        db.close()

async def run_worker():
    client = redis_client()
    await ensure_consumer_group(client)
    logger.info("Worker started: %s", CONSUMER)
    try:
        last_schedule_scan = 0.0
        while True:
            now_monotonic = asyncio.get_running_loop().time()
            await client.set("worker:heartbeat", datetime.now(timezone.utc).isoformat(), ex=90)
            if now_monotonic - last_schedule_scan >= 10:
                await dispatch_due_jobs()
                last_schedule_scan = now_monotonic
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
