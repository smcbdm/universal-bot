from pathlib import Path
from fastapi import FastAPI, Request, Response, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.config import get_settings
from app.database import get_db
from app.models import Asset, AssetType, ContentItem, SourceRecord, MediaRights, Job, AuditLog
from app.security import require_admin, verify_meta_signature
from app.services.content import content_fingerprint, validate_draft

settings = get_settings()
app = FastAPI(title=settings.app_name, version="0.2.1")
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

@app.get("/health")
async def health():
    return {"status": "ok", "service": "universal-bot-api"}

@app.get("/api/v1/admin/status", dependencies=[Depends(require_admin)])
async def admin_status(db: Session = Depends(get_db)):
    pages = db.scalar(select(func.count()).select_from(Asset).where(
        Asset.asset_type == AssetType.PAGE, Asset.is_enabled.is_(True))) or 0
    return {"application": settings.app_name, "environment": settings.app_env,
            "meta_graph_version": settings.meta_graph_version, "publishing_enabled": False,
            "connected_pages": pages,
            "note": "Publishing remains disabled until Meta integration is configured and tested."}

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

@app.get("/api/v1/admin/content", dependencies=[Depends(require_admin)])
async def list_content(db: Session = Depends(get_db), limit: int = 50):
    limit = min(max(limit, 1), 100)
    rows = db.scalars(select(ContentItem).order_by(ContentItem.created_at.desc()).limit(limit)).all()
    return [{"id": x.id, "title": x.title, "status": x.status, "source_ids": x.source_ids,
             "content_hash": x.content_hash, "created_at": x.created_at.isoformat()} for x in rows]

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
    rights_ok = all(x.approved_for_publication for x in rights_rows)
    errors = validate_draft(title=payload.title, body=payload.body,
                            source_ids=payload.source_ids, rights_approved=rights_ok)
    if errors:
        raise HTTPException(status_code=422, detail={"validation_errors": errors})
    row = ContentItem(title=payload.title, body=payload.body, source_ids=payload.source_ids,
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
async def receive_meta_webhook(request: Request):
    raw = await request.body()
    if not verify_meta_signature(raw, request.headers.get("X-Hub-Signature-256")):
        raise HTTPException(status_code=401, detail="Invalid webhook signature")
    return {"received": True}

frontend_dir = Path(__file__).resolve().parent.parent / "frontend"
if frontend_dir.exists():
    app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="dashboard")
