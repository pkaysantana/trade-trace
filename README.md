# TradeTrace

TradeTrace is an early backend/API prototype for analyzing Hyperliquid trade-ledger data. It focuses on reconstructing position history from fills, calculating simple PnL metrics, and demonstrating deposit-adjusted leaderboard logic behind a FastAPI interface.

This is not presented as a deployed trading system. PostgreSQL, Redis, Docker, Render, and Railway files are included as optional scaffolding, but the verified path in this repo is the local FastAPI app and deterministic offline test suite.

## Implemented

- FastAPI endpoints for health, raw trades, reconstructed position history, current position view, simple PnL, deposits, leaderboard, and deposit-adjusted leaderboard.
- A datasource interface (`IDataSource`) so routes can run against the live Hyperliquid gateway, a persistence-backed repository, or deterministic test fakes.
- Position reconstruction from normalized trade fills, including lifecycle taint flags for builder-attribution experiments.
- API tests that use dependency-injected fake data and do not call the live Hyperliquid API.
- Optional Redis cache wrapper and PostgreSQL repository scaffolding.

## Repository layout

```text
src/
  api/main.py                         FastAPI app and route handlers
  core/entities/                      Pydantic response/domain models
  core/interfaces/datasource.py       Datasource abstraction used by routes
  core/use_cases/                     Position/PnL/taint logic
  infrastructure/gateways/            Live Hyperliquid gateway and local mock
  infrastructure/cache/               Optional Redis cache wrapper
  infrastructure/persistence/         Optional PostgreSQL repository scaffold
tests/                                Offline API tests with fake datasource
```

## Setup

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest -q
uvicorn src.api.main:app --reload
```

Open `http://localhost:8000/docs` for Swagger UI once the app is running.

## Useful endpoints

| Endpoint | Purpose |
| --- | --- |
| `GET /health` | Local health check; does not depend on external services. |
| `GET /v1/trades?user=...&coin=BTC` | Normalized trade fills from the configured datasource. |
| `GET /v1/positions/history?user=...&coin=BTC` | Position snapshots reconstructed from fills. |
| `GET /v1/pnl?user=...&coin=BTC` | Simple single-coin PnL view. Omit `coin` or use `coin=portfolio` for a small fixed coin set. |
| `GET /v1/deposits?user=...` | Deposit/withdrawal aggregate from the datasource. |
| `GET /v1/positions/current?user=...&coin=BTC` | Current position/risk fields when provided by the datasource. |
| `GET /v1/leaderboard?coin=BTC` | PnL/ROI leaderboard over the datasource's active-user set. |
| `GET /v1/leaderboard/fair?coin=BTC` | Deposit-adjusted leaderboard prototype. |

## Testing

```bash
pytest -q
python -m compileall src tests
```

The API tests override `get_datasource` with a deterministic fake datasource in `tests/conftest.py`. They are intended to be reliable offline and should not instantiate `HLPublicGateway` or call `api.hyperliquid.xyz`.

No live integration tests are enabled by default. If live Hyperliquid integration tests are added later, they should be marked as integration tests and skipped unless an explicit environment variable such as `RUN_INTEGRATION_TESTS=1` is set.

## Configuration

| Variable | Required | Notes |
| --- | --- | --- |
| `DATABASE_URL` | No | Enables the optional `/v1/sync` persistence path when a compatible PostgreSQL database is available. |
| `REDIS_URL` | No | Enables best-effort leaderboard caching. If unavailable, caching is disabled. |
| `USE_TESTNET` | No | Listed for future configuration; the current default datasource constructor uses mainnet unless changed in code. |

## Deployment scaffolding

- `Dockerfile` runs the FastAPI app with Uvicorn.
- `docker-compose.yml` starts the API with PostgreSQL and Redis containers for local experimentation.
- `render.yaml` and `railway.json` are deployment scaffolds only; they are not validated by the test suite.

Do not treat these files as evidence of a validated deployment without separately verifying environment variables, database migrations/schema, live gateway access, and service health in the target platform.

## Limitations and future work

- Active-user discovery in the live gateway is focused/stubbed rather than a complete market-wide scanner.
- Historical equity is simplified; accurate ROI would require reliable equity snapshots or a more complete ledger model.
- The live Hyperliquid gateway depends on network access and third-party API availability.
- PostgreSQL and Redis are optional scaffolds and are not covered by the default offline test suite.
- Builder attribution logic is a prototype and should be made configurable before real use.
- Portfolio PnL uses a small fixed list of coins rather than discovering a user's complete universe.

## License

MIT. See `LICENSE`.
