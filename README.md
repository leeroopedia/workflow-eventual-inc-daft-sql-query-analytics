# Daft SQL Query Analytics

> Run SQL-based analytical queries across multiple data sources using Daft's built-in SQL engine with session and catalog management.

## Overview

### What is this?

A workflow for running SQL analytics on structured data using [Daft](https://github.com/Eventual-Inc/Daft), a distributed DataFrame engine with a built-in Rust-based SQL parser and query optimizer. Instead of writing DataFrame API code, you write familiar SQL queries (SELECT, JOIN, GROUP BY, window functions) and Daft translates them into optimized execution plans.

### Why use this?

If you already know SQL, you can analyze data immediately without learning a new DataFrame API. Daft's SQL engine supports querying across multiple catalog sources (Iceberg, Glue, Unity, PostgreSQL, in-memory) in a single session, making it straightforward to join data that lives in different systems. The query optimizer handles performance automatically.

### When to use this?

Use this workflow when you:

- Prefer SQL syntax for data exploration and analysis
- Need to query across multiple catalog sources in a single session
- Want to combine SQL queries with DataFrame API operations in a hybrid pipeline
- Are migrating existing SQL-based pipelines to Daft's execution engine
- Need to build analytical reports or dashboards from lakehouse tables

**Example use cases:**

- Revenue reporting by joining sales transactions with product catalogs
- Customer segmentation using GROUP BY and window functions
- Ad-hoc data exploration with interactive SQL queries
- Exporting analytical query results to Parquet for downstream consumption

---

## Quick Start

### Prerequisites

- Python 3.10+
- pip

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-eventual-inc-daft-sql-query-analytics.git
cd workflow-eventual-inc-daft-sql-query-analytics
pip install -r requirements.txt
```

### Basic Usage

Run the quickstart example with in-memory data:

```bash
python examples/quickstart.py
```

Run the full pipeline with CSV data and config-driven queries:

```bash
python scripts/run_pipeline.py --config config/pipeline_config.yaml
```

---

## Project Structure

```
workflow-eventual-inc-daft-sql-query-analytics/
├── README.md
├── requirements.txt
├── .gitignore
├── config/
│   └── pipeline_config.yaml      # Pipeline configuration (tables, queries, export)
├── src/
│   ├── __init__.py
│   ├── session/
│   │   ├── __init__.py
│   │   └── manager.py            # Session creation and catalog attachment
│   ├── tables/
│   │   ├── __init__.py
│   │   └── registry.py           # Table registration from files and DataFrames
│   ├── queries/
│   │   ├── __init__.py
│   │   └── executor.py           # SQL query execution and result management
│   └── export/
│       ├── __init__.py
│       └── exporter.py           # Result export (Parquet, CSV, Pandas, Arrow)
├── scripts/
│   ├── run_pipeline.py           # Config-driven pipeline entry point
│   ├── interactive_query.py      # Interactive SQL query REPL
│   └── export_results.py         # Single-query export tool
├── examples/
│   ├── quickstart.py             # Minimal in-memory example
│   ├── multi_source_analytics.py # Multi-table JOIN analytics
│   ├── sql_expressions.py        # Hybrid SQL + DataFrame API
│   └── data/
│       ├── sales.csv             # Sample sales transactions
│       └── products.csv          # Sample product catalog
└── tests/
    ├── __init__.py
    └── test_pipeline.py          # Unit tests for pipeline components
```

**Why this structure?** The workflow follows a data analytics pipeline pattern, with each pipeline stage (session setup, table registration, query execution, result export) separated into its own module under `src/`. This maps directly to Daft's SQL workflow steps and makes it easy to use individual components independently or compose them into custom pipelines.

---

## Configuration

The pipeline is driven by `config/pipeline_config.yaml`. This file defines which data sources to load, which SQL queries to run, and how to export results.

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `session.catalog_type` | Catalog backend: `memory`, `iceberg`, `glue`, `unity`, `postgres` | `memory` |
| `session.catalog_alias` | Name alias for the catalog | `analytics` |
| `tables[].name` | Table name for SQL queries | (required) |
| `tables[].format` | File format: `csv`, `parquet`, `json` | (required) |
| `tables[].path` | Path to the data file | (required) |
| `queries[].name` | Result name for the query | (required) |
| `queries[].sql` | SQL query string | (required) |
| `export.format` | Output format: `parquet`, `csv`, `pandas`, `arrow`, `show` | `show` |
| `export.output_dir` | Directory for file-based exports | `output` |
| `export.preview_rows` | Rows to display for `show` format | `20` |

---

## Detailed Usage

### Step-by-Step Guide

The workflow follows 5 steps:

**1. Session and Catalog Setup** — Create a Daft `Session` and optionally attach external catalogs (Iceberg, Glue, Unity, etc.) for table discovery.

**2. Table Registration** — Make data sources available to the SQL engine by registering them as named tables. Tables can come from CSV/Parquet/JSON files, Python dictionaries, or external catalogs.

**3. SQL Query Composition** — Write SQL queries using standard syntax: SELECT, JOIN, GROUP BY, HAVING, ORDER BY, window functions (ROW_NUMBER, RANK, LAG, LEAD), subqueries, and set operations (UNION, INTERSECT, EXCEPT).

**4. Query Execution and Inspection** — Execute queries (lazily) and inspect results with `show()`, or review the optimized plan with `explain()`.

**5. Result Export** — Write results to Parquet, CSV, or convert to Pandas/Arrow for downstream use.

### Running the Pipeline

```bash
# Use default config
python scripts/run_pipeline.py

# Override export format
python scripts/run_pipeline.py --export-format parquet --output-dir ./results

# Custom config
python scripts/run_pipeline.py --config my_config.yaml
```

### Interactive Queries

```bash
# Start with data files pre-loaded
python scripts/interactive_query.py \
    --data sales=examples/data/sales.csv products=examples/data/products.csv

# Then type SQL at the prompt:
# sql> SELECT * FROM sales LIMIT 5
# sql> .tables
# sql> .explain SELECT * FROM sales JOIN products ON sales.product_id = products.product_id
# sql> .quit
```

### Single Query Export

```bash
python scripts/export_results.py \
    --sql "SELECT product_id, SUM(quantity) AS total FROM sales GROUP BY product_id" \
    --data sales=examples/data/sales.csv \
    --format parquet \
    --output ./output
```

### Hybrid SQL + DataFrame API

Daft supports mixing SQL expressions with the DataFrame API using `sql_expr()`:

```python
import daft

df = daft.from_pydict({"a": [1, 2, 3], "b": [4, 5, 6]})
result = df.with_column("c", daft.sql_expr("a + b"))
result = result.where("c > 5")
result.show()
```

### Using daft.sql() with Python Variables

Python DataFrame variables are automatically detected and available in SQL queries:

```python
import daft

orders = daft.from_pydict({"id": [1, 2], "amount": [100, 200]})
result = daft.sql("SELECT * FROM orders WHERE amount > 150")
result.show()
```

---

## Development

### Running Tests

```bash
pip install pytest
pytest tests/ -v
```

### Code Style

The project uses standard Python conventions with type hints on all function signatures. Modules are organized by pipeline stage, with each stage exposing a clean public API through `__init__.py`.

---

## References

- [Daft GitHub Repository](https://github.com/Eventual-Inc/Daft)
- [Daft Documentation](https://docs.daft.ai)
- [Daft SQL Reference](https://docs.daft.ai/en/stable/sql/index/)
- [Sessions and Catalogs Guide](https://docs.daft.ai/en/stable/configuration/sessions-usage/)

---

## License

This project is provided under the [Apache 2.0 License](https://www.apache.org/licenses/LICENSE-2.0), consistent with the Daft project.
