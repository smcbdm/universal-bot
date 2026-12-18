from dataclasses import dataclass
from datetime import datetime, timezone
from urllib.parse import urlparse
import hashlib

@dataclass(frozen=True)
class SourceCandidate:
    url: str
    title: str = ""
    publisher: str = ""
    author: str = ""
    published_at: str | None = None

def normalize_source(candidate: SourceCandidate) -> dict:
    parsed = urlparse(candidate.url)
    if parsed.scheme != "https" or not parsed.netloc:
        raise ValueError("Only absolute HTTPS source URLs are accepted.")
    if parsed.username or parsed.password:
        raise ValueError("Credential-bearing URLs are not accepted.")
    canonical = f"https://{parsed.netloc.lower()}{parsed.path.rstrip('/')}"
    return {
        "url": candidate.url,
        "canonical_url": canonical,
        "title": candidate.title.strip()[:500],
        "publisher": candidate.publisher.strip()[:255],
        "author": candidate.author.strip()[:255],
        "published_at": candidate.published_at,
        "accessed_at": datetime.now(timezone.utc).isoformat(),
        "source_key": hashlib.sha256(canonical.encode()).hexdigest(),
        "verification_status": "unverified",
    }

def assess_source_evidence(*, has_primary_source: bool, corroborating_sources: int,
                           conflicts_found: bool) -> dict:
    if conflicts_found:
        status = "conflicting"
    elif has_primary_source and corroborating_sources >= 1:
        status = "corroborated"
    elif has_primary_source:
        status = "primary_only"
    else:
        status = "unverified"
    return {"status": status, "corroborating_sources": max(0, corroborating_sources),
            "requires_human_review": status != "corroborated"}
