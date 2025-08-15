"""
DB session / init helpers.
"""
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from .config import get_settings
from .logging import get_logger

log = get_logger("db")

def _dsn() -> str:
    s = get_settings()
    return f"postgresql+psycopg2://{s.pg_user}:{s.pg_password}@{s.pg_host}:{s.pg_port}/{s.pg_db}"

engine = create_engine(_dsn(), pool_pre_ping=True, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS prices (
    chain TEXT NOT NULL,
    ts TIMESTAMPTZ NOT NULL,
    price_usd DOUBLE PRECISION NOT NULL,
    PRIMARY KEY (chain, ts)
);
CREATE TABLE IF NOT EXISTS supply (
    chain TEXT NOT NULL,
    ts TIMESTAMPTZ NOT NULL,
    supply DOUBLE PRECISION NOT NULL,
    PRIMARY KEY (chain, ts)
);
CREATE TABLE IF NOT EXISTS realized_cap (
    chain TEXT NOT NULL,
    ts TIMESTAMPTZ NOT NULL,
    realized_cap_usd DOUBLE PRECISION NOT NULL,
    PRIMARY KEY (chain, ts)
);
CREATE TABLE IF NOT EXISTS market_cap (
    chain TEXT NOT NULL,
    ts TIMESTAMPTZ NOT NULL,
    market_cap_usd DOUBLE PRECISION NOT NULL,
    PRIMARY KEY (chain, ts)
);
CREATE TABLE IF NOT EXISTS mvrv (
    chain TEXT NOT NULL,
    ts TIMESTAMPTZ NOT NULL,
    mvrv DOUBLE PRECISION NOT NULL,
    PRIMARY KEY (chain, ts)
);
"""

def init_schema() -> None:
    with engine.begin() as conn:
        conn.execute(text(SCHEMA_SQL))
        # Try to create Timescale hypertables (best effort)
        try:
            conn.execute(text("CREATE EXTENSION IF NOT EXISTS timescaledb"))
            for t in ["prices","supply","realized_cap","market_cap","mvrv"]:
                conn.execute(text(f"SELECT create_hypertable('{t}', by_range('ts'), if_not_exists => TRUE)"))
            log.info("timescale_hypertables_created", ok=True)
        except Exception as e:
            log.info("timescale_hypertables_create_failed", error=str(e))
