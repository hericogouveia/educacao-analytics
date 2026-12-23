# Educação Analytics

End-to-end Analytics Engineering project for monitoring
educational customer satisfaction (CSAT).

## Overview

This project demonstrates a reproducible analytics
pipeline, from synthetic data ingestion to a web-based
analytical dashboard.

It applies dimensional modeling, incremental processing,
data quality testing, historical tracking, performance
optimization and continuous integration.

All educational data is synthetic.

## Technology Stack

- Python 3.12
- dbt Core
- DuckDB
- SQL and Jinja
- FastAPI
- HTML, CSS and JavaScript
- Docker
- Git and GitHub Actions

## Architecture

```mermaid
flowchart TD
    A[Python Data Ingestion] --> B[Raw Data]
    B --> C[dbt Staging - Silver]
    C --> D[Intermediate Models]
    D --> E[Gold Fact and Dimension Tables]
    C --> F[SCD Type 2 Snapshot]
    E --> G[Aggregated Tables]
    E --> H[FastAPI]
    G --> H
    H --> I[HTML Dashboard]
```

## Data Modeling

The transformation layer contains nine dbt models:

- Four staging views
- One intermediate view
- Two dimension tables
- One incremental fact model
- One aggregated table

A dbt snapshot implements historical tracking of
teacher attributes using SCD Type 2.

## Business Metrics

CSAT is calculated as the percentage of valid responses
with a score of 4 or 5.

The demonstration dataset contains:

| Metric | Value |
|---|---:|
| Teachers | 6 |
| Classes | 4 |
| Lessons | 60 |
| Evaluations | 600 |
| Valid responses | 545 |
| Positive responses | 448 |
| CSAT | 82.20% |

## Data Quality and Observability

- 22 dbt data tests
- 7 automated API and frontend availability tests
- Source freshness validation
- Referential integrity checks
- Business rule consistency checks
- Execution metadata and artifact archival
- dbt documentation and data lineage

## Performance Optimization

The project includes pre-aggregated analytical tables
to reduce the cost of recurring analytical queries.

### Original local benchmark (2026-12-23)

The original experiment expanded the demonstration fact table using
`CROSS JOIN range(2000)` in a separate DuckDB database.
The recorded result was:

| Metric | Observed value |
|---|---:|
| Fact rows | 1,206,000 |
| Valid evaluations | 1,096,000 |
| Positive evaluations | 900,000 |
| Aggregated rows | 37 |
| Detailed query median | 3.7156 ms |
| Aggregated query median | 1.4146 ms |
| Speedup | 2.63× |
| Query results equivalent | Yes |

The original measurements used 10 repetitions. The original
full timing script was not recovered verbatim; the reproducible
script below is an independent implementation of the same comparison.

### Reproducible benchmark

Results depend on hardware, data distribution,
caching and query characteristics.

To reproduce the comparison with an isolated synthetic dataset,
run the benchmark script (it does not modify the project's database):

```bash
docker run --rm educacao-analytics:1.1 python scripts/benchmark_csat.py --valid-rows 1100000 --repetitions 9 --threads 1
```

The script builds 1,100,000 valid evaluations plus 110,000 invalid
evaluations in memory, verifies that both queries return identical
CSAT numerators and denominators for each teacher, warms up both
queries and alternates their execution order. It reports median
query times, individual samples, aggregation build time and the
ratio of detailed to aggregated query time as JSON.

In a separate validation run (DuckDB 2.0.1, Python 3.12.16,
Linux x86-64, one thread, nine repetitions), the medians were
5.485 ms and 0.971 ms respectively (5.65× speedup).
This is not a reproduction of the exact original 2.63× measurement:
the synthetic distribution and execution environment differ.
The comparison excludes the one-time aggregation build cost,
reported separately by the script.

## Quick Start

Requirements: Git and Docker.

Clone the repository if you have access:

```bash
git clone https://github.com/hericogouveia/educacao-analytics.git
cd educacao-analytics
```

Build the Docker image:

```bash
docker build -t educacao-analytics:1.1 .
```

Run the automated validation pipeline:

```bash
docker run --rm educacao-analytics:1.1
```

Start the interactive demonstration:

```bash
docker run --rm -p 127.0.0.1:8001:8000 educacao-analytics:1.1 python scripts/iniciar_demo.py --host 0.0.0.0
```

Open the dashboard:

http://localhost:8001/dashboard/

Access the interactive API documentation:

http://localhost:8001/docs

The demonstration creates an isolated temporary
database and does not modify the development database.

## Project Structure

```text
educacao-analytics/
├── api/
├── config/
├── docs/
├── frontend/
├── ingestion/
├── scripts/
├── tests/
├── transformation/
│   ├── macros/
│   ├── models/
│   ├── snapshots/
│   ├── tests/
│   └── dbt_project.yml
├── .github/workflows/
├── Dockerfile
├── requirements.txt
└── README.md
```

## Continuous Integration

GitHub Actions builds the Docker image and executes
the automated validation pipeline.

Execution artifacts are retained for inspection
and troubleshooting.

## Current Limitations

- The dataset is synthetic.
- The application is intended for local demonstration.
- Authentication and authorization are not implemented.
- Incremental processing relies on source loading
  timestamps and does not cover all late-arriving
  data or deletion scenarios.
- Automated frontend tests verify file availability,
  not JavaScript execution in a browser.
- Continuous integration is implemented, but
  automated production deployment is not.

## Author

Hérico Gouveia

Statistics and Systems Analysis graduate.
Data Engineering and Analytics Engineering professional.