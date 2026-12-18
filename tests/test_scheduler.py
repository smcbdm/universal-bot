from datetime import datetime, timezone
from app.services.scheduler import make_idempotency_key, retry_delay_seconds

def test_job_key_is_stable_for_same_schedule():
    scheduled = datetime(2026, 12, 19, 12, 0, tzinfo=timezone.utc)
    assert make_idempotency_key("publish", {"page": 1}, scheduled) == make_idempotency_key("publish", {"page": 1}, scheduled)

def test_job_key_changes_for_different_payload():
    scheduled = datetime(2026, 12, 19, 12, 0, tzinfo=timezone.utc)
    assert make_idempotency_key("publish", {"page": 1}, scheduled) != make_idempotency_key("publish", {"page": 2}, scheduled)

def test_retry_backoff_is_bounded():
    assert retry_delay_seconds(0) == 15
    assert retry_delay_seconds(20) == 3600
