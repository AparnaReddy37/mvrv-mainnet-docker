"""
Adapters for prices, supply, and realized cap.

In demo mode we load deterministic synthetic data from CSVs.
In real mode, these functions delegate to per-chain adapters in app/bitcoin and app/solana.
"""
import os
from datetime import datetime, timedelta, timezone
import pandas as pd
from .common.config import get_settings
from .common.utils import floor_hour, floor_day, utcnow
from .common.logging import get_logger

log = get_logger("sources")

DATA_DIR = "/app/app/data"

def _csv_path(name: str) -> str:
    return os.path.join(DATA_DIR, name)

def _load_csv(name: str) -> pd.DataFrame:
    path = _csv_path(name)
    df = pd.read_csv(path, parse_dates=["ts"])
    # Check if timestamps are already timezone-aware
    if df["ts"].dt.tz is None:
        df["ts"] = df["ts"].dt.tz_localize("UTC")
    else:
        # If already timezone-aware, ensure they're in UTC
        df["ts"] = df["ts"].dt.tz_convert("UTC")
    return df

def _select_point(df: pd.DataFrame, ts: datetime, interval: str, col: str) -> list[tuple[datetime, float]]:
    ts = floor_hour(ts) if interval == "hour" else floor_day(ts)
    row = df.loc[df["ts"] == ts]
    if row.empty:
        # pick the latest past
        past_data = df[df["ts"] <= ts]
        if past_data.empty:
            # If no past data, try to get the earliest available data
            if df.empty:
                raise ValueError(f"No data available for {interval}")
            row = df.head(1)
        else:
            row = past_data.tail(1)
    
    if row.empty:
        raise ValueError(f"No data for {ts}")
    
    return [(row["ts"].iloc[0].to_pydatetime(), float(row[col].iloc[0]))]

def load_price_points(chain: str, ts: datetime, interval: str):
    s = get_settings()
    if s.mode == "demo":
        name = {"btc": "btc_price_demo.csv", "sol": "sol_price_demo.csv"}[chain]
        df = _load_csv(name)
        return _select_point(df, ts, interval, "price_usd")
    else:
        if chain == "btc":
            from .bitcoin.adapters import get_price_points as get_btc_price
            return get_btc_price(ts, interval)
        else:
            from .solana.adapters import get_price_points as get_sol_price
            return get_sol_price(ts, interval)

def load_supply_points(chain: str, ts: datetime, interval: str):
    s = get_settings()
    if s.mode == "demo":
        name = {"btc": "btc_supply_demo.csv", "sol": "sol_supply_demo.csv"}[chain]
        df = _load_csv(name)
        return _select_point(df, ts, interval, "supply")
    else:
        if chain == "btc":
            from .bitcoin.adapters import get_supply_points as get_btc_supply
            return get_btc_supply(ts, interval)
        else:
            from .solana.adapters import get_supply_points as get_sol_supply
            return get_sol_supply(ts, interval)

def load_realized_points(chain: str, ts: datetime, interval: str):
    s = get_settings()
    if s.mode == "demo":
        name = {"btc": "btc_realized_demo.csv", "sol": "sol_realized_demo.csv"}[chain]
        df = _load_csv(name)
        return _select_point(df, ts, interval, "realized_cap_usd")
    else:
        if chain == "btc":
            from .bitcoin.adapters import get_realized_points as get_btc_realized
            return get_btc_realized(ts, interval)
        else:
            from .solana.adapters import get_realized_points as get_sol_realized
            return get_sol_realized(ts, interval)
