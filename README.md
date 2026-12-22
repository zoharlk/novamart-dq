# NovaMart Data Quality Platform

A data quality and testing platform for NovaMart, a fictional e-commerce company.

## The problem

NovaMart's reports disagree with each other:

- Revenue in the finance report (1.2M ILS) does not match the payments actually received (1.15M ILS).
- Some customers are counted twice.
- The sales dashboard is slow.

No single source is "correct" by definition, but when sources disagree, something is wrong.
This project builds an automated QA layer for data that finds these problems and explains them.

## What the platform does

At each stage of the pipeline it:

1. **Validates** data against business rules, schemas and statistical checks.
2. **Reconciles** sources against each other, such as orders against payments.
3. **Measures performance** and improves it.
4. **Reports and monitors**: quarantines bad records, reports them and keeps a history of quality metrics.

A seeded data generator plants known defects (duplicates, missing values, orphan records,
invalid values). Their list serves as ground truth, so the checks themselves can be tested:
for each check we measure how many planted defects it finds and how many false alarms it raises.

## Architecture (planned)

```
 data generator + defect injector (seeded)
        |
        +--> PostgreSQL ... customers, orders, order_items   (transactional source)
        +--> MongoDB ...... product catalog and reviews      (nested documents)
        +--> NDJSON ....... clickstream events                (schema drift)
        +--> Avro ......... payment events                    (schema evolution)
                          |
                   PySpark (local mode)
                          v
   BRONZE (raw Parquet) -> SILVER (clean) -> GOLD (star schema)
        each stage passes a data quality gate; results go to a metrics store
```

## Status

| Component | Status |
|---|---|
| Project skeleton, dependency management (uv), linting (ruff), tests (pytest) | Done |
| PostgreSQL 16 and MongoDB 7 in Docker Compose, with health checks | Done |
| Data generator and defect injector | Planned |
| SQL validation queries (completeness, uniqueness, validity) | Planned |
| Referential integrity and reconciliation queries | Planned |
| Automated test suite and CI | Planned |
| JSON, Parquet and Avro sources | Planned |
| PySpark pipeline (Bronze, Silver, Gold) | Planned |
| Validation frameworks (Pandera, Great Expectations) | Planned |
| Performance analysis (query plans, indexes, Spark) | Planned |

## Tech stack

| Tool | Role |
|---|---|
| Python 3.12, uv | Language; dependency management with a lockfile |
| Docker Compose | Runs the databases locally, the same way on every machine |
| PostgreSQL 16 | Transactional source data and the data quality metrics store |
| MongoDB 7 | Product catalog as nested documents |
| pytest, ruff | Tests; linting and formatting |

## Setup

Requires Docker with Compose, and [uv](https://docs.astral.sh/uv/).

```bash
cp .env.example .env          # then set your own passwords
uv sync                       # create .venv and install dependencies
docker compose up -d --wait   # start PostgreSQL
uv run pytest                 # run the tests
```

MongoDB is optional and starts only on request, to save memory:

```bash
docker compose --profile mongo up -d --wait
```

Stop everything (data is kept in Docker volumes): `docker compose --profile mongo down`

## Design decisions

- **Databases listen on 127.0.0.1 only**, so they are not reachable from other machines.
- **Passwords live in `.env`**, which Git ignores. `.env.example` documents the variables without real values.
- **Health checks use the container's network address.** On first start, each database runs a
  temporary server for setup. A check against localhost can reach that temporary server and
  report "healthy" too early; the network address is reachable only by the real server.
- **Memory limits** (1 GB per database, a small MongoDB cache) keep the stack within an 8 GB laptop.

## Layout

| Path | Contents |
|---|---|
| `src/novamart_dq/` | Python package |
| `tests/unit/`, `tests/integration/` | Tests without and with a database |
| `sql/validation/` | SQL validation queries |
| `docs/decisions/` | Architecture decision records |
