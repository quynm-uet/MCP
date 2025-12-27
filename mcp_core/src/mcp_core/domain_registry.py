"""Domain configuration registry for MCP servers."""

from typing import Dict, List, Optional, TYPE_CHECKING
import logging

from .domain_config import DomainConfig

if TYPE_CHECKING:
    from .db.cache import DatabaseCache

logger = logging.getLogger(__name__)


class DomainConfigRegistry:
    """
    Registry for managing multiple domain configurations within an MCP server.

    This allows a single MCP server to serve multiple domains, each with its own
    set of tools, policies, and data sources.
    """

    def __init__(self):
        """Initialize an empty domain registry."""
        self._domains: Dict[str, DomainConfig] = {}
        self._path_to_domain: Dict[str, str] = {}
        self._domain_caches: Dict[str, "DatabaseCache"] = {}

    def register(self, config: DomainConfig) -> None:
        """
        Register a domain configuration.

        Args:
            config: Domain configuration to register

        Raises:
            ValueError: If domain with same identifier or http_mount_path already exists
        """
        # Check for duplicate domain identifier
        if config.domain in self._domains:
            raise ValueError(
                f"Domain '{config.domain}' is already registered. "
                f"Each domain must have a unique identifier."
            )

        # Check for duplicate http_mount_path
        if config.http_mount_path in self._path_to_domain:
            existing_domain = self._path_to_domain[config.http_mount_path]
            raise ValueError(
                f"HTTP mount path '{config.http_mount_path}' is already used by domain '{existing_domain}'. "
                f"Each domain must have a unique HTTP mount path."
            )

        # Register the domain
        self._domains[config.domain] = config
        self._path_to_domain[config.http_mount_path] = config.domain

        logger.info(
            f"Registered domain '{config.domain}' at path '{config.http_mount_path}'"
        )

    def get_by_domain(self, domain: str) -> Optional[DomainConfig]:
        """
        Get domain configuration by domain identifier.

        Args:
            domain: Domain identifier

        Returns:
            Domain configuration or None if not found
        """
        return self._domains.get(domain)

    def get_by_path(self, http_mount_path: str) -> Optional[DomainConfig]:
        """
        Get domain configuration by HTTP mount path.

        Args:
            http_mount_path: HTTP mount path (e.g., '/external-retail-v3')

        Returns:
            Domain configuration or None if not found
        """
        domain = self._path_to_domain.get(http_mount_path)
        if domain is None:
            return None
        return self._domains.get(domain)

    def get_all_domains(self) -> List[DomainConfig]:
        """
        Get all registered domain configurations.

        Returns:
            List of all domain configurations
        """
        return list(self._domains.values())

    def get_all_paths(self) -> List[str]:
        """
        Get all registered HTTP mount paths.

        Returns:
            List of all HTTP mount paths
        """
        return list(self._path_to_domain.keys())

    def __len__(self) -> int:
        """Return the number of registered domains."""
        return len(self._domains)

    def __contains__(self, domain: str) -> bool:
        """Check if a domain is registered."""
        return domain in self._domains

    def register_cache(self, domain: str, cache: "DatabaseCache") -> None:
        """
        Register a database cache for a specific domain.

        Args:
            domain: Domain identifier
            cache: DatabaseCache instance for this domain

        Raises:
            ValueError: If domain is not registered
        """
        if domain not in self._domains:
            raise ValueError(
                f"Cannot register cache for domain '{domain}': domain is not registered. "
                f"Register the domain configuration first using register()."
            )

        self._domain_caches[domain] = cache
        logger.info(f"Registered database cache for domain '{domain}'")

    def get_cache(self, domain: str) -> Optional["DatabaseCache"]:
        """
        Get database cache for a specific domain.

        Args:
            domain: Domain identifier

        Returns:
            DatabaseCache instance or None if not found
        """
        return self._domain_caches.get(domain)

    def get_cache_by_path(self, http_mount_path: str) -> Optional["DatabaseCache"]:
        """
        Get database cache by HTTP mount path.

        Args:
            http_mount_path: HTTP mount path (e.g., '/external-retail-v3')

        Returns:
            DatabaseCache instance or None if not found
        """
        domain = self._path_to_domain.get(http_mount_path)
        if domain is None:
            return None
        return self._domain_caches.get(domain)

