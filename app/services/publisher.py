import hashlib
from sqlalchemy import select
from sqlalchemy.orm import Session
import httpx
from app.config import get_settings
from app.models import Asset, AssetType, ContentItem, SourceRecord, MediaRights, MetaToken, Publication
from app.meta_client import MetaGraphClient, MetaAPIError
from app.token_vault import decrypt_token
from app.policy import can_publish

class PublicationBlocked(RuntimeError):
    pass

class PublicationUncertain(RuntimeError):
    pass

def publish_approved_text_post(db: Session, *, asset_id: int, content_id: int) -> Publication:
    settings = get_settings()
    if not settings.global_automation_enabled or not settings.publishing_enabled:
        raise PublicationBlocked("publishing_disabled")
    asset = db.get(Asset, asset_id)
    item = db.get(ContentItem, content_id)
    if not asset or not item:
        raise PublicationBlocked("asset_or_content_not_found")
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
    publication = Publication(idempotency_key=key, content_id=item.id,
        asset_external_id=asset.external_id, status="submitting",
        platform_post_id="", error_code="")
    db.add(publication)
    db.commit()
    token = decrypt_token(token_row.token_ciphertext)
    client = MetaGraphClient(token)
    try:
        result = _post_sync_placeholder()
    except Exception:
        raise

def _post_sync_placeholder():
    return None
