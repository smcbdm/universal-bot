from app.services.content import content_fingerprint, validate_draft

def test_fingerprint_ignores_whitespace_and_case():
    assert content_fingerprint("Hello", "A   useful post") == content_fingerprint(" hello ", "a useful POST")

def test_draft_requires_sources_and_rights():
    errors = validate_draft(title="Title", body="x" * 100, source_ids=[], rights_approved=True)
    assert "source_required" in errors

def test_short_draft_is_rejected():
    errors = validate_draft(title="Title", body="short", source_ids=[1], rights_approved=True)
    assert "body_too_short" in errors
