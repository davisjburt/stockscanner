# Stock Scanner App README

This document lays out the groundwork for a stock-scanning application designed to continuously look for strong prices, technical setups, and trend signals without depending on expensive infrastructure on day one. The most practical approach is a layered system that tracks a curated universe, ingests market data incrementally, computes signals continuously, and surfaces only the most interesting setups to users.[1][2][3]

## Product goal

The application should help users find actionable stock setups by combining live or near-real-time market data, technical indicators, ranking logic, and alerting into one system. Instead of attempting full-market tick-by-tick surveillance, the system should focus on a manageable universe such as a watchlist, index constituents, or filtered symbols because free tiers and lightweight infrastructure are much more realistic at that scale.[1][4]

### Core outcomes

- Continuously ingest price and volume data for selected symbols.[2][5]
- Compute indicators and trend features as new data arrives.[6]
- Run rule-based scans and rank the strongest candidates.[6][7]
- Show users why a symbol triggered, not just that it triggered.[6]
- Store historical data so scans can later be replayed and backtested.[8][9]

## Architecture overview

The system should be split into four main parts: frontend, backend API, background worker, and database. This architecture fits well with a Python-heavy workflow and scales cleanly from an MVP into a more advanced product.[10]

### High-level components

| Component | Responsibility | Recommended choice |
|---|---|---|
| Frontend | Dashboard UI, watchlists, scan results, charts | React + Vite |
| API | Auth, scan definitions, watchlists, query endpoints | Flask or FastAPI |
| Worker | Data ingestion, indicator updates, scan execution, alerts | Python background worker |
| Database | Time-series bars, indicator snapshots, scan hits, users | PostgreSQL |
| Scheduler | Periodic jobs such as refreshes, cleanup, backfills | Render Cron Jobs[3] |
| Hosting | Web app and worker deployment | Render Web Service + Background Worker[10][11] |

## Recommended tech stack

The stack should optimize for speed of development, reliability, and reuse of logic across the API, worker, and future backtesting system. A single-language backend in Python lowers friction because indicator code, data pipelines, and scan logic can all live in shared modules.

### Frontend

- React with Vite for fast local development and dashboard-style UI composition.
- TanStack Query for polling and cache management.
- Tailwind CSS or a lightweight component system for a dense, data-first interface.
- Lightweight charting library for intraday and daily price views.

### Backend

- Flask is the safest first choice because it aligns with existing project habits and prior API work.
- FastAPI becomes attractive if async ingestion, websocket endpoints, or higher-concurrency API patterns become important.[10]
- Shared Python package for indicators, scanner rules, and ranking logic so calculations stay identical everywhere.

### Data layer

- PostgreSQL as the primary relational and time-series store.[9]
- TimescaleDB if available, since it is specifically designed for high-performance time-series workloads on PostgreSQL.[8][9]
- Plain Postgres is sufficient for v1 if TimescaleDB is unavailable.[8]

### Background jobs

- Start with a Render Background Worker for ingestion and scan processing.[10]
- Use Render Cron Jobs for scheduled tasks such as data backfills, cleanup, and periodic rescans.[3]
- Avoid Celery and more complex queue systems until workload patterns prove they are necessary, since simpler job models are easier to operate at the MVP stage.[12]

### Data providers

| Provider | Best use | Notes |
|---|---|---|
| Tiingo | Historical bars, moderate live scanning | Free tier includes 1,000 requests/day and 50/hour; useful for prototypes and watchlist-based scanning.[1] |
| Finnhub | Realtime data and websocket feeds | Documents websocket streaming and a free API tier for realtime market data.[2][13] |
| Financial Modeling Prep | Supplemental quotes and fundamentals | Free access exists, but request volume is limited for constant polling.[4] |
| Alpha Vantage | Learning and tiny demos | Free limits are generally too restrictive for continuous scanning use cases.[14][15] |

## System workflow

The app should process data in a pipeline rather than as one large request-driven app. This makes the UI faster, isolates failures, and avoids recalculating everything whenever a user refreshes the page.[10][9]

### End-to-end flow

1. **Universe selection**: choose the stocks worth monitoring, such as S&P 500, Nasdaq 100, or a user watchlist.[1]
2. **Ingestion**: pull bars on a schedule or receive live updates over websocket from a provider such as Finnhub.[2][5]
3. **Normalization**: convert provider responses into one internal market-data format before saving.
4. **Feature calculation**: compute rolling indicators such as moving averages, RSI, ATR, volume ratios, and trend slope.[6][7]
5. **Scan execution**: apply rule-based filters and produce ranked candidates.[6]
6. **Alert generation**: create records when a symbol crosses a threshold or enters a high-score state.
7. **Frontend delivery**: expose the latest ranked hits, charts, and explanations through API endpoints.

## Suggested database schema

A normalized relational design is enough for the first version. The most important design decision is to separate raw market data from derived indicators and user-facing scan results so the app can both move fast and remain auditable.[8][9]

### Core tables

- `users` — account information and preferences.
- `symbols` — ticker metadata, exchange, sector, and status.
- `watchlists` — named lists owned by users.
- `watchlist_symbols` — join table between watchlists and symbols.
- `bars_1m` — one-minute OHLCV data.
- `bars_5m` — optional aggregated data for faster scanning.
- `bars_1d` — daily bars for higher-level trend context.
- `indicator_snapshots` — latest calculated technical metrics per symbol and timeframe.
- `scan_definitions` — saved rule sets and user-defined scanners.
- `scan_runs` — execution log for each scan cycle.
- `scan_hits` — symbols that matched on a given run, with score and explanation.
- `alerts` — trigger events waiting to be displayed or delivered.

### Important indexes

- `(symbol_id, timestamp)` on each bar table.
- `(scan_definition_id, created_at)` on scan result tables.
- `(user_id, created_at)` on alerts and watchlists.
- Partial indexes for active symbols and unresolved alerts.

## Scanner logic design

The first version should be rule-based and transparent. That makes results explainable and far easier to validate than jumping straight into machine learning.

### First signal categories

- **Trend**: price above short and medium moving averages, rising moving-average slope, higher highs.
- **Momentum**: breakout above recent range, RSI recovery, MACD-style crossover logic.[6][7]
- **Volume**: unusual current volume relative to recent averages.[6]
- **Volatility**: ATR expansion or contraction before a move.[7]
- **Relative strength**: compare symbol performance versus index or sector over the same lookback.

### Scoring model

A practical scoring approach is:

- Hard filters remove invalid candidates, such as low liquidity or price below a chosen floor.
- Remaining candidates receive weighted points for trend, momentum, volume, and confirmation factors.
- Each hit stores both a numeric score and a plain-English explanation such as: `Above 20 SMA, 5-day breakout, volume 2.1x average`.

That explanation layer is important because it makes the scanner useful, debuggable, and trustworthy for users.[6]

## API design

The backend API should serve precomputed information rather than raw heavy calculations whenever possible. That keeps response times low and prevents the frontend from becoming dependent on expensive live recomputation.[10]

### Example routes

#### Auth and user

- `POST /api/auth/register`
- `POST /api/auth/login`
- `GET /api/me`

#### Symbols and watchlists

- `GET /api/symbols`
- `GET /api/watchlists`
- `POST /api/watchlists`
- `POST /api/watchlists/:id/symbols`
- `DELETE /api/watchlists/:id/symbols/:symbolId`

#### Scans

- `GET /api/scans`
- `POST /api/scans`
- `GET /api/scans/:id/results`
- `POST /api/scans/:id/run`
- `GET /api/scans/latest`

#### Market data

- `GET /api/symbols/:ticker/summary`
- `GET /api/symbols/:ticker/bars?timeframe=1d`
- `GET /api/symbols/:ticker/indicators`
- `GET /api/symbols/:ticker/alerts`

#### Alerts

- `GET /api/alerts`
- `PATCH /api/alerts/:id/read`

## Frontend product structure

The frontend should be designed like a dashboard, not a generic marketing app. The UI should emphasize fast scanning, quick filtering, and clear explanations.

### Main screens

- **Dashboard**: top scan hits, recent alerts, broad market summary.
- **Scanner view**: filterable ranked table of candidates.
- **Symbol detail**: chart, indicators, trigger explanation, recent alert history.
- **Watchlists**: user-curated tracking lists.
- **Saved scans**: reusable rule sets with editable conditions.
- **Backtest view** later: historical performance of a scan definition.

### UI priorities

- Fast table interactions and sorting.
- Minimal clicks to inspect why a symbol triggered.
- Strong chart + table pairing.
- Badges or chips for signal categories.
- Mobile support, but desktop-first density because this is an analysis product.

## Worker jobs

A clean worker job model makes the platform easier to scale and reason about. Each job should do one thing and write durable output to the database.[10][3]

### Core jobs

- `refresh_symbol_universe`
- `ingest_intraday_bars`
- `ingest_daily_bars`
- `compute_indicator_snapshots`
- `run_scan_definitions`
- `generate_alerts`
- `cleanup_old_intraday_data`
- `backfill_missing_history`

### Scheduling example

- Every 1 minute: ingest latest bars for tracked symbols.
- Every 2 to 5 minutes: recompute fast indicators and rerun active scans.
- Every 15 minutes: refresh slower features and cleanup stale alert state.
- Nightly: backfill missing bars, refresh metadata, rebuild aggregates.[3]

## Deployment plan

The initial deployment should stay simple and production-oriented. Render supports distinct service types for web apps, workers, and cron jobs, which matches the product architecture directly.[3][10][11]

### Initial environment

- **Web service**: Flask or FastAPI application.
- **Background worker**: ingestion and scanning process.[10]
- **Cron jobs**: scheduled maintenance and backfills.[3]
- **Managed PostgreSQL**: primary database.
- **Environment variables**: provider API keys, DB connection string, secret keys, scan defaults.

### Environment separation

- Local development for rapid iteration.
- Staging environment to validate scan behavior and data quality.
- Production environment once monitoring and alert quality are stable.

## MVP scope

The MVP should be focused enough to build quickly but strong enough to prove the concept.

### Include in v1

- User accounts.
- One curated symbol universe.
- One-minute or five-minute refresh workflow.
- Core technical indicators.
- Rule-based scan builder with a few predefined strategies.
- Ranked scan results.
- Symbol detail view with explanation and chart.
- Watchlists.
- Basic alert feed.

### Defer until later

- Full custom backtesting engine.
- Brokerage integration.
- Mobile app.
- Social features.
- Machine-learning ranking.
- Full-market low-latency streaming.

## Engineering guidelines

The biggest long-term win is shared logic. Indicator calculations, ranking rules, and scan evaluation should live in a single Python module used by the worker, API, and future backtest engine so results stay consistent across the system.

### Development principles

- Keep provider adapters separate from business logic.
- Normalize all external data into one internal schema.
- Store raw bars and derived features separately.
- Log scan runs and explanations for debugging.
- Add retention policies for intraday data because minute-level history grows quickly.[8][9]
- Build scans declaratively, such as JSON-configured conditions, instead of hardcoding every strategy.

## Recommended project structure

```text
stock-scanner/
├── frontend/
│   ├── src/
│   ├── components/
│   ├── pages/
│   └── lib/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── models/
│   │   ├── services/
│   │   ├── providers/
│   │   ├── scanner/
│   │   └── indicators/
│   ├── migrations/
│   └── tests/
├── worker/
│   ├── jobs/
│   ├── schedules/
│   └── runner.py
├── shared/
│   ├── schemas/
│   └── utils/
├── scripts/
├── docs/
└── README.md
```

## Build phases

### Phase 1: Offline prototype

- Load historical bars.
- Compute indicators in batch.
- Run scans on a schedule.
- Expose ranked results in a simple dashboard.[1][4]

### Phase 2: Near-real-time scanner

- Add websocket or short-interval ingestion.[2][5]
- Recompute incremental features.
- Improve alert freshness and symbol detail pages.

### Phase 3: Personalization

- Saved scans.
- User-specific watchlists.
- Custom thresholds and alert preferences.

### Phase 4: Validation and backtesting

- Replay scans on stored historical data.
- Measure hit rate, average move after trigger, and false positives.
- Compare signal quality by market regime.

## Final recommendation

The best MVP is a watchlist-first scanner that refreshes every 1 to 5 minutes, ranks setups with transparent rule-based logic, and stores enough history to validate whether the signals are actually useful. That path fits free or low-cost APIs far better than attempting full-market tick-level surveillance, and it also matches a solo developer workflow much better.[1][4][2][3]
