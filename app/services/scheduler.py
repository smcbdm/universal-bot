import hashlib
import json
from datetime import datetime, timezone

def make_idempotency_key(job_type: str, payload: dict, scheduled_for: datetime | None = None) -> str:
    stable_payload = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    slot = (scheduled_for or datetime.now(timezone.utc)).isoformat()
    digest = hashlib.sha256(f"{job_type}|{slot}|{stable_payload}".encode()).hexdigest()
    return f"{job_type}:{digest}"

def retry_delay_seconds(attempt: int, *, base: int = 15, maximum: int = 3600) -> int:
    if attempt < 0:
        raise ValueError("attempt cannot be negative")
    return min(maximum, base * (2 ** min(attempt, 10)))
