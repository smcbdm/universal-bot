import hashlib
import re

def normalize_text(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip().casefold()

def content_fingerprint(title: str, body: str) -> str:
    normalized = normalize_text(title) + "\n" + normalize_text(body)
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()

def validate_draft(*, title: str, body: str, source_ids: list[int],
                   rights_approved: bool) -> list[str]:
    errors = []
    if not title.strip():
        errors.append("title_required")
    if len(body.strip()) < 80:
        errors.append("body_too_short")
    if not source_ids:
        errors.append("source_required")
    if not rights_approved:
        errors.append("media_rights_not_approved")
    return errors
