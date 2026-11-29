
# European Energy Data Platform

An end-to-end Data Engineering project that extracts real electricity market data from the Fraunhofer ISE Energy-Charts API, validates and transforms the data, and loads it into PostgreSQL for SQL analytics.

**V1 scope:** German public net electricity generation and DE-LU day-ahead electricity prices.

## Tech Stack

- Python 3.13
- PostgreSQL 18
- Requests
- Psycopg 3
- python-dotenv
- Pytest
- uv
- Git & GitHub

## Features

- API ingestion with timeouts and bounded retries
- Raw JSON storage with metadata and local caching
- Data quality and daily coverage validation
- Timezone-aware timestamp conversion to UTC
- Wide-to-long transformation of generation data
- Idempotent PostgreSQL upserts
- Per-day database transactions
- Historical backfills through a command-line interface
- Logging and configurable error handling
- Unit and PostgreSQL integration tests
- Six SQL analytics scripts

## Architecture

The pipeline follows an Extract, Transform, Load (ETL) architecture:

```mermaid
flowchart TD
    A["Energy-Charts API"] --> B["Raw JSON Storage"]
    B --> C["Data Quality Validation"]
    C --> D["Python Transformation"]
    D --> E["PostgreSQL"]
    E --> F["SQL Analytics"]
```

The main entry point is `scripts/run_pipeline.py`.

Each day is processed independently. Existing raw snapshots are reused, while missing snapshots are downloaded from the API.

Prices and generation are loaded within the same PostgreSQL transaction for each day.

For the detailed system design and architecture diagram, see [Architecture Documentation](docs/architecture.md).

## Data Sources

Data is provided by the [Fraunhofer ISE Energy-Charts API](https://api.energy-charts.info/).

### Electricity Prices

- Endpoint: `/v2/price`
- Bidding zone: `DE-LU`
- Series: `day_ahead_price`
- Unit: EUR/MWh

### Electricity Generation

- Endpoint: `/v2/public_power`
- Country: `de`
- Selected technologies: 15
- Unit: MW

Both datasets use 15-minute intervals and the Europe/Berlin market timezone.

## Project Structure

```text
european-energy-data-platform/
├── docs/
│   ├── architecture.md
│   └── data_model.md
├── scripts/
│   ├── download_raw.py
│   ├── explore_api.py
│   ├── preview_transform.py
│   └── run_pipeline.py
├── sql/
│   ├── migrations/
│   │   └── 001_create_core_tables.sql
│   └── analytics/
│       ├── 01_daily_prices.sql
│       ├── 02_hourly_price_patterns.sql
│       ├── 03_generation_mix.sql
│       ├── 04_renewable_share.sql
│       ├── 05_prices_vs_generation.sql
│       └── 06_price_extremes.sql
├── src/
│   └── energy_platform/
│       ├── api.py
│       ├── raw_storage.py
│       ├── data_quality.py
│       ├── transform.py
│       ├── db.py
│       ├── loader.py
│       └── pipeline.py
├── tests/
├── .env.example
├── .gitignore
├── pyproject.toml
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.13 or newer
- uv (Python package manager)
- PostgreSQL (developed and tested with version 18)
- Git
- A local environment with access to the PostgreSQL server

Development was performed using Ubuntu 24.04 under WSL2.

### 1. Clone the Repository

```bash
git clone https://github.com/antonisv115/european-energy-data-platform.git
cd european-energy-data-platform
```

### 2. Create the Python Environment

This project uses uv for Python environment and package management.

Install uv by following the official instructions:

https://docs.astral.sh/uv/getting-started/installation/

Create and activate the virtual environment:

```bash
uv venv --python 3.13
source .venv/bin/activate
```

Install the project and development dependencies:

```bash
uv pip install -e ".[dev]"
```

This installs the application and development dependencies declared in `pyproject.toml`.

### 3. Configure PostgreSQL

Create an empty PostgreSQL database using a role with the required permissions.

For example:

```text
energy_platform_dev
```

Copy the environment template:

```bash
cp .env.example .env
```

Edit `.env` with the appropriate connection settings:

```dotenv
DB_HOST=127.0.0.1
DB_PORT=5432
DB_NAME=energy_platform_dev
DB_USER=your_database_user
DB_PASSWORD=your_database_password
```

The `.env` file is excluded from Git.

### 4. Create the Database Tables

Run the initial SQL migration:

```bash
psql -X -h 127.0.0.1 \
  -U your_database_user \
  -d energy_platform_dev \
  -v ON_ERROR_STOP=1 \
  --single-transaction \
  -f sql/migrations/001_create_core_tables.sql
```

Replace the username and database name with your own settings.

The migration creates the `electricity_prices` and `electricity_generation` tables.

This migration is intended for an empty database and should not be repeated against an already initialized schema.

### 5. Run the ETL Pipeline

Process a single day:

```bash
python scripts/run_pipeline.py \
  --start 2026-09-01 \
  --end 2026-09-01
```

Process a date range:

```bash
python scripts/run_pipeline.py \
  --start 2026-09-01 \
  --end 2026-09-30
```

Both `--start` and `--end` are inclusive.

To continue processing other days when one day fails:

```bash
python scripts/run_pipeline.py \
  --start 2026-09-01 \
  --end 2026-09-30 \
  --continue-on-error
```

A run returns a non-zero exit status if any day fails.

Execution logs are stored locally in `logs/pipeline.log`.

Raw snapshots are stored locally in `data/raw/`.

Neither directory is committed to the repository.

## Data Model

### electricity_prices

| Column | Type |
|---|---|
| bidding_zone | TEXT |
| timestamp_utc | TIMESTAMPTZ |
| price_eur_mwh | NUMERIC(12,3) |
| interval_minutes | SMALLINT |

Primary key: `(bidding_zone, timestamp_utc)`

### electricity_generation

| Column | Type |
|---|---|
| country | TEXT |
| timestamp_utc | TIMESTAMPTZ |
| technology | TEXT |
| power_mw | NUMERIC(14,3) |
| interval_minutes | SMALLINT |

Primary key: `(country, timestamp_utc, technology)`

The tables store timestamps as UTC instants.

SQL analytics convert them back to Europe/Berlin local time when calculating market-day or hourly statistics.

See [Data Model Documentation](docs/data_model.md) for details.

## SQL Analytics

Six SQL scripts are available in `sql/analytics/`.

| Script | Analysis |
|---|---|
| `01_daily_prices.sql` | Daily price statistics |
| `02_hourly_price_patterns.sql` | Average prices by local hour |
| `03_generation_mix.sql` | Monthly generation by technology |
| `04_renewable_share.sql` | Daily renewable generation share |
| `05_prices_vs_generation.sql` | Price and renewable generation relationship |
| `06_price_extremes.sql` | Daily price ranking and changes |

The analytics examples focus on September 2026.

Generation power measurements are converted from MW to MWh using the duration of each interval, assuming the power values represent average power over those intervals.

The SQL scripts can be executed through DBeaver, psql, or another PostgreSQL-compatible SQL editor.

## Selected Analytics Findings

**Period:** September 1–30, 2026

The completed backfill contains:

- 2,880 price records
- 43,200 generation records
- 30 days of 15-minute measurements
- 15 selected generation technologies

Selected findings:

| Metric | Result |
|---|---|
| Highest daily average price | 256.55 EUR/MWh (September 14) |
| Lowest daily average price | 21.75 EUR/MWh (September 20) |
| Highest average hourly price | 19:00–19:59 (259.47 EUR/MWh) |
| Lowest average hourly price | 13:00–13:59 (41.79 EUR/MWh) |
| Largest generation technology share | Onshore wind (24.84%) |
| Price–renewable share correlation | -0.828 |

The Pearson correlation of -0.828 indicates a strong negative linear association within the analyzed period.

Intervals with higher renewable generation shares generally corresponded to lower electricity prices.

**Interpretation:** These results are descriptive, not causal.

Prices cover the DE-LU bidding zone, while generation covers Germany. Electricity demand, market conditions, cross-border trading, and other factors also affect prices.

Renewable generation shares are calculated relative to the 15 selected generation technologies, not total electricity consumption.

## Testing

Run the unit tests:

```bash
python -m pytest -v
```

Enable the PostgreSQL integration tests:

```bash
RUN_DB_TESTS=1 python -m pytest -v
```

Integration tests require an accessible PostgreSQL database with the project schema installed.

The test suite covers:

- Raw storage and data transformation
- Metadata and daily coverage validation
- Timezone handling and DST transitions
- SQL loader behavior
- ETL orchestration
- Transaction rollback and idempotency
- HTTP retry configuration
- CLI error handling

## Reliability and Limitations

The V1 pipeline includes retries, logging, validation, raw data caching, database constraints, and transactional loading.

Current limitations include:

- Fixed source areas: Germany and DE-LU
- Manual selection of processing dates
- No automatic refresh of existing raw snapshots
- Raw JSON and metadata do not form a fully atomic multi-file transaction
- No workflow scheduler
- No cloud deployment
- No interactive analytics dashboard

The pipeline is designed for local, reproducible development.

## Roadmap

### V1 — Python ETL and PostgreSQL

API ingestion, raw storage, validation, transformations, PostgreSQL loading, testing, and SQL analytics.

### V2 — Data Modeling and Additional Sources

dbt, Docker, incremental data models, and weather data integration using Open-Meteo.

### V3 — Orchestration and Analytics

Apache Airflow, CI workflows, and an analytics dashboard.

### V4 — Optional Cloud Deployment

Azure-based data engineering infrastructure.

## Project Purpose

This project was developed as a hands-on Data Engineering portfolio project, focusing on modular Python design, SQL, data quality, reproducibility, and reliable ETL workflows.
