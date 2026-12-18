import hashlib
import hmac
from fastapi import Header, HTTPException
from app.config import get_settings

async def require_admin(authorization: str | None = Header(default=None)) -> None:
    expected = f"Bearer {get_settings().admin_api_key}"
    if not authorization or not hmac.compare_digest(authorization, expected):
        raise HTTPException(status_code=401, detail="Unauthorized")

def verify_meta_signature(raw_body: bytes, signature: str | None) -> bool:
    settings = get_settings()
    if not settings.meta_app_secret or not signature:
        return False
    expected = "sha256=" + hmac.new(
        settings.meta_app_secret.encode(), raw_body, hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(expected, signature)
