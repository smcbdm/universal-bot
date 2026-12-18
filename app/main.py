from pathlib import Path
from fastapi import FastAPI, Request, Response, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.config import get_settings
from app.security import require_admin, verify_meta_signature

settings = get_settings()
app = FastAPI(title=settings.app_name, version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type", "X-Hub-Signature-256"],
)

@app.get("/health")
async def health():
    return {"status": "ok", "service": "universal-bot-api"}

@app.get("/api/v1/admin/status", dependencies=[Depends(require_admin)])
async def admin_status():
    return {
        "application": settings.app_name,
        "environment": settings.app_env,
        "meta_graph_version": settings.meta_graph_version,
        "publishing_enabled": False,
        "connected_pages": 0,
        "note": "Meta credentials and assets have not been connected."
    }

@app.get("/webhooks/meta")
async def verify_meta_webhook(request: Request):
    query = request.query_params
    mode = query.get("hub.mode")
    token = query.get("hub.verify_token")
    challenge = query.get("hub.challenge")
    if mode == "subscribe" and token and token == settings.meta_webhook_verify_token and challenge:
        return Response(content=challenge, media_type="text/plain")
    raise HTTPException(status_code=403, detail="Webhook verification failed")

@app.post("/webhooks/meta")
async def receive_meta_webhook(request: Request):
    raw = await request.body()
    signature = request.headers.get("X-Hub-Signature-256")
    if not verify_meta_signature(raw, signature):
        raise HTTPException(status_code=401, detail="Invalid webhook signature")
    return {"received": True}

frontend_dir = Path(__file__).resolve().parent.parent / "frontend"
if frontend_dir.exists():
    app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="dashboard")
