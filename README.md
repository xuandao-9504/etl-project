# Crypto ETL Pipeline

[日本語のREADMEはこちら](./README.jp.md)

Production-style ETL pipeline focused on reliability, modularity, and idempotent ingestion of cryptocurrency market data into PostgreSQL.

---

## Key Features

* Fault-tolerant API ingestion
* Retry & timeout protection
* Data validation and normalization
* Idempotent PostgreSQL UPSERT logic
* Modular ETL architecture
* CLI-based analytical queries
* Structured logging
* Environment-based configuration

---

## Overview

This project demonstrates how to build a production-style ETL pipeline for cryptocurrency market data using Python and PostgreSQL.

The pipeline extracts market data from the CoinGecko API, transforms and validates the dataset using pandas, and performs idempotent UPSERT operations into PostgreSQL.

The project is intentionally designed to reflect real-world Data Engineering practices such as:

* Separation of concerns
* Resilient ingestion
* Data quality enforcement
* Transaction-safe loading
* Query-ready storage design

---

## Architecture

```text
          ┌────────────────────┐
          │   CoinGecko API    │
          └─────────┬──────────┘
                    ↓
          ┌────────────────────┐
          │      Extract       │
          │ - API calls        │
          │ - Retry logic      │
          │ - Timeout handling │
          │ - Validation       │
          └─────────┬──────────┘
                    ↓
          ┌────────────────────┐
          │     Transform      │
          │ - Schema mapping   │
          │ - Type casting     │
          │ - Data cleaning    │
          │ - NULL handling    │
          └─────────┬──────────┘
                    ↓
          ┌────────────────────┐
          │        Load        │
          │ - PostgreSQL       │
          │ - UPSERT           │
          │ - Deduplication    │
          │ - Transaction-safe │
          └─────────┬──────────┘
                    ↓
          ┌────────────────────┐
          │     PostgreSQL     │
          └─────────┬──────────┘
                    ↓
          ┌────────────────────┐
          │      CLI Tool      │
          │   Analytics Layer  │
          └────────────────────┘
```

---

## Project Structure

```text
etl_project/
│
├── cli/
│   ├── __init__.py
│   └── search.py
│
├── config/
│   ├── __init__.py
│   └── settings.py
│
├── etl/
│   ├── __init__.py
│   ├── extract.py
│   ├── transform.py
│   ├── load.py
│   └── main.py
│
├── sql/
│   └── queries.sql
│
├── logs/
│
├── .env
├── .env.example
├── .gitignore
├── requirements.txt
├── setup.py
├── README.jp.md
└── README.md
```

---

## Data Pipeline

### 1. Extract Layer

Source: CoinGecko API

Responsibilities:

* API communication
* Retry handling
* Timeout protection
* Empty response validation
* Failure logging

### 2. Transform Layer

Responsibilities:

* Schema normalization
* Type enforcement
* NULL handling
* Invalid value filtering
* Feature engineering

Transformations include:

* Uppercase normalization for symbols
* Numeric casting for price and volume columns
* Datetime parsing
* Derived `date` column generation

### 3. Load Layer

Responsibilities:

* PostgreSQL insertion
* Idempotent UPSERT handling
* Deduplication
* Transaction-safe writes

Composite key:

```sql
(coin_id, last_updated)
```

UPSERT strategy:

```sql
ON CONFLICT DO UPDATE
```

This guarantees:

* Safe reprocessing
* No duplicate records
* Incremental ingestion support

---

## Data Model

Table: `crypto_etl_pipeline`

| Column       | Description            |
| ------------ | ---------------------- |
| coin_id      | Unique coin identifier |
| symbol       | Ticker symbol          |
| price_usd    | Current market price   |
| market_cap   | Market capitalization  |
| volume       | Trading volume         |
| last_updated | API update timestamp   |
| date         | Derived partition date |

---

## Tech Stack

| Layer     | Tools                  |
| --------- | ---------------------- |
| Extract   | requests               |
| Transform | pandas                 |
| Load      | SQLAlchemy, PostgreSQL |
| Config    | python-dotenv          |
| CLI       | argparse               |
| Packaging | setuptools             |

---

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Create Environment File

```env
DB_HOST=your_host
DB_PORT=5432
DB_NAME=your_database
DB_USER=your_user
DB_PASSWORD=your_password
```

---

## Usage

### Run ETL Pipeline

```bash
run-etl
```

### Run ETL for Specific Date

```bash
run-etl --date 2026-05-09
```

### Query Analytical Statistics

```bash
search-data
```

---

## Sample CLI Output

```bash
$ search-data

========== Available Coins ==========
bitcoin, ethereum, solana

Enter coin name ('all' for all data): bitcoin

========== Statistics ==========

coin_id   avg_price   max_price   min_price   total_scans
bitcoin   103421.52   105210.31   101552.90   288

====================================
```

---

## Engineering Highlights

### Fault Tolerance

* Retry mechanism for API failures
* Timeout handling
* Graceful failure logging

### Data Quality Enforcement

* NULL filtering
* Invalid numeric value filtering
* Schema normalization
* Datetime validation

### Idempotency

* PostgreSQL UPSERT strategy
* Conflict-safe reprocessing
* Incremental ingestion support

### Separation of Concerns

* Extract / Transform / Load isolated into modules
* Configuration separated via `.env`
* CLI separated from ETL workflow

### Observability

* Structured logging
* Stage-level execution tracing
* Error visibility across pipeline phases

---

## Design Decisions

### Why pandas Instead of Spark?

* Dataset size is relatively small
* Lower infrastructure overhead
* Faster local development
* Simpler deployment

### Why UPSERT Instead of INSERT?

* Prevent duplicate records
* Support safe reruns
* Enable idempotent pipelines

### Why Batch Processing?

* API-based periodic ingestion fits batch workflows
* No real-time streaming requirement
* Simpler operational complexity

### Why CLI Instead of Dashboard?

* Lightweight interface
* Easier automation and scripting
* Focus on backend engineering fundamentals

---

## Limitations

* No orchestration layer yet
* No automated testing
* API rate limits depend on CoinGecko free tier
* Designed for small-to-medium datasets
* No monitoring or alerting system yet
* No Docker or CI/CD integration yet

---

## Future Improvements

* Add Apache Airflow orchestration
* Dockerize the pipeline
* Add automated unit testing
* Implement Great Expectations validation
* Add monitoring with Prometheus & Grafana
* Add PostgreSQL partitioning strategy
* Build Streamlit analytics dashboard
* Add CI/CD pipeline

---

## Recommended Refactoring Improvements

### 1. Add Type Hints

Example:

```python
from typing import Optional
import pandas as pd


def transform_crypto_data(
    raw_data: list[dict]
) -> Optional[pd.DataFrame]:
```

### 2. Centralize Logging Configuration

Recommended structure:

```text
utils/
└── logger.py
```

### 3. Centralize Database Engine

Instead of creating a new engine in multiple files:

```python
engine = create_engine(connection_uri)
```

Create reusable DB utility:

```python
# db.py
from sqlalchemy import create_engine
from config.settings import connection_uri

engine = create_engine(connection_uri)
```

### 4. Improve Exception Handling

Instead of:

```python
except Exception as e:
```

Prefer specific exceptions:

```python
except requests.Timeout:
except requests.HTTPError:
except SQLAlchemyError:
```

### 5. Add Unit Tests

Recommended structure:

```text
tests/
├── test_extract.py
├── test_transform.py
└── test_load.py
```

---

## What This Project Demonstrates

* Understanding of ETL fundamentals
* Production-style pipeline design
* Data validation and normalization
* PostgreSQL conflict resolution
* Modular Python architecture
* Idempotent ingestion strategy
* Practical Data Engineering mindset

---

## Author

DAO VAN XUAN


