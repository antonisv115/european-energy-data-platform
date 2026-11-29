
# European Energy Data Platform v1.0.0

The first stable release of the European Energy Data Platform.

A Python-based ETL pipeline for collecting, validating, transforming, and storing electricity market data in PostgreSQL.

## Features

- Electricity price ingestion for the DE-LU bidding zone
- German public net electricity generation ingestion
- Raw JSON storage with metadata and caching
- Data quality and daily completeness checks
- UTC timestamp normalization
- Idempotent PostgreSQL upserts
- Transactional loading
- Date-range backfills through a CLI
- HTTP retries, logging, and error handling
- Unit and PostgreSQL integration tests
- Six SQL analytics scripts

## Sample Dataset

September 2026:

- 30 days
- 2,880 electricity price records
- 43,200 electricity generation records
- 15 generation technologies

## Selected Findings

- Highest daily average price: 256.55 EUR/MWh
- Lowest daily average price: 21.75 EUR/MWh
- Largest generation technology share: onshore wind, 24.84%
- Price–renewable share Pearson correlation: -0.828

The analytics are descriptive and do not establish causality.

## Documentation

See README.md for installation, configuration, execution, and testing instructions.

See docs/architecture.md and docs/data_model.md for technical design details.

## Future Development

V2 will introduce dbt, Docker, additional data modeling, and Open-Meteo weather data integration.
