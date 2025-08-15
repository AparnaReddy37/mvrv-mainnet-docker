# Runbook

## Demo Mode (Local)

1. `make up`
2. `make seed`
3. `make hourly` (manual tick)
4. `make daily` (manual daily aggregation)

## Real Mode

1. Provision nodes:
   - **Bitcoin Core** with txindex and RPC enabled.
   - **Solana** mainnet validator or RPC node with archival strategy suitable for your retention.
2. Set `.env` with `MODE=real` and the RPC URLs.
3. Implement adapters in:
   - `app/bitcoin/adapters.py`
   - `app/solana/adapters.py`
4. `make up`

## Troubleshooting

- If Timescale hypertable creation fails, the app continues using standard Postgres tables.
- Check `docker compose logs -f` for structured JSON logs.
- Use `make test` to validate the environment.
