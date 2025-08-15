"""
Utilities shared across modules.
"""
from datetime import datetime, timezone, timedelta

def utcnow() -> datetime:
    return datetime.now(tz=timezone.utc)

def floor_hour(ts: datetime) -> datetime:
    return ts.replace(minute=0, second=0, microsecond=0)

def floor_day(ts: datetime) -> datetime:
    return ts.replace(hour=0, minute=0, second=0, microsecond=0)

def hour_range(end: datetime, hours: int):
    step = timedelta(hours=1)
    cur = end - hours*step
    while cur <= end:
        yield cur
        cur += step
