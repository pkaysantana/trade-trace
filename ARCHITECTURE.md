# TradeTrace architecture

TradeTrace is organized as an early FastAPI backend/API prototype with a domain-oriented core and replaceable datasource implementations. The goal is to keep trade-ledger analysis testable without requiring live Hyperliquid access during normal development or CI.

## High-level flow

```text
HTTP request
  -> FastAPI route (`src/api/main.py`)
  -> `IDataSource` dependency (`src/core/interfaces/datasource.py`)
  -> live gateway, database repository, or test fake
  -> core use case/model logic
  -> Pydantic response
```

## Layers

### API layer

`src/api/main.py` owns the FastAPI app, dependency injection, request logging, simple rate limiting, and route handlers. The `/health` endpoint is intentionally local-only and should not call external services.

Routes type their datasource dependency as `IDataSource` so tests can override the live gateway with an offline fake. The default runtime datasource is `HLPublicGateway`.

### Core layer

`src/core/entities/` contains Pydantic models for trades, positions, deposits, PnL, and leaderboards.

`src/core/use_cases/position_reconstructor.py` reconstructs position snapshots by sorting trades and applying signed size changes. It also carries a lifecycle taint flag for builder-attribution experiments.

`src/core/use_cases/pnl_calculator.py` contains a simple realized PnL helper. Current API routes also perform lightweight endpoint-specific aggregation.

### Datasource interface

`IDataSource` defines the methods routes need for trades, active users, historical equity, deposits, current positions, and account value. Current-position/account-value methods have safe default implementations so historical-only datasources can still be used without crashing empty-data routes.

### Infrastructure layer

`HLPublicGateway` maps Hyperliquid SDK responses into internal models. Its SDK client is initialized lazily because SDK construction may perform network work. This keeps imports and dependency overrides from accidentally making live API calls.

`PostgresRepo` is an optional persistence scaffold. It can create simple tables and read/write trades, positions, and deposits, but it is not validated by the default tests.

`RedisService` is a best-effort cache wrapper. If `REDIS_URL` is not set or Redis is unavailable, caching is disabled and the API continues without it.

`LocalMockDataSource` is a small local-development mock. The test suite uses its own fake datasource in `tests/conftest.py` to keep test data explicit and isolated.

## Tested behavior

The default test suite is API-level and offline. It verifies that key endpoints return stable response shapes using FastAPI dependency overrides and deterministic fake data. It does not require Docker, Redis, PostgreSQL, or Hyperliquid network access.

Run:

```bash
pip install -r requirements.txt
pytest -q
python -m compileall src tests
```

## Deployment files

- `Dockerfile`: minimal Uvicorn container for the API.
- `docker-compose.yml`: local experiment stack with API, PostgreSQL, and Redis.
- `render.yaml` / `railway.json`: cloud deployment scaffolds, not verified in CI.

## Known limitations

- Active user discovery is not a complete live-market indexing pipeline.
- Historical equity is simplified, so ROI/fair-leaderboard numbers are prototype calculations.
- Live data quality and availability depend on Hyperliquid and network access.
- The persistence and cache layers are scaffolds unless separately configured and tested.
- Builder attribution uses hard-coded prototype assumptions and should be configurable for real use.
