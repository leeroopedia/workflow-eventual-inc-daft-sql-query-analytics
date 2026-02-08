#!/usr/bin/env python3
"""Export SQL query results to a specified format.

Runs a single SQL query against registered tables and exports the result.

Usage:
    python scripts/export_results.py --sql "SELECT * FROM sales" --data sales=data/sales.csv --format parquet --output output/
    python scripts/export_results.py --sql "SELECT * FROM sales" --data sales=data/sales.csv --format pandas
    python scripts/export_results.py --help
"""

import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.session.manager import SessionManager
from src.tables.registry import TableRegistry
from src.queries.executor import QueryExecutor
from src.export.exporter import ResultExporter

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def detect_format(path: str) -> str:
    """Detect file format from extension."""
    suffix = Path(path).suffix.lower()
    format_map = {".csv": "csv", ".parquet": "parquet", ".json": "json"}
    if suffix not in format_map:
        raise ValueError(f"Cannot detect format for '{path}'")
    return format_map[suffix]


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--sql",
        required=True,
        help="SQL query to execute",
    )
    parser.add_argument(
        "--data",
        nargs="*",
        default=[],
        help="Data files to register (format: name=path)",
    )
    parser.add_argument(
        "--format",
        choices=["parquet", "csv", "pandas", "arrow", "show"],
        default="show",
        help="Export format (default: show)",
    )
    parser.add_argument(
        "--output",
        default="output",
        help="Output directory for file exports (default: output)",
    )
    parser.add_argument(
        "--name",
        default="query_result",
        help="Name for the export (default: query_result)",
    )
    args = parser.parse_args()

    # Setup
    session_mgr = SessionManager(catalog_type="memory")
    session = session_mgr.create_session()
    registry = TableRegistry(session)

    # Register data
    for spec in args.data:
        if "=" not in spec:
            raise ValueError(f"Invalid data spec '{spec}'. Expected: name=path")
        name, path = spec.split("=", 1)
        fmt = detect_format(path)
        registry.register_from_config({"name": name, "format": fmt, "path": path})

    # Execute and export
    executor = QueryExecutor(session)
    df = executor.execute(args.sql, name=args.name)

    exporter = ResultExporter(output_dir=args.output)
    result = exporter.export(df, name=args.name, fmt=args.format)

    if args.format == "pandas":
        print(result)
    elif args.format == "arrow":
        print(result)

    logger.info("Export complete")


if __name__ == "__main__":
    main()
