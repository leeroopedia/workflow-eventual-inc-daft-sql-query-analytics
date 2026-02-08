#!/usr/bin/env python3
"""Interactive SQL query tool for ad-hoc analytics.

Start an interactive session where you can register tables and
run SQL queries one at a time. Useful for exploratory data analysis.

Usage:
    python scripts/interactive_query.py
    python scripts/interactive_query.py --data sales=data/sales.csv products=data/products.parquet
    python scripts/interactive_query.py --help
"""

import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.session.manager import SessionManager
from src.tables.registry import TableRegistry
from src.queries.executor import QueryExecutor

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def detect_format(path: str) -> str:
    """Detect file format from extension.

    Args:
        path: File path.

    Returns:
        Format string ("csv", "parquet", or "json").
    """
    suffix = Path(path).suffix.lower()
    format_map = {
        ".csv": "csv",
        ".parquet": "parquet",
        ".json": "json",
        ".jsonl": "json",
    }
    if suffix not in format_map:
        raise ValueError(f"Cannot detect format for '{path}'. Supported: {list(format_map.keys())}")
    return format_map[suffix]


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--data",
        nargs="*",
        default=[],
        help="Data files to register as tables (format: name=path, e.g., sales=data/sales.csv)",
    )
    parser.add_argument(
        "--preview-rows",
        type=int,
        default=20,
        help="Default number of rows to display (default: 20)",
    )
    args = parser.parse_args()

    # Create session
    session_mgr = SessionManager(catalog_type="memory")
    session = session_mgr.create_session()
    registry = TableRegistry(session)
    executor = QueryExecutor(session)

    # Register data files
    for spec in args.data:
        if "=" not in spec:
            raise ValueError(f"Invalid data spec '{spec}'. Expected format: name=path")
        name, path = spec.split("=", 1)
        fmt = detect_format(path)
        registry.register_from_config({"name": name, "format": fmt, "path": path})

    # Interactive loop
    print("\nDaft SQL Interactive Query Tool")
    print("=" * 40)
    print("Commands:")
    print("  .tables          - List registered tables")
    print("  .explain <query> - Show query plan")
    print("  .quit            - Exit")
    print()

    tables = registry.list_tables()
    if tables:
        print(f"Registered tables: {tables}")
    else:
        print("No tables registered. Use --data to load files.")
    print()

    while True:
        try:
            query = input("sql> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting.")
            break

        if not query:
            continue

        if query.lower() in (".quit", ".exit", "quit", "exit"):
            break
        elif query.lower() == ".tables":
            print(registry.list_tables())
            continue
        elif query.lower().startswith(".explain "):
            sql = query[len(".explain "):]
            try:
                df = executor.execute(sql)
                executor.explain(df)
            except Exception as e:
                print(f"Error: {e}")
            continue

        try:
            df = executor.execute(query)
            executor.show(df, n=args.preview_rows)
        except Exception as e:
            print(f"Error: {e}")

    print("Session ended.")


if __name__ == "__main__":
    main()
