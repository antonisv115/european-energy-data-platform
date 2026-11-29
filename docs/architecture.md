
# System Architecture

## Overview

The European Energy Data Platform is a Python-based ETL
pipeline that ingests electricity market data from the
Energy-Charts API and stores validated records in PostgreSQL.

The V1 implementation focuses on German electricity
generation and DE-LU day-ahead electricity prices.

## Pipeline Flow

```mermaid
flowchart TD
    A["run_pipeline.py<br/>CLI date range"] --> B["pipeline.py<br/>Daily orchestration"]

    B --> C{"Raw data cached?"}

    C -->|No| D["Energy-Charts API"]
    D --> E["Save raw JSON<br/>and metadata"]

    C -->|Yes| F["Load raw JSON"]
    E --> F

    F --> G["Data quality validation"]
    G --> H["Transform to records"]

    H --> I["PostgreSQL transaction"]

    I --> J["electricity_prices"]
    I --> K["electricity_generation"]

    J --> L["SQL Analytics"]
    K --> L
```

## Main Components

| Component | Responsibility |
|---|---|
| `api.py` | HTTP requests, timeouts and retries |
| `raw_storage.py` | Raw JSON and metadata persistence |
| `data_quality.py` | Dataset and daily coverage validation |
| `transform.py` | UTC conversion and record transformation |
| `db.py` | PostgreSQL connection configuration |
| `loader.py` | Parameterized SQL upserts |
| `pipeline.py` | Daily ETL orchestration |
| `run_pipeline.py` | Command-line execution and logging |

## Data Sources

### Electricity Prices

- Source: Energy-Charts API
- Endpoint: `/v2/price`
- Bidding zone: `DE-LU`
- Series: `day_ahead_price`
- Unit: EUR/MWh

### Electricity Generation

- Source: Energy-Charts API
- Endpoint: `/v2/public_power`
- Country: `de`
- Selected generation technologies: 15
- Unit: MW

Both datasets use 15-minute intervals.

## Data Storage

Raw API responses are stored locally as JSON together
with metadata.

Processed records are stored in PostgreSQL:

- `electricity_prices`
- `electricity_generation`

The database schema is defined in:

`sql/migrations/001_create_core_tables.sql`

## Reliability

The pipeline includes:

- HTTP timeouts and bounded retries
- Raw data caching
- Metadata and daily coverage validation
- Timezone-aware timestamp processing
- Database primary keys and constraints
- Idempotent PostgreSQL upserts
- Per-day database transactions
- Logging and non-zero exit codes on failures
- Unit and PostgreSQL integration tests

## Important Design Decisions

### UTC Timestamps

Timestamps are stored as UTC instants.

Market-day analytics convert timestamps to
`Europe/Berlin` before grouping.

This avoids incorrect daily grouping and supports
daylight saving time changes.

### Idempotent Loading

Existing records are updated using PostgreSQL
`ON CONFLICT DO UPDATE`.

Repeated executions do not create duplicate
primary keys.

### Transaction Boundaries

Prices and generation are loaded within the same
database transaction for each day.

A loading failure rolls back that day's database changes.

### Raw Data Immutability

Cached snapshots are reused without silently overwriting
existing raw files.

A partially published snapshot is treated as invalid.

### Geographic Coverage

Electricity prices describe the DE-LU bidding zone,
while generation data describes Germany.

Analyses combining these datasets are descriptive
and should not be interpreted as causal estimates.

## V1 Limitations

- Data collection currently targets fixed geographic areas.
- New dates are selected manually through CLI arguments.
- Cached snapshots are not automatically refreshed.
- Raw JSON and metadata are separate files and do not
  form a fully atomic multi-file transaction.
- The pipeline runs locally without a scheduler.
- SQL analytics are provided without a dashboard.

Future versions will introduce additional data sources,
data modeling tools, orchestration and cloud deployment.
