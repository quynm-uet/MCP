"""Search functionality for MCP tools."""

from .typesense_client import (
    TypesenseIndex,
    TypesenseIndexError,
)
from .typesense_registry import (
    initialize_typesense_for_domain,
    get_typesense_for_domain,
    clear_registry,
)

__all__ = [
    "TypesenseIndex",
    "TypesenseIndexError",
    "initialize_typesense_for_domain",
    "get_typesense_for_domain",
    "clear_registry",
]

