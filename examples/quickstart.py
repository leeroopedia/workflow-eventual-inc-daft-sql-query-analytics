#!/usr/bin/env python3
"""Quick start example: SQL analytics on in-memory data using Daft.

Demonstrates the core workflow:
1. Create a session
2. Register tables from Python data
3. Run SQL queries
4. Display results
"""

import daft
from daft.session import Session


def main() -> None:
    # Step 1: Create a session
    session = Session()

    # Step 2: Register tables from Python dictionaries
    orders = daft.from_pydict({
        "order_id": [1, 2, 3, 4, 5],
        "product": ["Widget", "Gadget", "Widget", "Bolt", "Gadget"],
        "quantity": [10, 5, 3, 20, 8],
        "price": [29.99, 49.99, 29.99, 9.99, 49.99],
    })
    session.create_temp_table("orders", orders)

    # Step 3: Run SQL queries
    print("=== All Orders ===")
    result = session.sql("SELECT * FROM orders")
    result.show()

    print("\n=== Revenue by Product ===")
    revenue = session.sql("""
        SELECT
            product,
            SUM(quantity) AS total_qty,
            SUM(quantity * price) AS total_revenue
        FROM orders
        GROUP BY product
        ORDER BY total_revenue DESC
    """)
    revenue.show()

    print("\n=== Orders Above Average ===")
    above_avg = session.sql("""
        SELECT *
        FROM orders
        WHERE quantity * price > (
            SELECT AVG(quantity * price) FROM orders
        )
    """)
    above_avg.show()

    # Step 4: Using sql_expr for hybrid workflows
    print("\n=== Hybrid SQL + DataFrame API ===")
    enriched = orders.with_column(
        "revenue",
        daft.sql_expr("quantity * price"),
    ).sort("revenue", desc=True)
    enriched.show()


if __name__ == "__main__":
    main()
