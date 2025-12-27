from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from typing import Optional
import logging

from ..domain_registry import DomainConfigRegistry

logger = logging.getLogger(__name__)


class DatabaseLoaderMiddleware(BaseHTTPMiddleware):
    """Ensures per-conversation in-memory DB is available on request.state.database."""

    def __init__(
        self, 
        app, 
        domain_registry: DomainConfigRegistry
    ):
        """
        Initialize middleware with domain registry.
        
        Args:
            app: ASGI application
            domain_registry: Registry containing domain-specific caches (required)
        """
        super().__init__(app)
        self.domain_registry = domain_registry
        
        if not domain_registry:
            raise ValueError("domain_registry is required")
        
        logger.info("Middleware initialized with domain registry")

    def _extract_domain_from_path(self, path: str) -> Optional[str]:
        """
        Extract domain mount path from request path.
        
        Examples:
            /external-retail-v3/mcp/messages -> /external-retail-v3
            /internal-retail-v1/health -> /internal-retail-v1
            /health -> None (no domain)
            /v1/agentic-rlgym/domains -> None (global endpoint)
            
        Args:
            path: Request path
            
        Returns:
            Domain mount path or None if not found
        """
        # Handle root-level paths (no domain)
        if path.startswith("/health") or path.startswith("/v1/"):
            return None
            
        # Extract first path segment
        parts = path.lstrip("/").split("/")
        if not parts or not parts[0]:
            return None
            
        # Reconstruct mount path
        mount_path = f"/{parts[0]}"
        return mount_path

    async def dispatch(self, request: Request, call_next):
        conversation_id = request.headers.get("x-ms-client-session-id") or "default"
        
        # Extract domain from path
        mount_path = self._extract_domain_from_path(request.url.path)
        
        # Only set database if we have a domain mount path
        if mount_path:
            # Try to get domain-specific cache by path
            cache_to_use = self.domain_registry.get_cache_by_path(mount_path)
            
            if cache_to_use is None:
                raise RuntimeError(
                    f"No database cache available for mount path '{mount_path}'. "
                    f"Domain registry may not be properly configured."
                )
            
            logger.debug(f"Using domain cache for mount path '{mount_path}': {request.url.path}")
            
            # Get or create database for this conversation
            db = cache_to_use.get_or_create(conversation_id)
            request.state.database = db
        else:
            # No mount path - skip database initialization (for health checks, etc.)
            logger.debug(f"No mount path found, skipping database for: {request.url.path}")
        
        # Process request
        response = await call_next(request)
        
        # Cleanup expired caches across all domains
        for domain_config in self.domain_registry.get_all_domains():
            domain_cache = self.domain_registry.get_cache(domain_config.domain)
            if domain_cache:
                domain_cache.clear_expired()
        
        return response


