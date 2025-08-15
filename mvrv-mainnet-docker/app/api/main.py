from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy import text
from ..common.db import SessionLocal, init_schema
from ..common.logging import get_logger

app = FastAPI(title="MVRV API", version="1.0.0")
log = get_logger("api")

@app.on_event("startup")
def on_startup():
    init_schema()
    log.info("api_started")

@app.get("/health")
def health():
    return {"ok": True}

class HistoryQuery(BaseModel):
    start: str | None = None
    end: str | None = None
    interval: str = "hour"   # hour|day
    limit: int | None = None

@app.get("/mvrv/{chain}/latest")
def get_latest(chain: str):
    chain = chain.lower()
    if chain not in ("btc", "sol"):
        raise HTTPException(400, "chain must be btc|sol")
    with SessionLocal() as s:
        row = s.execute(text("SELECT ts, mvrv FROM mvrv WHERE chain=:c ORDER BY ts DESC LIMIT 1"), {"c": chain}).fetchone()
        if not row:
            raise HTTPException(404, "no data")
        return {"chain": chain, "ts": row.ts.isoformat(), "mvrv": row.mvrv}

@app.get("/mvrv/{chain}/history")
def get_history(chain: str, start: str | None = None, end: str | None = None, interval: str = "hour", limit: int | None = None):
    chain = chain.lower()
    if chain not in ("btc", "sol"):
        raise HTTPException(400, "chain must be btc|sol")
    if interval not in ("hour","day"):
        raise HTTPException(400, "interval must be hour|day")

    with SessionLocal() as s:
        if start and end:
            q = text("SELECT ts, mvrv FROM mvrv WHERE chain=:c AND ts BETWEEN :a AND :b ORDER BY ts")
            rows = s.execute(q, {"c": chain, "a": start, "b": end}).fetchall()
        else:
            q = text("SELECT ts, mvrv FROM mvrv WHERE chain=:c ORDER BY ts DESC" + (" LIMIT :lim" if limit else ""))
            rows = s.execute(q, {"c": chain, "lim": limit} if limit else {"c": chain}).fetchall()
        return {"chain": chain, "points": [{"ts": r.ts.isoformat(), "mvrv": r.mvrv} for r in rows[::-1]]}
