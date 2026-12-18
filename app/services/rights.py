from dataclasses import dataclass

@dataclass(frozen=True)
class MediaRightsEvidence:
    license_name: str
    license_url: str
    permission_evidence: str
    attribution_required: bool = True

def may_publish_media(evidence: MediaRightsEvidence | None) -> bool:
    if evidence is None:
        return False
    # A named license alone is not enough; retain a verifiable license or permission record.
    return bool(evidence.license_name.strip() and
                (evidence.license_url.startswith("https://") or evidence.permission_evidence.strip()))
