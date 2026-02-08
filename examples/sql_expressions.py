#!/usr/bin/env python3
"""SQL expressions example: Using sql_expr() for hybrid SQL-DataFrame workflows.

Demonstrates:
- Using daft.sql_expr() to embed SQL within DataFrame operations
- Combining SQL expressions with DataFrame API methods
- CASE WHEN expressions
- String manipulation via SQL
"""

import daft


def main() -> None:
    # Create a sample DataFrame
    df = daft.from_pydict({
        "name": ["Alice", "Bob", "Charlie", "Diana", "Eve"],
        "department": ["Engineering", "Marketing", "Engineering", "Marketing", "Engineering"],
        "salary": [95000, 72000, 88000, 68000, 110000],
        "years": [5, 3, 4, 2, 8],
    })

    print("=== Original Data ===")
    df.show()

    # Use sql_expr for computed columns
    print("\n=== With SQL-Computed Columns ===")
    enriched = (
        df
        .with_column("annual_bonus", daft.sql_expr("salary * 0.1"))
        .with_column("total_comp", daft.sql_expr("salary + salary * 0.1"))
        .with_column(
            "seniority",
            daft.sql_expr("CASE WHEN years >= 5 THEN 'Senior' ELSE 'Junior' END"),
        )
    )
    enriched.show()

    # Use sql_expr in filters
    print("\n=== High Earners (SQL filter) ===")
    high_earners = df.where("salary > 80000 AND department = 'Engineering'")
    high_earners.show()

    # Full SQL query using daft.sql() with automatic variable detection
    print("\n=== Department Summary (SQL query) ===")
    summary = daft.sql("""
        SELECT
            department,
            COUNT(*) AS headcount,
            AVG(salary) AS avg_salary,
            MIN(salary) AS min_salary,
            MAX(salary) AS max_salary
        FROM df
        GROUP BY department
    """)
    summary.show()

    # SQL with CTE bindings
    print("\n=== Using CTE Bindings ===")
    engineers = df.where("department = 'Engineering'")
    result = daft.sql(
        "SELECT name, salary FROM team ORDER BY salary DESC",
        team=engineers,
    )
    result.show()


if __name__ == "__main__":
    main()
