#!/usr/bin/env python3
"""Run the SQL Query Analytics pipeline.

Loads configuration, registers data sources as tables, executes SQL queries,
and exports results to the desired format.

Usage:
    python scripts/run_pipeline.py
    python scripts/run_pipeline.py --config config/pipeline_config.yaml
    python scripts/run_pipeline.py --config config/pipeline_config.yaml --export-format parquet
    python scripts/run_pipeline.py --help
"""

import argparse
import logging
import sys
from pathlib import Path

import yaml

# Add project root to path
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


def load_config(config_path: str) -> dict:
    """Load pipeline configuration from a YAML file.

    Args:
        config_path: Path to the YAML configuration file.

    Returns:
        Configuration dictionary.
    """
    with open(config_path) as f:
        return yaml.safe_load(f)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--config",
        default="config/pipeline_config.yaml",
        help="Path to pipeline configuration YAML (default: config/pipeline_config.yaml)",
    )
    parser.add_argument(
        "--export-format",
        choices=["parquet", "csv", "pandas", "arrow", "show"],
        default=None,
        help="Override the export format from config",
    )
    parser.add_argument(
        "--output-dir",
        default=None,
        help="Override the output directory from config",
    )
    parser.add_argument(
        "--preview-rows",
        type=int,
        default=None,
        help="Number of rows to preview (for 'show' format)",
    )
    args = parser.parse_args()

    # Load configuration
    config = load_config(args.config)
    session_config = config.get("session", {})
    table_configs = config.get("tables", [])
    query_configs = config.get("queries", [])
    export_config = config.get("export", {})

    # Apply CLI overrides
    export_format = args.export_format or export_config.get("format", "show")
    output_dir = args.output_dir or export_config.get("output_dir", "output")
    preview_rows = args.preview_rows or export_config.get("preview_rows", 20)

    # Step 1: Session and Catalog Setup
    logger.info("Step 1: Setting up session and catalog")
    session_mgr = SessionManager(
        catalog_type=session_config.get("catalog_type", "memory"),
        catalog_alias=session_config.get("catalog_alias", "analytics"),
        namespace=session_config.get("namespace"),
    )
    session = session_mgr.create_session()

    # Step 2: Table Registration
    logger.info("Step 2: Registering tables")
    registry = TableRegistry(session)
    for table_config in table_configs:
        registry.register_from_config(table_config)
    logger.info("Registered %d tables: %s", len(table_configs), registry.list_tables())

    # Step 3 & 4: SQL Query Composition and Execution
    logger.info("Step 3-4: Executing SQL queries")
    executor = QueryExecutor(session)
    for query_config in query_configs:
        df = executor.execute_from_config(query_config)
        logger.info("Query '%s' planned successfully", query_config["name"])

    # Step 5: Result Export
    logger.info("Step 5: Exporting results")
    exporter = ResultExporter(output_dir=output_dir, preview_rows=preview_rows)
    for result_name in executor.list_results():
        logger.info("Exporting result '%s' as %s", result_name, export_format)
        df = executor.get_result(result_name)
        exporter.export(df, name=result_name, fmt=export_format)

    logger.info("Pipeline completed successfully")


if __name__ == "__main__":
    main()
