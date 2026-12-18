from pathlib import Path
import hashlib
import secrets
import json
from urllib.parse import urlparse
from datetime import datetime, timedelta, timezone
from fastapi import FastAPI, Request, Response, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.config import get_settings
from app.database import get_db
from app.models import Asset, AssetType, ContentItem, SourceRecord, MediaRights, Job, JobStatus, AuditLog, OAuthState, MetaToken, SystemControl, WebhookEvent, Publication, InteractionAction, ProfilePost, PageStrategy
from app.security import require_admin, verify_meta_signature
from app.services.content import content_fingerprint, validate_draft
from app.services.research import SourceCandidate, normalize_source
from app.meta_oauth import authorization_url, exchange_code, discover_account, MetaOAuthError
from app.token_vault import encrypt_token, decrypt_token
from app.queue import enqueue_job, redis_client
from app.meta_oauth import graph_get
from app.meta_client import MetaGraphClient, MetaAPIError, MetaTransportError

settings = get_settings()
app = FastAPI(title=settings.app_name, version="0.3.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type", "X-Hub-Signature-256"],
)

class AssetInput(BaseModel):
    external_id: str = Field(min_length=1, max_length=128)
    name: str = Field(min_length=1, max_length=255)
    asset_type: AssetType

class DraftInput(BaseModel):
    title: str = Field(min_length=1, max_length=500)
    body: str = Field(min_length=1)
    source_ids: list[int] = Field(default_factory=list)
    media_right_ids: list[int] = Field(default_factory=list)

class SourceInput(BaseModel):
    url: str = Field(min_length=10, max_length=2000)
    title: str = Field(default="", max_length=500)
    publisher: str = Field(default="", max_length=255)
    author: str = Field(default="", max_length=255)
    published_at: str | None = None

class SourceVerificationInput(BaseModel):
    primary_source_checked: bool = False
    corroborating_source_urls: list[str] = Field(default_factory=list)
    conflicts_found: bool = False
    reviewer_note: str = Field(min_length=10, max_length=2000)

class MediaRightsInput(BaseModel):
    media_url: str = Field(min_length=10, max_length=2000)
    creator: str = Field(default="", max_length=255)
    rights_holder: str = Field(default="", max_length=255)
    license_name: str = Field(min_length=1, max_length=255)
    license_url: str = Field(default="", max_length=2000)
    attribution_required: bool = True
    permission_evidence: str = Field(min_length=10, max_length=4000)

class PageStrategyInput(BaseModel):
    editorial_role: str = Field(default="", max_length=2000)
    audience: str = Field(default="", max_length=1000)
    topics: list[str] = Field(default_factory=list, max_length=10)
    keywords: list[str] = Field(default_factory=list, max_length=30)
    tone: str = Field(default="neutral", max_length=128)
    prohibited_topics: list[str] = Field(default_factory=list, max_length=30)
    research_interval_hours: int = Field(default=24, ge=1, le=168)
    post_interval_hours: int = Field(default=24, ge=1, le=168)
    is_enabled: bool = False
    auto_publish: bool = False
    require_human_approval: bool = True

class JobInput(BaseModel):
    job_type: str
    payload: dict = Field(default_factory=dict)
    idempotency_key: str = Field(min_length=8, max_length=128)
    scheduled_for: datetime | None = None

@app.post("/api/v1/admin/meta/oauth/start", dependencies=[Depends(require_admin)])
async def start_meta_oauth(db: Session = Depends(get_db)):
    state = secrets.token_urlsafe(32)
    row = OAuthState(state_hash=hashlib.sha256(state.encode()).hexdigest(),
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=10))
    db.add(row)
    db.commit()
    try:
        url = authorization_url(state)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    return {"authorization_url": url, "expires_in_seconds": 600}

@app.get("/api/v1/meta/oauth/callback")
async def meta_oauth_callback(request: Request, db: Session = Depends(get_db)):
    error = request.query_params.get("error")
    if error:
        raise HTTPException(status_code=400, detail="Meta authorization was not completed.")
    code = request.query_params.get("code")
    state = request.query_params.get("state")
    if not code or not state:
        raise HTTPException(status_code=400, detail="Missing OAuth code or state.")
    state_hash = hashlib.sha256(state.encode()).hexdigest()
    state_row = db.scalar(select(OAuthState).where(OAuthState.state_hash == state_hash))
    now = datetime.now(timezone.utc)
    if not state_row or state_row.used_at is not None or state_row.expires_at < now:
        raise HTTPException(status_code=400, detail="OAuth state is invalid, expired or already used.")
    state_row.used_at = now
    db.commit()
    try:
        token_data = await exchange_code(code)
        user_token = token_data["access_token"]
        me, pages, permissions = await discover_account(user_token)
        expiry = now + timedelta(seconds=int(token_data.get("expires_in", 0))) if token_data.get("expires_in") else None
        profile = db.scalar(select(Asset).where(Asset.external_id == me["id"]))
        if profile is None:
            profile = Asset(external_id=me["id"], name=me.get("name", "Facebook Profile"),
                            asset_type=AssetType.PROFILE, is_enabled=False, permission_snapshot={})
            db.add(profile)
        profile.permission_snapshot = {"granted_scopes": permissions, "source": "oauth", "connected_user_id": me["id"]}
        profile_token = db.scalar(select(MetaToken).where(MetaToken.asset_external_id == me["id"]))
        if profile_token is None:
            profile_token = MetaToken(asset_external_id=me["id"], token_ciphertext=encrypt_token(user_token),
                token_type="user", expires_at=expiry, granted_scopes=permissions, page_tasks=[])
            db.add(profile_token)
        else:
            profile_token.token_ciphertext = encrypt_token(user_token)
            profile_token.expires_at = expiry
            profile_token.granted_scopes = permissions
        saved_pages = 0
        for page in pages:
            if not page.get("id") or not page.get("access_token"):
                continue
            page_asset = db.scalar(select(Asset).where(Asset.external_id == page["id"]))
            tasks = page.get("tasks", [])
            if page_asset is None:
                page_asset = Asset(external_id=page["id"], name=page.get("name", "Facebook Page"),
                    asset_type=AssetType.PAGE, is_enabled=False, permission_snapshot={})
                db.add(page_asset)
            page_asset.name = page.get("name", "Facebook Page")
            page_asset.permission_snapshot = {"granted_scopes": permissions, "tasks": tasks, "source": "oauth", "connected_user_id": me["id"]}
            page_token = db.scalar(select(MetaToken).where(MetaToken.asset_external_id == page["id"]))
            if page_token is None:
                page_token = MetaToken(asset_external_id=page["id"], token_ciphertext=encrypt_token(page["access_token"]),
                    token_type="page", expires_at=expiry, granted_scopes=permissions, page_tasks=tasks)
                db.add(page_token)
            else:
                page_token.token_ciphertext = encrypt_token(page["access_token"])
                page_token.expires_at = expiry
                page_token.granted_scopes = permissions
                page_token.page_tasks = tasks
            saved_pages += 1
        db.add(AuditLog(actor="meta_oauth", action="meta.oauth.connected", resource_type="account",
            resource_id=me["id"], outcome="success", details={"page_count": saved_pages}))
        db.commit()
        return {"connected": True, "profile_registered": True, "pages_discovered": saved_pages,
                "granted_permissions": permissions,
                "note": "Assets are registered but remain disabled until individual capability checks and explicit activation."}
    except (MetaOAuthError, RuntimeError) as exc:
        db.rollback()
        raise HTTPException(status_code=502, detail="Meta OAuth exchange or asset discovery failed. Check server logs and app configuration.") from exc

@app.get("/health/live")
async def liveness():
    return {"status": "ok", "service": "universal-bot-api"}

@app.get("/health")
async def health(db: Session = Depends(get_db)):
    client = redis_client()
    try:
        db.execute(select(1))
        await client.ping()
        return {"status": "ready", "database": "ok", "queue": "ok",
                "service": "universal-bot-api"}
    except Exception:
        raise HTTPException(status_code=503, detail="A required service is unavailable.")
    finally:
        await client.aclose()

@app.get("/api/v1/admin/status", dependencies=[Depends(require_admin)])
async def admin_status(db: Session = Depends(get_db)):
    enabled_pages = db.scalar(select(func.count()).select_from(Asset).where(
        Asset.asset_type == AssetType.PAGE, Asset.is_enabled.is_(True))) or 0
    total_pages = db.scalar(select(func.count()).select_from(Asset).where(Asset.asset_type == AssetType.PAGE)) or 0
    profiles = db.scalar(select(func.count()).select_from(Asset).where(Asset.asset_type == AssetType.PROFILE)) or 0
    control = db.get(SystemControl, 1)
    queue = redis_client()
    try:
        worker_heartbeat = await queue.get("worker:heartbeat")
    finally:
        await queue.aclose()
    worker_alive = bool(worker_heartbeat)
    return {"application": settings.app_name, "environment": settings.app_env,
            "meta_graph_version": settings.meta_graph_version,
            "global_automation_enabled": bool(control and control.automation_enabled and not control.emergency_stop and settings.global_automation_enabled),
            "publishing_enabled": bool(control and control.publishing_enabled and control.automation_enabled and not control.emergency_stop and settings.global_automation_enabled and settings.publishing_enabled),
            "interaction_enabled": bool(control and control.interaction_enabled and control.automation_enabled and not control.emergency_stop and settings.global_automation_enabled and settings.interaction_enabled),
            "emergency_stop": not control or control.emergency_stop,
            "connected_pages": enabled_pages, "total_pages": total_pages,
            "connected_profiles": profiles, "worker_alive": worker_alive,
            "ai_provider_configured": bool(settings.ai_base_url and settings.ai_api_key and settings.ai_model)}

@app.get("/api/v1/admin/control", dependencies=[Depends(require_admin)])
async def get_system_control(db: Session = Depends(get_db)):
    control = db.get(SystemControl, 1)
    if not control:
        control = SystemControl(id=1, automation_enabled=False, publishing_enabled=False,
            interaction_enabled=False, emergency_stop=True)
        db.add(control)
        db.commit()
    return {"automation_enabled": control.automation_enabled,
            "publishing_enabled": control.publishing_enabled,
            "interaction_enabled": control.interaction_enabled,
            "emergency_stop": control.emergency_stop}

@app.post("/api/v1/admin/control/emergency-stop", dependencies=[Depends(require_admin)])
async def emergency_stop(db: Session = Depends(get_db)):
    control = db.get(SystemControl, 1)
    if not control:
        control = SystemControl(id=1)
        db.add(control)
    control.automation_enabled = False
    control.publishing_enabled = False
    control.interaction_enabled = False
    control.emergency_stop = True
    db.add(AuditLog(actor="admin", action="system.emergency_stop", resource_type="system",
        resource_id="1", outcome="success", details={}))
    db.commit()
    return {"emergency_stop": True, "automation_enabled": False,
            "publishing_enabled": False, "interaction_enabled": False}

@app.post("/api/v1/admin/control/resume", dependencies=[Depends(require_admin)])
async def resume_system(db: Session = Depends(get_db)):
    control = db.get(SystemControl, 1)
    if not control:
        control = SystemControl(id=1)
        db.add(control)
    control.emergency_stop = False
    db.add(AuditLog(actor="admin", action="system.resume", resource_type="system",
        resource_id="1", outcome="success", details={"note": "Feature flags remain disabled until explicitly enabled."}))
    db.commit()
    return {"emergency_stop": False, "automation_enabled": control.automation_enabled,
            "publishing_enabled": control.publishing_enabled}

@app.post("/api/v1/admin/control/automation", dependencies=[Depends(require_admin)])
async def set_automation(enabled: bool, db: Session = Depends(get_db)):
    control = db.get(SystemControl, 1)
    if not control:
        control = SystemControl(id=1)
        db.add(control)
    if enabled and control.emergency_stop:
        raise HTTPException(status_code=423, detail="Resume the system before enabling automation.")
    if enabled and not settings.global_automation_enabled:
        raise HTTPException(status_code=423, detail="GLOBAL_AUTOMATION_ENABLED is disabled on the server.")
    control.automation_enabled = enabled
    if not enabled:
        control.publishing_enabled = False
        control.interaction_enabled = False
    db.add(AuditLog(actor="admin", action="system.automation_toggle", resource_type="system",
        resource_id="1", outcome="success", details={"enabled": enabled}))
    db.commit()
    return {"automation_enabled": control.automation_enabled,
            "publishing_enabled": control.publishing_enabled}

@app.post("/api/v1/admin/control/interaction", dependencies=[Depends(require_admin)])
async def set_interaction(enabled: bool, db: Session = Depends(get_db)):
    control = db.get(SystemControl, 1)
    if not control:
        control = SystemControl(id=1)
        db.add(control)
    if enabled and (control.emergency_stop or not control.automation_enabled):
        raise HTTPException(status_code=423, detail="Automation must be resumed and enabled first.")
    if enabled and not settings.interaction_enabled:
        raise HTTPException(status_code=423, detail="INTERACTION_ENABLED is disabled on the server.")
    control.interaction_enabled = enabled
    db.add(AuditLog(actor="admin", action="system.interaction_toggle", resource_type="system",
        resource_id="1", outcome="success", details={"enabled": enabled}))
    db.commit()
    return {"interaction_enabled": control.interaction_enabled}

@app.post("/api/v1/admin/control/publishing", dependencies=[Depends(require_admin)])
async def set_publishing(enabled: bool, db: Session = Depends(get_db)):
    control = db.get(SystemControl, 1)
    if not control:
        control = SystemControl(id=1)
        db.add(control)
    if enabled and (control.emergency_stop or not control.automation_enabled):
        raise HTTPException(status_code=423, detail="Automation must be resumed and enabled first.")
    if enabled and not settings.publishing_enabled:
        raise HTTPException(status_code=423, detail="PUBLISHING_ENABLED is disabled on the server.")
    control.publishing_enabled = enabled
    db.add(AuditLog(actor="admin", action="system.publishing_toggle", resource_type="system",
        resource_id="1", outcome="success", details={"enabled": enabled}))
    db.commit()
    return {"publishing_enabled": control.publishing_enabled}

@app.post("/api/v1/admin/assets/{asset_id}/check", dependencies=[Depends(require_admin)])
async def check_meta_asset(asset_id: int, db: Session = Depends(get_db)):
    asset = db.get(Asset, asset_id)
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found.")
    token_row = db.scalar(select(MetaToken).where(MetaToken.asset_external_id == asset.external_id))
    if not token_row:
        return {"asset_id": asset.id, "connected": False, "reason": "token_missing"}
    try:
        token = decrypt_token(token_row.token_ciphertext)
        remote = await graph_get("me", token, {"fields": "id,name"})
        matches = remote.get("id") == asset.external_id
        if not matches:
            return {"asset_id": asset.id, "connected": False, "reason": "asset_id_mismatch"}
        return {"asset_id": asset.id, "connected": True, "remote_name": remote.get("name"),
                "token_type": token_row.token_type, "granted_scopes": token_row.granted_scopes,
                "page_tasks": token_row.page_tasks, "expires_at": token_row.expires_at.isoformat() if token_row.expires_at else None}
    except (RuntimeError, MetaOAuthError):
        return {"asset_id": asset.id, "connected": False, "reason": "token_invalid_or_unavailable"}

@app.post("/api/v1/admin/meta/subscribe-user-feed", dependencies=[Depends(require_admin)])
async def subscribe_user_feed_webhook():
    if not settings.meta_app_id or not settings.meta_app_secret or not settings.meta_webhook_callback_url:
        raise HTTPException(status_code=503, detail="Meta App ID, App Secret and Webhook callback URL are required.")
    if not settings.meta_webhook_callback_url.startswith("https://"):
        raise HTTPException(status_code=422, detail="Meta Webhook callback URL must use HTTPS.")
    if not settings.meta_webhook_verify_token:
        raise HTTPException(status_code=503, detail="Meta Webhook verify token is not configured.")
    app_access_token = f"{settings.meta_app_id}|{settings.meta_app_secret}"
    try:
        result = await MetaGraphClient(app_access_token).post(
            f"{settings.meta_app_id}/subscriptions",
            {"object": "user", "callback_url": settings.meta_webhook_callback_url,
             "fields": "feed", "verify_token": settings.meta_webhook_verify_token,
             "include_values": "true"})
    except (RuntimeError, MetaAPIError):
        raise HTTPException(status_code=502, detail="Meta User feed Webhook subscription failed.")
    return {"subscribed": bool(result.get("success")),
            "object": "user", "fields": ["feed"],
            "note": "The connected Profile must install/authorize the app and grant the relevant permission. App Review may be required in Live mode."}

@app.get("/api/v1/admin/assets/{asset_id}/insights", dependencies=[Depends(require_admin)])
async def get_page_insights(asset_id: int, period: str = "day", db: Session = Depends(get_db)):
    if period not in {"day", "week", "days_28"}:
        raise HTTPException(status_code=422, detail="period must be day, week or days_28.")
    asset = db.get(Asset, asset_id)
    if not asset or asset.asset_type != AssetType.PAGE:
        raise HTTPException(status_code=404, detail="Page asset not found.")
    token_row = db.scalar(select(MetaToken).where(MetaToken.asset_external_id == asset.external_id))
    if not token_row or token_row.token_type != "page":
        raise HTTPException(status_code=409, detail="Page token is missing.")
    required_scopes = {"read_insights", "pages_read_engagement"}
    if not required_scopes.issubset(set(token_row.granted_scopes or [])):
        raise HTTPException(status_code=403, detail="Insights permissions are missing.")
    if "ANALYZE" not in set(token_row.page_tasks or []):
        raise HTTPException(status_code=403, detail="Page ANALYZE task is missing.")
    until = datetime.now(timezone.utc)
    since = until - timedelta(days=30)
    try:
        result = await MetaGraphClient(decrypt_token(token_row.token_ciphertext)).get(
            f"{asset.external_id}/insights",
            {"metric": "page_post_engagements,page_impressions",
             "period": period, "since": int(since.timestamp()), "until": int(until.timestamp())})
    except (RuntimeError, MetaAPIError, MetaTransportError):
        raise HTTPException(status_code=502, detail="Meta Page Insights request failed.")
    db.add(AuditLog(actor="admin", action="page.insights.read", resource_type="page",
        resource_id=asset.external_id, outcome="success", details={"period": period}))
    db.commit()
    return {"page_id": asset.external_id, "page_name": asset.name,
            "period": period, "since": since.isoformat(), "until": until.isoformat(),
            "data": result.get("data", [])}

@app.post("/api/v1/admin/assets/{asset_id}/subscribe-feed-webhook", dependencies=[Depends(require_admin)])
async def subscribe_page_feed_webhook(asset_id: int, db: Session = Depends(get_db)):
    asset = db.get(Asset, asset_id)
    if not asset or asset.asset_type != AssetType.PAGE:
        raise HTTPException(status_code=404, detail="Page asset not found.")
    token_row = db.scalar(select(MetaToken).where(MetaToken.asset_external_id == asset.external_id))
    if not token_row or token_row.token_type != "page":
        raise HTTPException(status_code=409, detail="Page token is missing.")
    required_scopes = {"pages_manage_metadata", "pages_show_list"}
    if not required_scopes.issubset(set(token_row.granted_scopes or [])):
        raise HTTPException(status_code=403, detail="Webhook subscription permissions are missing.")
    if not ({"CREATE_CONTENT", "MANAGE", "MODERATE"} & set(token_row.page_tasks or [])):
        raise HTTPException(status_code=403, detail="Page task required for webhook subscription is missing.")
    try:
        result = await MetaGraphClient(decrypt_token(token_row.token_ciphertext)).post(
            f"{asset.external_id}/subscribed_apps", {"subscribed_fields": "feed"})
    except (RuntimeError, MetaAPIError):
        raise HTTPException(status_code=502, detail="Meta Page webhook subscription failed.")
    return {"asset_id": asset.id, "subscribed": bool(result.get("success")),
            "field": "feed", "note": "The Page object and feed field must also be enabled in the Meta App Webhooks dashboard."}

@app.get("/api/v1/admin/page-strategies", dependencies=[Depends(require_admin)])
async def list_page_strategies(db: Session = Depends(get_db)):
    rows = db.scalars(select(PageStrategy)).all()
    output = []
    for strategy in rows:
        asset = db.scalar(select(Asset).where(Asset.external_id == strategy.asset_external_id))
        output.append({"id": strategy.id, "asset_external_id": strategy.asset_external_id,
            "page_name": asset.name if asset else "", "editorial_role": strategy.editorial_role,
            "audience": strategy.audience, "topics": strategy.topics, "keywords": strategy.keywords,
            "tone": strategy.tone, "prohibited_topics": strategy.prohibited_topics,
            "research_interval_hours": strategy.research_interval_hours,
            "post_interval_hours": strategy.post_interval_hours, "is_enabled": strategy.is_enabled,
            "auto_publish": strategy.auto_publish,
            "require_human_approval": strategy.require_human_approval,
            "next_research_at": strategy.next_research_at.isoformat() if strategy.next_research_at else None,
            "next_publish_at": strategy.next_publish_at.isoformat() if strategy.next_publish_at else None})
    return output

@app.put("/api/v1/admin/assets/{asset_id}/strategy", dependencies=[Depends(require_admin)])
async def update_page_strategy(asset_id: int, payload: PageStrategyInput, db: Session = Depends(get_db)):
    asset = db.get(Asset, asset_id)
    if not asset or asset.asset_type != AssetType.PAGE:
        raise HTTPException(status_code=404, detail="Page asset not found.")
    if not payload.require_human_approval:
        raise HTTPException(status_code=422, detail="Automatic approval is not enabled; human approval remains mandatory.")
    topics = [value.strip() for value in payload.topics if value.strip()]
    if payload.is_enabled and not topics:
        raise HTTPException(status_code=422, detail="At least one research topic is required before enabling a Page strategy.")
    strategy = db.scalar(select(PageStrategy).where(PageStrategy.asset_external_id == asset.external_id))
    now = datetime.now(timezone.utc)
    if not strategy:
        strategy = PageStrategy(asset_external_id=asset.external_id)
        db.add(strategy)
    strategy.editorial_role = payload.editorial_role
    strategy.audience = payload.audience
    strategy.topics = topics
    strategy.keywords = [x.strip() for x in payload.keywords if x.strip()]
    strategy.tone = payload.tone
    strategy.prohibited_topics = [x.strip() for x in payload.prohibited_topics if x.strip()]
    strategy.research_interval_hours = payload.research_interval_hours
    strategy.post_interval_hours = payload.post_interval_hours
    strategy.is_enabled = payload.is_enabled
    strategy.auto_publish = payload.auto_publish
    strategy.require_human_approval = True
    strategy.next_research_at = now if payload.is_enabled else None
    strategy.next_publish_at = now if payload.is_enabled and payload.auto_publish else None
    db.add(AuditLog(actor="admin", action="page.strategy.update", resource_type="page",
        resource_id=asset.external_id, outcome="success",
        details={"enabled": payload.is_enabled, "auto_publish": payload.auto_publish,
                 "topic_count": len(topics)}))
    db.commit()
    return {"page_id": asset.id, "is_enabled": strategy.is_enabled,
            "auto_publish": strategy.auto_publish, "topics": strategy.topics}

@app.post("/api/v1/admin/assets/{asset_id}/enable", dependencies=[Depends(require_admin)])
async def enable_asset(asset_id: int, db: Session = Depends(get_db)):
    asset = db.get(Asset, asset_id)
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found.")
    if asset.asset_type != AssetType.PAGE:
        raise HTTPException(status_code=403, detail="Profile automation is not enabled.")
    token_row = db.scalar(select(MetaToken).where(MetaToken.asset_external_id == asset.external_id))
    if not token_row or token_row.token_type != "page":
        raise HTTPException(status_code=409, detail="Page token is missing.")
    required_scopes = {"pages_show_list", "pages_read_engagement", "pages_manage_posts"}
    if not required_scopes.issubset(set(token_row.granted_scopes or [])) or "CREATE_CONTENT" not in set(token_row.page_tasks or []):
        raise HTTPException(status_code=403, detail="Required permissions or CREATE_CONTENT task are missing.")
    try:
        remote = await graph_get("me", decrypt_token(token_row.token_ciphertext), {"fields": "id"})
    except (RuntimeError, MetaOAuthError):
        raise HTTPException(status_code=502, detail="Meta token check failed.")
    if remote.get("id") != asset.external_id:
        raise HTTPException(status_code=409, detail="Meta token does not match the selected Page.")
    asset.is_enabled = True
    db.add(AuditLog(actor="admin", action="asset.enable", resource_type="asset",
        resource_id=str(asset.id), outcome="success", details={"asset_type": "page"}))
    db.commit()
    return {"id": asset.id, "is_enabled": True}

@app.post("/api/v1/admin/assets/{asset_id}/disable", dependencies=[Depends(require_admin)])
async def disable_asset(asset_id: int, db: Session = Depends(get_db)):
    asset = db.get(Asset, asset_id)
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found.")
    asset.is_enabled = False
    db.add(AuditLog(actor="admin", action="asset.disable", resource_type="asset",
        resource_id=str(asset.id), outcome="success", details={}))
    db.commit()
    return {"id": asset.id, "is_enabled": False}

@app.get("/api/v1/admin/assets", dependencies=[Depends(require_admin)])
async def list_assets(db: Session = Depends(get_db)):
    rows = db.scalars(select(Asset).order_by(Asset.id)).all()
    return [{"id": x.id, "external_id": x.external_id, "name": x.name,
             "asset_type": x.asset_type.value, "is_enabled": x.is_enabled,
             "permission_snapshot": x.permission_snapshot} for x in rows]

@app.post("/api/v1/admin/assets", dependencies=[Depends(require_admin)], status_code=201)
async def create_asset(payload: AssetInput, db: Session = Depends(get_db)):
    row = Asset(external_id=payload.external_id, name=payload.name,
                asset_type=payload.asset_type, is_enabled=False, permission_snapshot={})
    db.add(row)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Asset external_id already exists.")
    db.refresh(row)
    db.add(AuditLog(actor="admin", action="asset.register", resource_type="asset",
                    resource_id=str(row.id), outcome="success",
                    details={"asset_type": row.asset_type.value}))
    db.commit()
    return {"id": row.id, "external_id": row.external_id, "name": row.name,
            "asset_type": row.asset_type.value, "is_enabled": row.is_enabled}

@app.get("/api/v1/admin/sources", dependencies=[Depends(require_admin)])
async def list_sources(db: Session = Depends(get_db), limit: int = 100):
    limit = min(max(limit, 1), 200)
    rows = db.scalars(select(SourceRecord).order_by(SourceRecord.accessed_at.desc()).limit(limit)).all()
    return [{"id": x.id, "url": x.url, "title": x.title, "publisher": x.publisher,
             "author": x.author, "verification": x.verification,
             "accessed_at": x.accessed_at.isoformat()} for x in rows]

@app.post("/api/v1/admin/sources", dependencies=[Depends(require_admin)], status_code=201)
async def create_source(payload: SourceInput, db: Session = Depends(get_db)):
    try:
        normalized = normalize_source(SourceCandidate(url=payload.url, title=payload.title,
            publisher=payload.publisher, author=payload.author, published_at=payload.published_at))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    row = SourceRecord(url=normalized["url"], canonical_url=normalized["canonical_url"],
        title=normalized["title"], publisher=normalized["publisher"], author=normalized["author"],
        verification={"status": "unverified"})
    db.add(row)
    db.commit()
    db.refresh(row)
    return {"id": row.id, "canonical_url": row.canonical_url, "verification": row.verification}

@app.post("/api/v1/admin/sources/{source_id}/verify", dependencies=[Depends(require_admin)])
async def verify_source(source_id: int, payload: SourceVerificationInput, db: Session = Depends(get_db)):
    row = db.get(SourceRecord, source_id)
    if not row:
        raise HTTPException(status_code=404, detail="Source not found.")
    primary_host = urlparse(row.canonical_url or row.url).hostname or ""
    primary_host = primary_host.lower().removeprefix("www.")
    valid_urls = []
    distinct_hosts = set()
    for candidate in payload.corroborating_source_urls:
        parsed = urlparse(candidate)
        host = (parsed.hostname or "").lower().removeprefix("www.")
        if parsed.scheme == "https" and host and host != primary_host and host not in distinct_hosts:
            valid_urls.append(candidate)
            distinct_hosts.add(host)
    if payload.conflicts_found:
        status = "conflicting"
    elif payload.primary_source_checked and distinct_hosts:
        status = "corroborated"
    elif payload.primary_source_checked:
        status = "primary_only"
    else:
        status = "unverified"
    row.verification = {"status": status, "primary_source_checked": payload.primary_source_checked,
        "corroborating_source_urls": valid_urls, "conflicts_found": payload.conflicts_found,
        "reviewer_note": payload.reviewer_note, "reviewed_by": "admin"}
    db.add(AuditLog(actor="admin", action="source.verify", resource_type="source",
        resource_id=str(row.id), outcome="success", details={"status": status}))
    db.commit()
    return {"id": row.id, "verification": row.verification}

@app.post("/api/v1/admin/media-rights", dependencies=[Depends(require_admin)], status_code=201)
async def create_media_rights(payload: MediaRightsInput, db: Session = Depends(get_db)):
    if not payload.media_url.startswith("https://"):
        raise HTTPException(status_code=422, detail="Media URL must use HTTPS.")
    row = MediaRights(media_url=payload.media_url, creator=payload.creator,
        rights_holder=payload.rights_holder, license_name=payload.license_name,
        license_url=payload.license_url, attribution_required=payload.attribution_required,
        permission_evidence=payload.permission_evidence, approved_for_publication=False)
    db.add(row)
    db.commit()
    db.refresh(row)
    return {"id": row.id, "approved_for_publication": row.approved_for_publication}

@app.post("/api/v1/admin/media-rights/{rights_id}/approve", dependencies=[Depends(require_admin)])
async def approve_media_rights(rights_id: int, db: Session = Depends(get_db)):
    row = db.get(MediaRights, rights_id)
    if not row:
        raise HTTPException(status_code=404, detail="Media rights record not found.")
    if not row.permission_evidence.strip() or not row.license_name.strip():
        raise HTTPException(status_code=422, detail="License and permission evidence are required.")
    row.approved_for_publication = True
    db.add(AuditLog(actor="admin", action="media_rights.approve", resource_type="media_rights",
        resource_id=str(row.id), outcome="success", details={"license": row.license_name}))
    db.commit()
    return {"id": row.id, "approved_for_publication": True}

@app.get("/api/v1/admin/profile-posts", dependencies=[Depends(require_admin)])
async def list_profile_posts(db: Session = Depends(get_db), limit: int = 50):
    limit = min(max(limit, 1), 100)
    rows = db.scalars(select(ProfilePost).order_by(ProfilePost.created_at.desc()).limit(limit)).all()
    return [{"id": x.id, "profile_external_id": x.profile_external_id,
             "platform_post_id": x.platform_post_id, "message": x.message,
             "permalink_url": x.permalink_url, "status": x.status,
             "created_at": x.created_at.isoformat()} for x in rows]

@app.get("/api/v1/admin/content", dependencies=[Depends(require_admin)])
async def list_content(db: Session = Depends(get_db), limit: int = 50):
    limit = min(max(limit, 1), 100)
    rows = db.scalars(select(ContentItem).order_by(ContentItem.created_at.desc()).limit(limit)).all()
    return [{"id": x.id, "title": x.title, "status": x.status, "source_ids": x.source_ids,
             "content_hash": x.content_hash, "created_at": x.created_at.isoformat(), "scheduled_for": x.scheduled_for.isoformat() if x.scheduled_for else None} for x in rows]

@app.post("/api/v1/admin/content", dependencies=[Depends(require_admin)], status_code=201)
async def create_draft(payload: DraftInput, db: Session = Depends(get_db)):
    source_rows = db.scalars(select(SourceRecord).where(
        SourceRecord.id.in_(payload.source_ids))).all() if payload.source_ids else []
    if {x.id for x in source_rows} != set(payload.source_ids):
        raise HTTPException(status_code=422, detail="One or more source IDs do not exist.")
    if any((x.verification or {}).get("status") != "corroborated" for x in source_rows):
        raise HTTPException(status_code=422, detail="All sources must be marked corroborated before draft creation.")
    rights_rows = db.scalars(select(MediaRights).where(
        MediaRights.id.in_(payload.media_right_ids))).all() if payload.media_right_ids else []
    if {x.id for x in rights_rows} != set(payload.media_right_ids):
        raise HTTPException(status_code=422, detail="One or more media rights records do not exist.")
    rights_ok = not payload.media_right_ids or all(x.approved_for_publication for x in rights_rows)
    errors = validate_draft(title=payload.title, body=payload.body,
                            source_ids=payload.source_ids, rights_approved=rights_ok)
    if errors:
        raise HTTPException(status_code=422, detail={"validation_errors": errors})
    row = ContentItem(title=payload.title, body=payload.body, source_ids=payload.source_ids,
                      media_right_ids=payload.media_right_ids,
                      content_hash=content_fingerprint(payload.title, payload.body), status="draft")
    db.add(row)
    db.commit()
    db.refresh(row)
    db.add(AuditLog(actor="admin", action="content.create_draft", resource_type="content",
                    resource_id=str(row.id), outcome="success",
                    details={"source_count": len(payload.source_ids)}))
    db.commit()
    return {"id": row.id, "title": row.title, "status": row.status,
            "content_hash": row.content_hash}

@app.post("/api/v1/admin/jobs", dependencies=[Depends(require_admin)], status_code=202)
async def create_job(payload: JobInput, db: Session = Depends(get_db)):
    if payload.job_type not in {"research.request", "content.draft", "content.validate", "publish.content"}:
        raise HTTPException(status_code=422, detail="Unsupported job type.")
    if payload.job_type == "publish.content":
        control = db.get(SystemControl, 1)
        if (not settings.global_automation_enabled or not settings.publishing_enabled or
            not control or control.emergency_stop or not control.automation_enabled or not control.publishing_enabled):
            raise HTTPException(status_code=423, detail="Publishing is disabled by server or system safety switches.")
        if not payload.payload.get("asset_id") or not payload.payload.get("content_id"):
            raise HTTPException(status_code=422, detail="Publishing jobs require asset_id and content_id.")
        try:
            target_asset_id = int(payload.payload["asset_id"])
            target_content_id = int(payload.payload["content_id"])
        except (TypeError, ValueError):
            raise HTTPException(status_code=422, detail="asset_id and content_id must be integers.")
        if target_asset_id <= 0 or target_content_id <= 0:
            raise HTTPException(status_code=422, detail="asset_id and content_id must be positive integers.")
        target = db.get(Asset, target_asset_id)
        content = db.get(ContentItem, target_content_id)
        if not target or target.asset_type != AssetType.PAGE or not target.is_enabled or not content or content.status != "approved":
            raise HTTPException(status_code=422, detail="Target Page or approved content is not eligible.")
        if content.target_asset_ids and target.external_id not in content.target_asset_ids:
            raise HTTPException(status_code=422, detail="Content was prepared for a different Page.")
    if payload.job_type == "research.request" and not str(payload.payload.get("query", "")).strip():
        raise HTTPException(status_code=422, detail="Research jobs require a query.")
    if payload.job_type == "content.draft":
        query = str(payload.payload.get("query", "")).strip()
        source_ids = payload.payload.get("source_ids", [])
        if not query or not isinstance(source_ids, list) or not source_ids:
            raise HTTPException(status_code=422, detail="Draft jobs require a query and source_ids.")
        try:
            source_ids = [int(value) for value in source_ids]
        except (TypeError, ValueError):
            raise HTTPException(status_code=422, detail="source_ids must be integer IDs.")
        source_rows = db.scalars(select(SourceRecord.id).where(SourceRecord.id.in_(source_ids))).all()
        if set(source_rows) != set(source_ids):
            raise HTTPException(status_code=422, detail="One or more source IDs do not exist.")
        payload.payload["source_ids"] = source_ids
        if payload.payload.get("target_asset_id") is not None:
            try:
                target_id = int(payload.payload["target_asset_id"])
            except (TypeError, ValueError):
                raise HTTPException(status_code=422, detail="target_asset_id must be an integer.")
            target_asset = db.get(Asset, target_id)
            if not target_asset or target_asset.asset_type != AssetType.PAGE:
                raise HTTPException(status_code=422, detail="target_asset_id must reference a connected Page.")
            payload.payload["target_asset_id"] = target_id
    if payload.job_type == "content.validate":
        try:
            validation_content_id = int(payload.payload.get("content_id", 0))
        except (TypeError, ValueError):
            validation_content_id = 0
        if validation_content_id <= 0 or not db.get(ContentItem, validation_content_id):
            raise HTTPException(status_code=422, detail="Content validation jobs require an existing content_id.")
    if payload.scheduled_for is not None:
        if payload.job_type != "publish.content":
            raise HTTPException(status_code=422, detail="Only publishing jobs can be scheduled.")
        if payload.scheduled_for.tzinfo is None:
            raise HTTPException(status_code=422, detail="scheduled_for must include a timezone.")
    scheduled_future = bool(payload.scheduled_for and payload.scheduled_for > datetime.now(timezone.utc))
    existing = db.scalar(select(Job).where(Job.idempotency_key == payload.idempotency_key))
    if existing:
        if (existing.job_type != payload.job_type or existing.payload != payload.payload or
            existing.scheduled_for != payload.scheduled_for):
            raise HTTPException(status_code=409, detail="Idempotency key is already used for a different task or schedule.")
        return {"id": existing.id, "status": existing.status.value, "duplicate": True}
    row = Job(job_type=payload.job_type, payload=payload.payload,
              idempotency_key=payload.idempotency_key,
              status=JobStatus.PENDING if scheduled_future else JobStatus.QUEUED,
              scheduled_for=payload.scheduled_for)
    db.add(row)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        existing = db.scalar(select(Job).where(Job.idempotency_key == payload.idempotency_key))
        if existing:
            return {"id": existing.id, "status": existing.status.value, "duplicate": True}
        raise HTTPException(status_code=409, detail="Could not create job.")
    db.refresh(row)
    if not scheduled_future:
        try:
            await enqueue_job(row.id, row.job_type)
        except Exception as exc:
            row.status = JobStatus.RETRY_WAIT
            row.last_error_code = "queue_unavailable"
            db.commit()
            raise HTTPException(status_code=503, detail="Job saved but queue is unavailable; retry dispatch from operations.") from exc
    return {"id": row.id, "status": row.status.value, "scheduled_for": row.scheduled_for.isoformat() if row.scheduled_for else None, "duplicate": False}

@app.post("/api/v1/admin/content/{content_id}/approve", dependencies=[Depends(require_admin)])
async def approve_content(content_id: int, db: Session = Depends(get_db)):
    item = db.get(ContentItem, content_id)
    if not item:
        raise HTTPException(status_code=404, detail="Content not found.")
    if item.status != "ready_for_review":
        raise HTTPException(status_code=409, detail="Content must pass automated validation before approval.")
    sources = db.scalars(select(SourceRecord).where(SourceRecord.id.in_(item.source_ids))).all()
    rights = db.scalars(select(MediaRights).where(MediaRights.id.in_(item.media_right_ids))).all() if item.media_right_ids else []
    if len(sources) != len(item.source_ids) or any((s.verification or {}).get("status") != "corroborated" for s in sources):
        raise HTTPException(status_code=422, detail="Source verification is incomplete.")
    if len(rights) != len(item.media_right_ids) or any(not r.approved_for_publication for r in rights):
        raise HTTPException(status_code=422, detail="Media rights approval is incomplete.")
    item.status = "approved"
    db.add(AuditLog(actor="admin", action="content.approve", resource_type="content",
        resource_id=str(item.id), outcome="success", details={"source_count": len(sources), "media_count": len(rights)}))
    db.commit()
    return {"id": item.id, "status": item.status}

@app.post("/api/v1/admin/jobs/{job_id}/dispatch", dependencies=[Depends(require_admin)])
async def dispatch_job(job_id: int, db: Session = Depends(get_db)):
    job = db.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found.")
    if job.status not in {JobStatus.PENDING, JobStatus.RETRY_WAIT}:
        raise HTTPException(status_code=409, detail="Only pending or retry-wait jobs can be dispatched.")
    if job.scheduled_for and job.scheduled_for > datetime.now(timezone.utc):
        raise HTTPException(status_code=409, detail="Scheduled job cannot be dispatched before its scheduled time.")
    try:
        await enqueue_job(job.id, job.job_type)
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Queue is unavailable.") from exc
    job.status = JobStatus.QUEUED
    job.last_error_code = ""
    db.commit()
    return {"id": job.id, "status": job.status.value}

@app.get("/api/v1/admin/publications", dependencies=[Depends(require_admin)])
async def list_publications(db: Session = Depends(get_db), limit: int = 50):
    from app.models import Publication
    limit = min(max(limit, 1), 100)
    rows = db.scalars(select(Publication).order_by(Publication.created_at.desc()).limit(limit)).all()
    return [{"id": x.id, "content_id": x.content_id, "asset_external_id": x.asset_external_id,
             "status": x.status, "platform_post_id": x.platform_post_id,
             "error_code": x.error_code, "created_at": x.created_at.isoformat()} for x in rows]

@app.get("/api/v1/admin/analytics", dependencies=[Depends(require_admin)])
async def admin_analytics(db: Session = Depends(get_db)):
    def count(model, *conditions):
        return db.scalar(select(func.count()).select_from(model).where(*conditions)) if conditions else db.scalar(select(func.count()).select_from(model))
    job_groups = db.execute(select(Job.status, func.count()).group_by(Job.status)).all()
    content_groups = db.execute(select(ContentItem.status, func.count()).group_by(ContentItem.status)).all()
    return {
        "assets": {"pages": count(Asset, Asset.asset_type == AssetType.PAGE),
                   "enabled_pages": count(Asset, Asset.asset_type == AssetType.PAGE, Asset.is_enabled.is_(True)),
                   "profiles": count(Asset, Asset.asset_type == AssetType.PROFILE)},
        "content": {str(status): total for status, total in content_groups},
        "jobs": {status.value: total for status, total in job_groups},
        "publications": {status: count(Publication, Publication.status == status)
                         for status in ["published", "failed", "uncertain", "submitting"]},
        "interactions": {status: count(InteractionAction, InteractionAction.status == status)
                         for status in ["published", "failed", "uncertain", "submitting"]},
        "webhook_events": count(WebhookEvent)
    }

@app.get("/api/v1/admin/audit", dependencies=[Depends(require_admin)])
async def list_audit_logs(db: Session = Depends(get_db), limit: int = 100):
    limit = min(max(limit, 1), 200)
    rows = db.scalars(select(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit)).all()
    return [{"id": x.id, "actor": x.actor, "action": x.action,
             "resource_type": x.resource_type, "resource_id": x.resource_id,
             "outcome": x.outcome, "details": x.details,
             "created_at": x.created_at.isoformat()} for x in rows]

@app.get("/api/v1/admin/jobs", dependencies=[Depends(require_admin)])
async def list_jobs(db: Session = Depends(get_db), limit: int = 50):
    limit = min(max(limit, 1), 100)
    rows = db.scalars(select(Job).order_by(Job.created_at.desc()).limit(limit)).all()
    return [{"id": x.id, "job_type": x.job_type, "status": x.status.value,
             "attempts": x.attempts, "created_at": x.created_at.isoformat()} for x in rows]

@app.get("/webhooks/meta")
async def verify_meta_webhook(request: Request):
    query = request.query_params
    mode, token, challenge = query.get("hub.mode"), query.get("hub.verify_token"), query.get("hub.challenge")
    if mode == "subscribe" and token and token == settings.meta_webhook_verify_token and challenge:
        return Response(content=challenge, media_type="text/plain")
    raise HTTPException(status_code=403, detail="Webhook verification failed")

@app.post("/webhooks/meta")
async def receive_meta_webhook(request: Request, db: Session = Depends(get_db)):
    raw = await request.body()
    if not verify_meta_signature(raw, request.headers.get("X-Hub-Signature-256")):
        raise HTTPException(status_code=401, detail="Invalid webhook signature")
    try:
        payload = json.loads(raw)
    except ValueError:
        raise HTTPException(status_code=400, detail="Webhook payload is not valid JSON.")
    webhook_object = payload.get("object")
    if webhook_object not in {"page", "user"} or not isinstance(payload.get("entry"), list):
        raise HTTPException(status_code=400, detail="Unsupported Meta webhook payload.")
    event_hash = hashlib.sha256(raw).hexdigest()
    existing = db.scalar(select(WebhookEvent).where(WebhookEvent.event_hash == event_hash))
    if existing:
        return {"received": True, "duplicate": True}
    entries = payload.get("entry", [])
    event = WebhookEvent(event_hash=event_hash, event_type=f"{webhook_object}.feed",
        object_id=str(entries[0].get("id", "")) if entries else "", payload=payload, status="received")
    db.add(event)
    db.flush()
    job_type = "meta.feed_event" if webhook_object == "page" else "meta.user_feed_event"
    job = Job(job_type=job_type, payload={"event_id": event.id},
        idempotency_key=f"webhook:{event_hash}", status=JobStatus.QUEUED)
    db.add(job)
    db.commit()
    try:
        await enqueue_job(job.id, job.job_type)
    except Exception:
        job.status = JobStatus.RETRY_WAIT
        job.last_error_code = "queue_unavailable"
        db.commit()
    return {"received": True, "duplicate": False}

frontend_dir = Path(__file__).resolve().parent.parent / "frontend"
if frontend_dir.exists():
    app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="dashboard")
