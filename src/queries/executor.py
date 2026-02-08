"""SQL query execution against Daft sessions.

Provides query composition, execution, and result inspection using
Daft's built-in SQL engine. Supports standard SQL syntax including
SELECT, JOIN, GROUP BY, window functions, and subqueries.
"""

import logging
from typing import Any

import daft
from daft.dataframe import DataFrame
from daft.session import Session

logger = logging.getLogger(__name__)


class QueryExecutor:
    """Executes SQL queries against a Daft session and inspects results.

    Args:
        session: The Daft session to execute queries against.

    Examples:
        >>> from daft.session import Session
        >>> session = Session()
        >>> executor = QueryExecutor(session)
        >>> df = executor.execute("SELECT 1 AS value")
    """

    def __init__(self, session: Session) -> None:
        self.session = session
        self._results: dict[str, DataFrame] = {}

    def execute(self, sql: str, name: str | None = None) -> DataFrame:
        """Execute a SQL query and return the result as a DataFrame.

        The query is executed lazily. Use show(), collect(), or an export
        method to materialize the results.

        Args:
            sql: SQL query string.
            name: Optional name to store the result for later reference.

        Returns:
            DataFrame containing the query results.
        """
        logger.info("Executing query%s: %s", f" '{name}'" if name else "", sql[:100].strip())
        result = self.session.sql(sql)
        if result is None:
            raise ValueError(f"Query returned no result: {sql[:100]}")
        if name:
            self._results[name] = result
        return result

    def execute_with_globals(self, sql: str, name: str | None = None, **bindings: DataFrame) -> DataFrame:
        """Execute a SQL query using daft.sql() with global variable registration.

        This allows referencing Python DataFrame variables directly in SQL
        without prior table registration.

        Args:
            sql: SQL query string.
            name: Optional name to store the result.
            **bindings: Additional DataFrame bindings (CTEs).

        Returns:
            DataFrame containing the query results.
        """
        logger.info("Executing query with globals%s", f" '{name}'" if name else "")
        result = daft.sql(sql, **bindings)
        if name:
            self._results[name] = result
        return result

    def show(self, df: DataFrame, n: int = 20) -> None:
        """Display query results in a formatted table.

        Args:
            df: DataFrame to display.
            n: Number of rows to show.
        """
        logger.info("Showing first %d rows", n)
        df.show(n)

    def explain(self, df: DataFrame, show_all: bool = False) -> None:
        """Display the optimized query plan.

        Args:
            df: DataFrame whose query plan to display.
            show_all: If True, show all plan stages (logical, optimized, physical).
        """
        logger.info("Explaining query plan")
        df.explain(show_all=show_all)

    def collect(self, df: DataFrame) -> DataFrame:
        """Materialize a lazy DataFrame into memory.

        Args:
            df: Lazy DataFrame to materialize.

        Returns:
            Materialized DataFrame with all results in memory.
        """
        logger.info("Collecting query results")
        return df.collect()

    def get_result(self, name: str) -> DataFrame:
        """Retrieve a previously stored query result by name.

        Args:
            name: Name of the stored result.

        Returns:
            The stored DataFrame.

        Raises:
            KeyError: If no result with that name exists.
        """
        if name not in self._results:
            raise KeyError(f"No result stored with name '{name}'. Available: {list(self._results.keys())}")
        return self._results[name]

    def list_results(self) -> list[str]:
        """List the names of all stored query results.

        Returns:
            List of result names.
        """
        return list(self._results.keys())

    def execute_from_config(self, query_config: dict[str, Any]) -> DataFrame:
        """Execute a query defined in a configuration dictionary.

        Expected keys:
            name: Query result name.
            sql: SQL query string.
            description: (optional) Description of the query.

        Args:
            query_config: Configuration dictionary for the query.

        Returns:
            DataFrame containing the query results.
        """
        name = query_config["name"]
        sql = query_config["sql"]
        description = query_config.get("description", "")
        if description:
            logger.info("Query '%s': %s", name, description)
        return self.execute(sql, name=name)
