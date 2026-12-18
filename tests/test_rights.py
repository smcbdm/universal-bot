from app.services.rights import MediaRightsEvidence, may_publish_media

def test_missing_rights_are_rejected():
    assert not may_publish_media(None)

def test_license_without_evidence_is_rejected():
    assert not may_publish_media(MediaRightsEvidence(
        license_name="CC BY", license_url="", permission_evidence=""))

def test_https_license_record_is_accepted_for_review():
    assert may_publish_media(MediaRightsEvidence(
        license_name="CC BY 4.0", license_url="https://creativecommons.org/licenses/by/4.0/",
        permission_evidence="License page checked."))
