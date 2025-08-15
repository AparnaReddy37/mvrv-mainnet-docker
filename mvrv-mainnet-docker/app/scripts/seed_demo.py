"""
Seeds demo CSVs into DB as historical points so the API has data immediately.
"""
from datetime import datetime, timezone
from sqlalchemy import text
import pandas as pd
from ..common.db import SessionLocal
from ..common.logging import get_logger
from ..common.utils import utcnow

log = get_logger("seed")

def _load(path):
    return pd.read_csv(path, parse_dates=["ts"])

def main():
    with SessionLocal() as s, s.begin():
        for name, table, col in [
            ("app/data/btc_price_demo.csv", "prices", "price_usd"),
            ("app/data/sol_price_demo.csv", "prices", "price_usd"),
            ("app/data/btc_supply_demo.csv", "supply", "supply"),
            ("app/data/sol_supply_demo.csv", "supply", "supply"),
            ("app/data/btc_realized_demo.csv", "realized_cap", "realized_cap_usd"),
            ("app/data/sol_realized_demo.csv", "realized_cap", "realized_cap_usd"),
        ]:
            df = _load(name)
            chain = "btc" if name.startswith("app/data/btc_") else "sol"
            for _, row in df.iterrows():
                s.execute(text(f"INSERT INTO {table}(chain, ts, {col}) VALUES (:c, :t, :v) ON CONFLICT (chain, ts) DO NOTHING"),
                          {"c": chain, "t": row.ts.to_pydatetime().replace(tzinfo=timezone.utc), "v": float(row[col])})
        # backfill market_cap and mvrv for seeded timestamps
        s.execute(text("""
            INSERT INTO market_cap(chain, ts, market_cap_usd)
            SELECT p.chain, p.ts, p.price_usd * s.supply
            FROM prices p JOIN supply s ON p.chain=s.chain AND p.ts=s.ts
            ON CONFLICT (chain, ts) DO NOTHING
        """))
        s.execute(text("""
            INSERT INTO mvrv(chain, ts, mvrv)
            SELECT p.chain, p.ts, (p.price_usd * s.supply)/r.realized_cap_usd
            FROM prices p
            JOIN supply s ON p.chain=s.chain AND p.ts=s.ts
            JOIN realized_cap r ON p.chain=r.chain AND p.ts=r.ts
            WHERE r.realized_cap_usd > 0
            ON CONFLICT (chain, ts) DO NOTHING
        """))
        log.info("seed_complete")
if __name__ == "__main__":
    main()
