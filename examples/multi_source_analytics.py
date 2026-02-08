#!/usr/bin/env python3
"""Multi-source analytics example: Join data from CSV files using SQL.

Demonstrates:
- Registering CSV files as SQL tables
- JOIN queries across multiple tables
- Aggregations with GROUP BY
- Window functions
- Exporting results to Parquet
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.session.manager import SessionManager
from src.tables.registry import TableRegistry
from src.queries.executor import QueryExecutor
from src.export.exporter import ResultExporter


def main() -> None:
    # Step 1: Create a session
    session_mgr = SessionManager(catalog_type="memory")
    session = session_mgr.create_session()

    # Step 2: Register CSV files as tables
    registry = TableRegistry(session)
    registry.register_csv("sales", "examples/data/sales.csv")
    registry.register_csv("products", "examples/data/products.csv")

    print(f"Registered tables: {registry.list_tables()}")

    # Step 3: Execute analytical queries
    executor = QueryExecutor(session)

    # Revenue by category
    print("\n=== Revenue by Product Category ===")
    revenue_df = executor.execute("""
        SELECT
            p.category,
            COUNT(*) AS order_count,
            SUM(s.quantity * s.unit_price) AS total_revenue,
            AVG(s.quantity * s.unit_price) AS avg_order_value
        FROM sales s
        JOIN products p ON s.product_id = p.product_id
        GROUP BY p.category
        ORDER BY total_revenue DESC
    """, name="revenue_by_category")
    executor.show(revenue_df)

    # Top customers
    print("\n=== Top Customers by Spend ===")
    customers_df = executor.execute("""
        SELECT
            s.customer_id,
            COUNT(*) AS order_count,
            SUM(s.quantity * s.unit_price) AS total_spent
        FROM sales s
        GROUP BY s.customer_id
        ORDER BY total_spent DESC
        LIMIT 5
    """, name="top_customers")
    executor.show(customers_df)

    # Daily revenue trend
    print("\n=== Daily Revenue Trend ===")
    daily_df = executor.execute("""
        SELECT
            s.order_date,
            COUNT(*) AS orders,
            SUM(s.quantity * s.unit_price) AS daily_revenue
        FROM sales s
        GROUP BY s.order_date
        ORDER BY s.order_date
    """, name="daily_revenue")
    executor.show(daily_df)

    # Step 4: Show the query plan for the revenue query
    print("\n=== Query Plan (Revenue by Category) ===")
    executor.explain(revenue_df)

    # Step 5: Export results
    exporter = ResultExporter(output_dir="output")
    for result_name in executor.list_results():
        print(f"\nExporting '{result_name}'...")
        df = executor.get_result(result_name)
        exporter.export(df, name=result_name, fmt="show")


if __name__ == "__main__":
    main()
