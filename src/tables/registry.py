"""Table registration for making data sources available to the SQL engine.

Supports registering DataFrames, CSV files, Parquet files, and JSON files
as named tables in a Daft session.
"""

import logging
from pathlib import Path
from typing import Any

import daft
from daft.dataframe import DataFrame
from daft.session import Session

logger = logging.getLogger(__name__)


class TableRegistry:
    """Registers data sources as named tables in a Daft session.

    Args:
        session: The Daft session to register tables in.

    Examples:
        >>> from daft.session import Session
        >>> session = Session()
        >>> registry = TableRegistry(session)
        >>> registry.register_csv("sales", "data/sales.csv")
    """

    def __init__(self, session: Session) -> None:
        self.session = session

    def register_dataframe(self, name: str, df: DataFrame) -> None:
        """Register an existing DataFrame as a temporary table.

        Args:
            name: Table name for SQL queries.
            df: DataFrame to register.
        """
        self.session.create_temp_table(name, df)
        logger.info("Registered DataFrame as table '%s'", name)

    def register_csv(self, name: str, path: str, **kwargs: Any) -> None:
        """Register a CSV file as a temporary table.

        Args:
            name: Table name for SQL queries.
            path: Path to the CSV file or glob pattern.
            **kwargs: Additional arguments passed to daft.read_csv().
        """
        df = daft.read_csv(path, **kwargs)
        self.session.create_temp_table(name, df)
        logger.info("Registered CSV '%s' as table '%s'", path, name)

    def register_parquet(self, name: str, path: str, **kwargs: Any) -> None:
        """Register a Parquet file as a temporary table.

        Args:
            name: Table name for SQL queries.
            path: Path to the Parquet file or glob pattern.
            **kwargs: Additional arguments passed to daft.read_parquet().
        """
        df = daft.read_parquet(path, **kwargs)
        self.session.create_temp_table(name, df)
        logger.info("Registered Parquet '%s' as table '%s'", path, name)

    def register_json(self, name: str, path: str, **kwargs: Any) -> None:
        """Register a JSON file as a temporary table.

        Args:
            name: Table name for SQL queries.
            path: Path to the JSON file or glob pattern.
            **kwargs: Additional arguments passed to daft.read_json().
        """
        df = daft.read_json(path, **kwargs)
        self.session.create_temp_table(name, df)
        logger.info("Registered JSON '%s' as table '%s'", path, name)

    def register_from_pydict(self, name: str, data: dict[str, list]) -> None:
        """Register an in-memory Python dictionary as a temporary table.

        Args:
            name: Table name for SQL queries.
            data: Dictionary mapping column names to lists of values.
        """
        df = daft.from_pydict(data)
        self.session.create_temp_table(name, df)
        logger.info("Registered pydict as table '%s'", name)

    def register_from_config(self, table_config: dict[str, Any]) -> None:
        """Register a table from a configuration dictionary.

        Expected keys:
            name: Table name.
            format: File format ("csv", "parquet", "json").
            path: File path.

        Args:
            table_config: Configuration dictionary for the table.
        """
        name = table_config["name"]
        fmt = table_config["format"]
        path = table_config.get("path", "")

        if fmt == "csv":
            self.register_csv(name, path)
        elif fmt == "parquet":
            self.register_parquet(name, path)
        elif fmt == "json":
            self.register_json(name, path)
        else:
            raise ValueError(f"Unsupported table format: {fmt}")

    def list_tables(self, pattern: str | None = None) -> list:
        """List all registered tables.

        Args:
            pattern: Optional SQL LIKE pattern to filter table names.

        Returns:
            List of table identifiers.
        """
        tables = self.session.list_tables(pattern)
        logger.info("Found %d tables", len(tables))
        return tables
