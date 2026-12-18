import hashlib
from sqlalchemy import select, func
from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
import httpx
from app.config import get_settings
from app.models import Asset, AssetType, MetaToken, InteractionAction, AuditLog, SystemControl
from app.meta_client import MetaGraphClient, MetaAPIError, MetaTransportError
from app.token_vault import decrypt_token

class InteractionBlocked(RuntimeError):
    pass

class InteractionUncertain(RuntimeError):
    pass

async def create_page_comment(db: Session, *, source_asset_id: int, target_asset_id: int,
                              target_post_id: str, message: str) -> InteractionAction:
    settings = get_settings()
    control = db.get(SystemControl, 1)
    if (not settings.global_automation_enabled or not settings.interaction_enabled or
        not control or control.emergency_stop or not control.automation_enabled or
        not control.interaction_enabled):
        raise InteractionBlocked("interaction_disabled")
    source = db.get(Asset, source_asset_id)
    target = db.get(Asset, target_asset_id)
    if not source or not target or source.asset_type != AssetType.PAGE or target.asset_type != AssetType.PAGE:
        raise InteractionBlocked("page_assets_required")
    if source.id == target.id or not source.is_enabled or not target.is_enabled:
        raise InteractionBlocked("source_or_target_page_not_eligible")
    if not target_post_id.startswith(target.external_id + "_"):
        raise InteractionBlocked("target_post_id_does_not_match_target_page")
    if len(message.strip()) < 5 or len(message) > 500:
        raise InteractionBlocked("comment_message_length_invalid")
    source_owner = (source.permission_snapshot or {}).get("connected_user_id")
    target_owner = (target.permission_snapshot or {}).get("connected_user_id")
    if not source_owner or source_owner != target_owner:
        raise InteractionBlocked("pages_not_connected_by_same_authorized_user")
    source_token = db.scalar(select(MetaToken).where(MetaToken.asset_external_id == source.external_id))
    target_token = db.scalar(select(MetaToken).where(MetaToken.asset_external_id == target.external_id))
    if not source_token or source_token.token_type != "page" or not target_token or target_token.token_type != "page":
        raise InteractionBlocked("page_token_missing")
    if ("pages_manage_engagement" not in set(source_token.granted_scopes or []) or
        "pages_manage_engagement" not in set(target_token.granted_scopes or [])):
        raise InteractionBlocked("pages_manage_engagement_missing")
    if ("MODERATE" not in set(source_token.page_tasks or []) or
        "MODERATE" not in set(target_token.page_tasks or [])):
        raise InteractionBlocked("moderate_task_missing_on_source_or_target_page")
    key = hashlib.sha256(f"{source.external_id}:{target_post_id}".encode()).hexdigest()
    previous = db.scalar(select(InteractionAction).where(InteractionAction.idempotency_key == key))
    if previous:
        if previous.status == "published":
            return previous
        raise InteractionUncertain("interaction_attempt_already_exists_do_not_retry")
    recent_count = db.scalar(select(func.count()).select_from(InteractionAction).where(
        InteractionAction.source_asset_id == source.external_id,
        InteractionAction.created_at >= datetime.now(timezone.utc) - timedelta(hours=24),
        InteractionAction.status.in_(["submitting", "published", "uncertain"]))) or 0
    if recent_count >= 5:
        raise InteractionBlocked("daily_comment_limit_reached")
    action = InteractionAction(idempotency_key=key, source_asset_id=source.external_id,
        target_asset_id=target.external_id, target_post_id=target_post_id,
        action_type="comment", message=message, status="submitting",
        platform_action_id="", error_code="")
    db.add(action)
    db.commit()
    try:
        token = decrypt_token(source_token.token_ciphertext)
    except RuntimeError as exc:
        action.status = "failed"
        action.error_code = "token_decryption_failed"
        db.commit()
        raise InteractionBlocked("token_decryption_failed") from exc
    try:
        result = await MetaGraphClient(token).post(f"{target_post_id}/comments", {"message": message})
    except MetaAPIError as exc:
        action.status = "failed"
        action.error_code = "meta_api_rejected"
        db.add(AuditLog(actor="worker", action="page.comment", resource_type="interaction",
            resource_id=str(action.id), outcome="failed", details={"reason": "meta_api_rejected"}))
        db.commit()
        raise InteractionBlocked("meta_api_rejected") from exc
    except (MetaTransportError, httpx.TransportError) as exc:
        action.status = "uncertain"
        action.error_code = "network_result_unknown"
        db.commit()
        raise InteractionUncertain("network_result_unknown_do_not_retry") from exc
    comment_id = result.get("id")
    if not comment_id:
        action.status = "uncertain"
        action.error_code = "meta_response_missing_comment_id"
        db.commit()
        raise InteractionUncertain("meta_response_missing_comment_id_do_not_retry")
    action.status = "published"
    action.platform_action_id = str(comment_id)
    action.error_code = ""
    db.add(AuditLog(actor="worker", action="page.comment", resource_type="interaction",
        resource_id=str(action.id), outcome="success",
        details={"source_page": source.external_id, "target_page": target.external_id,
                 "target_post_id": target_post_id}))
    db.commit()
    return action
