from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

from sentinelai.services.detection import ERROR_THRESHOLD, WINDOW_MINUTES


def test_detection_threshold_is_five_events() -> None:
    assert ERROR_THRESHOLD == 5


def test_detection_window_is_five_minutes() -> None:
    assert WINDOW_MINUTES == 5


def test_demo_event_timestamp_is_recent() -> None:
    now = datetime.now(timezone.utc)
    sample = SimpleNamespace(occurred_at=now - timedelta(seconds=10))
    assert sample.occurred_at >= now - timedelta(minutes=WINDOW_MINUTES)
