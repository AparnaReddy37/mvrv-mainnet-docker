"""
Pipelines for hourly and daily computation.
"""
from datetime import datetime, timezone, timedelta
from sqlalchemy import text
from .common.db import SessionLocal
from .common.utils import floor_hour, floor_day, utcnow
from .common.logging import get_logger
from .sources import load_price_points, load_supply_points, load_realized_points

log = get_logger("pipelines")

CHAINS = ("btc","sol")

def compute_hourly(now: datetime | None = None):
    now = now or utcnow()
    ts = floor_hour(now)
    with SessionLocal() as s, s.begin():
        for chain in CHAINS:
            # price (USD), supply (units), realized cap (USD)
            price = load_price_points(chain, ts, "hour")[0][1]
            supply = load_supply_points(chain, ts, "hour")[0][1]
            realized = load_realized_points(chain, ts, "hour")[0][1]
            market_cap = price * supply
            mvrv = market_cap / realized if realized > 0 else None

            s.execute(text("INSERT INTO prices(chain, ts, price_usd) VALUES (:c,:t,:p) ON CONFLICT (chain,ts) DO NOTHING"),
                      {"c": chain, "t": ts, "p": price})
            s.execute(text("INSERT INTO supply(chain, ts, supply) VALUES (:c,:t,:v) ON CONFLICT (chain,ts) DO NOTHING"),
                      {"c": chain, "t": ts, "v": supply})
            s.execute(text("INSERT INTO realized_cap(chain, ts, realized_cap_usd) VALUES (:c,:t,:r) ON CONFLICT (chain,ts) DO NOTHING"),
                      {"c": chain, "t": ts, "r": realized})
            s.execute(text("INSERT INTO market_cap(chain, ts, market_cap_usd) VALUES (:c,:t,:m) ON CONFLICT (chain,ts) DO NOTHING"),
                      {"c": chain, "t": ts, "m": market_cap})
            s.execute(text("INSERT INTO mvrv(chain, ts, mvrv) VALUES (:c,:t,:x) ON CONFLICT (chain,ts) DO NOTHING"),
                      {"c": chain, "t": ts, "x": mvrv})

            log.info("hourly_computed", chain=chain, ts=str(ts), price=price, supply=supply, realized=realized, market=market_cap, mvrv=mvrv)

def compute_daily(now: datetime | None = None):
    now = now or utcnow()
    day = floor_day(now)
    day_end = day + timedelta(days=1)
    with SessionLocal() as s, s.begin():
        for chain in CHAINS:
            # aggregate from hourly
            rows = s.execute(text("SELECT price_usd, supply, realized_cap_usd FROM prices p JOIN supply s ON p.chain=s.chain AND p.ts=s.ts JOIN realized_cap r ON p.chain=r.chain AND p.ts=r.ts WHERE p.chain=:c AND p.ts >= :a AND p.ts < :b"),
                             {"c": chain, "a": day, "b": day_end}).fetchall()
            if not rows:
                continue
            # Simple daily aggregation = last hourly of the day (or use avg for price)
            price = rows[-1].price_usd
            supply = rows[-1].supply
            realized = rows[-1].realized_cap_usd
            market_cap = price * supply
            mvrv = market_cap / realized if realized > 0 else None

            s.execute(text("INSERT INTO prices(chain, ts, price_usd) VALUES (:c,:t,:p) ON CONFLICT (chain,ts) DO NOTHING"),
                      {"c": chain, "t": day, "p": price})
            s.execute(text("INSERT INTO supply(chain, ts, supply) VALUES (:c,:t,:v) ON CONFLICT (chain,ts) DO NOTHING"),
                      {"c": chain, "t": day, "v": supply})
            s.execute(text("INSERT INTO realized_cap(chain, ts, realized_cap_usd) VALUES (:c,:t,:r) ON CONFLICT (chain,ts) DO NOTHING"),
                      {"c": chain, "t": day, "r": realized})
            s.execute(text("INSERT INTO market_cap(chain, ts, market_cap_usd) VALUES (:c,:t,:m) ON CONFLICT (chain,ts) DO NOTHING"),
                      {"c": chain, "t": day, "m": market_cap})
            s.execute(text("INSERT INTO mvrv(chain, ts, mvrv) VALUES (:c,:t,:x) ON CONFLICT (chain,ts) DO NOTHING"),
                      {"c": chain, "t": day, "x": mvrv})

            log.info("daily_aggregated", chain=chain, ts=str(day), price=price, supply=supply, realized=realized, market=market_cap, mvrv=mvrv)
