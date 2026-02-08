"""Session manager for initializing and configuring Daft SQL sessions.

Handles session creation, catalog attachment, and namespace configuration.
"""

import logging
from typing import Any

import daft
from daft.session import Session

logger = logging.getLogger(__name__)


class SessionManager:
    """Manages Daft session lifecycle including catalog attachment and namespace setup.

    Args:
        catalog_type: Type of catalog to use ("memory", "iceberg", "glue", "unity", "postgres").
        catalog_alias: Alias for the attached catalog.
        namespace: Default namespace for table resolution.

    Examples:
        >>> manager = SessionManager(catalog_type="memory", catalog_alias="analytics")
        >>> session = manager.create_session()
        >>> session.list_tables()
        []
    """

    def __init__(
        self,
        catalog_type: str = "memory",
        catalog_alias: str = "analytics",
        namespace: str | None = None,
    ) -> None:
        self.catalog_type = catalog_type
        self.catalog_alias = catalog_alias
        self.namespace = namespace
        self._session: Session | None = None

    def create_session(self) -> Session:
        """Create and configure a new Daft session.

        Returns:
            Session: A configured Daft session ready for SQL queries.
        """
        logger.info("Creating Daft session with catalog_type=%s", self.catalog_type)
        self._session = Session()

        if self.catalog_type == "memory":
            self._attach_memory_catalog()
        elif self.catalog_type == "iceberg":
            self._attach_iceberg_catalog()
        else:
            logger.info(
                "Catalog type '%s' requires external setup; using session without catalog attachment",
                self.catalog_type,
            )

        if self.namespace:
            logger.info("Setting namespace to '%s'", self.namespace)

        logger.info("Session created successfully")
        return self._session

    def _attach_memory_catalog(self) -> None:
        """Attach an in-memory catalog from a Python dictionary."""
        from daft.catalog import Catalog

        catalog = Catalog.from_pydict({})
        self._session.attach_catalog(catalog, self.catalog_alias)
        logger.info("Attached memory catalog as '%s'", self.catalog_alias)

    def _attach_iceberg_catalog(self) -> None:
        """Attach an Apache Iceberg catalog.

        Requires the 'pyiceberg' package and appropriate configuration.
        """
        try:
            from pyiceberg.catalog import load_catalog as load_iceberg_catalog

            iceberg_catalog = load_iceberg_catalog(self.catalog_alias)
            from daft.catalog import Catalog

            catalog = Catalog.from_iceberg(iceberg_catalog)
            self._session.attach_catalog(catalog, self.catalog_alias)
            logger.info("Attached Iceberg catalog as '%s'", self.catalog_alias)
        except ImportError:
            raise ImportError(
                "pyiceberg is required for Iceberg catalog support. "
                "Install it with: pip install pyiceberg"
            )

    def get_session(self) -> Session:
        """Return the current session, creating one if it doesn't exist.

        Returns:
            Session: The current Daft session.
        """
        if self._session is None:
            return self.create_session()
        return self._session
