from app.common.utils import floor_hour, floor_day
from datetime import datetime, timezone

def test_floor_hour():
    ts = datetime(2025,8,15,12,34,56,tzinfo=timezone.utc)
    assert floor_hour(ts).hour == 12 and floor_hour(ts).minute == 0

def test_floor_day():
    ts = datetime(2025,8,15,23,59,59,tzinfo=timezone.utc)
    d = floor_day(ts)
    assert d.hour == 0 and d.minute == 0 and d.day == 15
