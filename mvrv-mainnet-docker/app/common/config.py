"""
Shared configuration utilities.
"""
from pydantic import BaseModel
from functools import lru_cache
import os

class Settings(BaseModel):
    mode: str = os.getenv("MODE", "demo")  # demo | real
    # RPC URLs (real mode)
    bitcoin_rpc_url: str | None = os.getenv("BITCOIN_RPC_URL")
    solana_rpc_url: str | None = os.getenv("SOLANA_RPC_URL")

    # DB
    pg_db: str = os.getenv("POSTGRES_DB", "mvrv")
    pg_user: str = os.getenv("POSTGRES_USER", "mvrv")
    pg_password: str = os.getenv("POSTGRES_PASSWORD", "mvrv")
    pg_host: str = os.getenv("POSTGRES_HOST", "db")
    pg_port: int = int(os.getenv("POSTGRES_PORT", "5432"))

    # Supply mode
    btc_supply_mode: str = os.getenv("BTC_SUPPLY_MODE", "static")  # static|rpc (real)
    sol_supply_mode: str = os.getenv("SOL_SUPPLY_MODE", "static")  # static|rpc (real)

@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
