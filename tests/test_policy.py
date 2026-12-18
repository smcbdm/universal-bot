from app.policy import can_publish, can_react

def test_profile_publishing_is_blocked():
    decision = can_publish(asset_type="profile", asset_enabled=True, publishing_enabled=True,
                           content_status="approved", sources_verified=True, media_rights_ok=True)
    assert not decision.allowed

def test_publishing_disabled_by_default():
    decision = can_publish(asset_type="page", asset_enabled=True, publishing_enabled=False,
                           content_status="approved", sources_verified=True, media_rights_ok=True)
    assert not decision.allowed

def test_unverified_sources_block_publication():
    decision = can_publish(asset_type="page", asset_enabled=True, publishing_enabled=True,
                           content_status="approved", sources_verified=False, media_rights_ok=True)
    assert not decision.allowed

def test_approved_page_content_passes_deterministic_policy():
    decision = can_publish(asset_type="page", asset_enabled=True, publishing_enabled=True,
                           content_status="approved", sources_verified=True, media_rights_ok=True)
    assert decision.allowed

def test_reactions_are_blocked():
    assert not can_react(asset_type="page", operation="create_reaction").allowed
