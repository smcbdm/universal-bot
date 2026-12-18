from dataclasses import dataclass

@dataclass(frozen=True)
class PolicyDecision:
    allowed: bool
    reason: str
    requires_review: bool = False

def can_publish(*, asset_type: str, asset_enabled: bool, publishing_enabled: bool,
                content_status: str, sources_verified: bool, media_rights_ok: bool) -> PolicyDecision:
    if asset_type != "page":
        return PolicyDecision(False, "Only Page publishing is enabled by the current capability assessment.")
    if not asset_enabled:
        return PolicyDecision(False, "Target Page is disabled or not connected.")
    if not publishing_enabled:
        return PolicyDecision(False, "Publishing is globally disabled.")
    if content_status != "approved":
        return PolicyDecision(False, "Content has not passed approval.")
    if not sources_verified:
        return PolicyDecision(False, "Sources are missing or not verified.")
    if not media_rights_ok:
        return PolicyDecision(False, "Media rights are missing or not approved.")
    return PolicyDecision(True, "Policy checks passed.", requires_review=True)

def can_react(*, asset_type: str, operation: str) -> PolicyDecision:
    return PolicyDecision(False, "Creating reactions is not supported by the verified Post Reactions edge.")
