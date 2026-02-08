"""Tests for the SQL Query Analytics pipeline components."""

import daft
from daft.session import Session

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.session.manager import SessionManager
from src.tables.registry import TableRegistry
from src.queries.executor import QueryExecutor


def test_session_manager_creates_session():
    """SessionManager should create a valid Daft session."""
    mgr = SessionManager(catalog_type="memory", catalog_alias="test")
    session = mgr.create_session()
    assert session is not None
    assert isinstance(session, Session)


def test_table_registry_registers_pydict():
    """TableRegistry should register a pydict as a named table."""
    session = Session()
    registry = TableRegistry(session)
    registry.register_from_pydict("test_table", {"x": [1, 2, 3], "y": [4, 5, 6]})
    tables = registry.list_tables()
    assert len(tables) > 0


def test_query_executor_runs_sql():
    """QueryExecutor should execute SQL and return a DataFrame."""
    session = Session()
    registry = TableRegistry(session)
    registry.register_from_pydict("numbers", {"val": [10, 20, 30]})

    executor = QueryExecutor(session)
    df = executor.execute("SELECT val, val * 2 AS doubled FROM numbers", name="result")
    result = df.collect()
    assert result.count_rows() == 3


def test_query_executor_stores_results():
    """QueryExecutor should store named results for later retrieval."""
    session = Session()
    registry = TableRegistry(session)
    registry.register_from_pydict("data", {"a": [1, 2, 3]})

    executor = QueryExecutor(session)
    executor.execute("SELECT * FROM data", name="all_data")
    executor.execute("SELECT a FROM data WHERE a > 1", name="filtered")

    assert "all_data" in executor.list_results()
    assert "filtered" in executor.list_results()
    assert len(executor.list_results()) == 2


def test_end_to_end_pipeline():
    """Full pipeline: session -> register -> query -> collect."""
    # Step 1: Session
    mgr = SessionManager(catalog_type="memory")
    session = mgr.create_session()

    # Step 2: Register
    registry = TableRegistry(session)
    registry.register_from_pydict("employees", {
        "name": ["Alice", "Bob", "Charlie"],
        "dept": ["Eng", "Mkt", "Eng"],
        "salary": [100, 80, 90],
    })

    # Step 3: Query
    executor = QueryExecutor(session)
    df = executor.execute("""
        SELECT dept, AVG(salary) AS avg_salary
        FROM employees
        GROUP BY dept
        ORDER BY avg_salary DESC
    """)

    # Step 4: Collect and verify
    result = df.collect()
    assert result.count_rows() == 2
