# Requirements Compliance Table

| Requirement | Bitcoin | Solana | Common |
|---|---|---|---|
| Mainnet-only data sourcing | **Real mode**: Use Bitcoin Core RPC (self-operated). *Demo mode uses synthetic data for local testing.* | **Real mode**: Use Solana JSON-RPC/validator. *Demo mode uses synthetic data for local testing.* | No third-party aggregators. |
| Calculate market & realized cap | Market=price*supply; Realized requires UTXO-last-move index (to be implemented per policy). | Market=price*supply; Realized requires account/UTXO last-move + creation-time pricing. | Precision + normalization ensured by schema. |
| Time-series storage | Postgres (+ Timescale hypertables when available). | Same | Same |
| Cadence | Hourly compute + daily aggregation via worker. | Same | UTC aligned |
| Access layer | FastAPI endpoints for latest/history | Same | Secure container network; add auth if needed |
| Error handling/logging | Structured logging; idempotent inserts | Same | Same |
| Automated tests | Pytest demo-mode baseline | Same | Integration sanity checks |

> **Note:** The real-mode “price from native activity” is intentionally pluggable to meet organizational methodology and mainnet-node constraints.
