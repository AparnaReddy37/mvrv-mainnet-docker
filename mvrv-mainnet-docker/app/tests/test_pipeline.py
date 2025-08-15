from datetime import datetime, timezone
from sqlalchemy import text
from app.common.db import SessionLocal, init_schema
from app.pipelines import compute_hourly

def test_compute_hourly_demo_mode():
    init_schema()
    compute_hourly(datetime(2025,8,15,12,0,0,tzinfo=timezone.utc))
    with SessionLocal() as s:
        for chain in ("btc","sol"):
            r = s.execute(text("SELECT mvrv FROM mvrv WHERE chain=:c ORDER BY ts DESC LIMIT 1"), {"c": chain}).fetchone()
            assert r is not None and r.mvrv > 0
