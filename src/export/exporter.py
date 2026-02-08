"""Result export to various formats.

Supports exporting Daft DataFrames to Parquet, CSV, Pandas DataFrames,
Arrow Tables, and stdout display.
"""

import logging
from pathlib import Path
from typing import Any, Literal

from daft.dataframe import DataFrame

logger = logging.getLogger(__name__)


class ResultExporter:
    """Exports query results to various output formats.

    Args:
        output_dir: Default directory for file-based exports.
        preview_rows: Default number of rows to show for "show" format.

    Examples:
        >>> exporter = ResultExporter(output_dir="output")
        >>> exporter.export(df, name="results", fmt="parquet")
    """

    def __init__(
        self,
        output_dir: str = "output",
        preview_rows: int = 20,
    ) -> None:
        self.output_dir = Path(output_dir)
        self.preview_rows = preview_rows

    def export(
        self,
        df: DataFrame,
        name: str,
        fmt: str = "show",
        **kwargs: Any,
    ) -> Any:
        """Export a DataFrame in the specified format.

        Args:
            df: DataFrame to export.
            name: Name for the export (used in filenames).
            fmt: Export format ("parquet", "csv", "pandas", "arrow", "show").
            **kwargs: Additional format-specific arguments.

        Returns:
            Format-dependent result (file paths, pandas DataFrame, Arrow table, or None).
        """
        if fmt == "parquet":
            return self.to_parquet(df, name, **kwargs)
        elif fmt == "csv":
            return self.to_csv(df, name, **kwargs)
        elif fmt == "pandas":
            return self.to_pandas(df)
        elif fmt == "arrow":
            return self.to_arrow(df)
        elif fmt == "show":
            return self.show(df, n=kwargs.get("n", self.preview_rows))
        else:
            raise ValueError(f"Unsupported export format: {fmt}")

    def to_parquet(
        self,
        df: DataFrame,
        name: str,
        compression: str = "snappy",
        write_mode: Literal["append", "overwrite"] = "overwrite",
    ) -> DataFrame:
        """Write DataFrame to Parquet files.

        Args:
            df: DataFrame to write.
            name: Subdirectory name within the output directory.
            compression: Compression codec ("snappy", "gzip", "zstd", "lz4").
            write_mode: "append" or "overwrite".

        Returns:
            DataFrame containing the written file paths.
        """
        output_path = self.output_dir / name
        output_path.mkdir(parents=True, exist_ok=True)
        logger.info("Writing Parquet to '%s'", output_path)
        result = df.write_parquet(
            str(output_path),
            compression=compression,
            write_mode=write_mode,
        )
        logger.info("Parquet export complete: %s", output_path)
        return result

    def to_csv(
        self,
        df: DataFrame,
        name: str,
        write_mode: Literal["append", "overwrite"] = "overwrite",
    ) -> DataFrame:
        """Write DataFrame to CSV files.

        Args:
            df: DataFrame to write.
            name: Subdirectory name within the output directory.
            write_mode: "append" or "overwrite".

        Returns:
            DataFrame containing the written file paths.
        """
        output_path = self.output_dir / name
        output_path.mkdir(parents=True, exist_ok=True)
        logger.info("Writing CSV to '%s'", output_path)
        result = df.write_csv(str(output_path), write_mode=write_mode)
        logger.info("CSV export complete: %s", output_path)
        return result

    def to_pandas(self, df: DataFrame) -> "Any":
        """Convert DataFrame to a Pandas DataFrame.

        Args:
            df: DataFrame to convert.

        Returns:
            pandas.DataFrame with the query results.
        """
        logger.info("Converting to Pandas DataFrame")
        return df.to_pandas()

    def to_arrow(self, df: DataFrame) -> "Any":
        """Convert DataFrame to a PyArrow Table.

        Args:
            df: DataFrame to convert.

        Returns:
            pyarrow.Table with the query results.
        """
        logger.info("Converting to Arrow Table")
        return df.to_arrow()

    def show(self, df: DataFrame, n: int | None = None) -> None:
        """Display DataFrame results to stdout.

        Args:
            df: DataFrame to display.
            n: Number of rows to show.
        """
        rows = n or self.preview_rows
        logger.info("Displaying first %d rows", rows)
        df.show(rows)
