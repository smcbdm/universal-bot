import pytest
from app.services.research import SourceCandidate, normalize_source, assess_source_evidence

def test_normalize_https_source():
    item = normalize_source(SourceCandidate(url="https://Example.com/story/"))
    assert item["canonical_url"] == "https://example.com/story"
    assert item["verification_status"] == "unverified"

def test_reject_http_source():
    with pytest.raises(ValueError):
        normalize_source(SourceCandidate(url="http://example.com"))

def test_conflicting_evidence_is_not_corroborated():
    result = assess_source_evidence(has_primary_source=True, corroborating_sources=2, conflicts_found=True)
    assert result["status"] == "conflicting"
    assert result["requires_human_review"]

def test_corroborated_requires_primary_and_other_sources():
    result = assess_source_evidence(has_primary_source=True, corroborating_sources=1, conflicts_found=False)
    assert result["status"] == "corroborated"
