import hashlib
from sqlalchemy import select, func
from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
import httpx
from app.config import get_settings
from app.models import Asset, ContentItem, SourceRecord, MediaRights, MetaToken, Publication, AuditLog, SystemControl
from app.meta_client import MetaGraphClient, MetaAPIError, MetaTransportError
from app.token_vault import decrypt_token
from app.policy import can_publish

class PublicationBlocked(RuntimeError):
    pass

class PublicationUncertain(RuntimeError):
    pass

async def publish_approved_text_post(db: Session, *, asset_id: int, content_id: int) -> Publication:
    settings = get_settings()
    control = db.get(SystemControl, 1)
    if (not settings.global_automation_enabled or not settings.publishing_enabled or
        not control or control.emergency_stop or not control.automation_enabled or not control.publishing_enabled):
        raise PublicationBlocked("publishing_disabled")
    asset = db.get(Asset, asset_id)
    item = db.get(ContentItem, content_id)
    if not asset or not item:
        raise PublicationBlocked("asset_or_content_not_found")
    if item.target_asset_ids and asset.external_id not in item.target_asset_ids:
        raise PublicationBlocked("content_target_page_mismatch")
    sources = db.scalars(select(SourceRecord).where(SourceRecord.id.in_(item.source_ids))).all()
    rights = db.scalars(select(MediaRights).where(MediaRights.id.in_(item.media_right_ids))).all() if item.media_right_ids else []
    sources_ok = len(sources) == len(item.source_ids) and bool(sources) and all(
        (source.verification or {}).get("status") == "corroborated" for source in sources)
    rights_ok = len(rights) == len(item.media_right_ids) and all(
        right.approved_for_publication for right in rights)
    decision = can_publish(asset_type=asset.asset_type.value, asset_enabled=asset.is_enabled,
        publishing_enabled=True, content_status=item.status, sources_verified=sources_ok,
        media_rights_ok=rights_ok)
    if not decision.allowed:
        raise PublicationBlocked(decision.reason)
    if len(rights) > 1:
        raise PublicationBlocked("multiple_photo_assets_not_supported")
    token_row = db.scalar(select(MetaToken).where(MetaToken.asset_external_id == asset.external_id))
    if not token_row or token_row.token_type != "page":
        raise PublicationBlocked("page_token_missing")
    required_scopes = {"pages_manage_posts", "pages_read_engagement", "pages_show_list"}
    if not required_scopes.issubset(set(token_row.granted_scopes or [])):
        raise PublicationBlocked("required_page_permissions_missing")
    if "CREATE_CONTENT" not in set(token_row.page_tasks or []):
        raise PublicationBlocked("page_create_content_task_missing")
    key = hashlib.sha256(f"{asset.external_id}:{item.id}".encode()).hexdigest()
    previous = db.scalar(select(Publication).where(Publication.idempotency_key == key))
    if previous:
        if previous.status == "published":
            return previous
        raise PublicationUncertain("publication_attempt_already_exists_do_not_retry")
    daily_count = db.scalar(select(func.count()).select_from(Publication).where(
        Publication.asset_external_id == asset.external_id,
        Publication.created_at >= datetime.now(timezone.utc) - timedelta(hours=24),
        Publication.status.in_(["submitting", "published", "uncertain"]))) or 0
    if daily_count >= 10:
        raise PublicationBlocked("daily_page_publish_limit_reached")
    publication = Publication(idempotency_key=key, content_id=item.id,
        asset_external_id=asset.external_id, status="submitting",
        platform_post_id="", error_code="")
    db.add(publication)
    db.commit()
    try:
        token = decrypt_token(token_row.token_ciphertext)
    except RuntimeError as exc:
        publication.status = "failed"
        publication.error_code = "token_decryption_failed"
        db.commit()
        raise PublicationBlocked("token_decryption_failed") from exc
    client = MetaGraphClient(token)
    try:
        if rights:
            result = await client.post(f"{asset.external_id}/photos", {
                "url": rights[0].media_url, "caption": item.body, "published": "true"})
        else:
            result = await client.post(f"{asset.external_id}/feed", {"message": item.body})
    except MetaAPIError as exc:
        publication.status = "failed"
        publication.error_code = "meta_api_rejected"
        db.add(AuditLog(actor="worker", action="page.publish", resource_type="publication",
            resource_id=str(publication.id), outcome="failed", details={"reason": "meta_api_rejected"}))
        db.commit()
        raise PublicationBlocked("meta_api_rejected") from exc
    except (MetaTransportError, httpx.TransportError) as exc:
        publication.status = "uncertain"
        publication.error_code = "network_result_unknown"
        db.commit()
        raise PublicationUncertain("network_result_unknown_do_not_retry") from exc
    post_id = result.get("post_id") or result.get("id")
    if not post_id:
        publication.status = "uncertain"
        publication.error_code = "meta_response_missing_post_id"
        db.commit()
        raise PublicationUncertain("meta_response_missing_post_id_do_not_retry")
    publication.status = "published"
    publication.platform_post_id = str(post_id)
    publication.error_code = ""
    db.add(AuditLog(actor="worker", action="page.publish", resource_type="publication",
        resource_id=str(publication.id), outcome="success", details={"asset_id": asset.external_id, "post_id": str(post_id)}))
    db.commit()
    return publication
