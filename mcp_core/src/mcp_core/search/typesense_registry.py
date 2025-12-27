"""Global registry for domain-scoped Typesense clients."""

import hashlib
import logging
import uuid
from typing import Any, Dict, Optional

from .typesense_client import TypesenseIndex, TypesenseIndexError

logger = logging.getLogger(__name__)

# Global registry: domain_name -> TypesenseIndex
_typesense_registry: Dict[str, TypesenseIndex] = {}


def _generate_collection_name(domain: str, snippets: list[str]) -> str:
    """
    Generate a deterministic collection name from domain and snippets.
    
    Args:
        domain: Domain identifier
        snippets: List of snippet strings
        
    Returns:
        Collection name in format: <domain>_<hash>
    """
    # Create deterministic hash from snippets
    snippets_content = "\n".join(sorted(snippets))
    hash_obj = hashlib.sha256(snippets_content.encode("utf-8"))
    hash_hex = hash_obj.hexdigest()[:8]  # Use first 8 chars of hash
    
    # Sanitize domain name (replace special chars with underscores)
    safe_domain = domain.replace("-", "_").replace(".", "_")
    
    collection_name = f"{safe_domain}_{hash_hex}"
    logger.info(f"Generated collection name: {collection_name}")
    
    return collection_name


def initialize_typesense_for_domain(
    domain: str,
    snippets: list[str],
    host: str = "127.0.0.1",
    port: int = 8108,
    timeout: float = 30.0,
    api_key: str | None = None,
) -> Optional[TypesenseIndex]:
    """
    Initialize Typesense client for a domain with its snippets.
    
    Args:
        domain: Domain identifier
        snippets: List of knowledge base snippets
        host: Typesense server host
        port: Typesense server port
        timeout: Connection timeout in seconds
        api_key: Typesense API key (if None, uses TYPESENSE_API_KEY env var or "Fake")
        
    Returns:
        TypesenseIndex instance or None if initialization fails
    """
    if not snippets:
        logger.info(f"Domain '{domain}' has no snippets, skipping Typesense initialization")
        return None
    
    try:
        # Generate collection name
        collection_name = _generate_collection_name(domain, snippets)
        
        # Initialize client
        logger.info(f"Initializing Typesense for domain '{domain}' with collection '{collection_name}'")
        logger.info(f"Connection parameters: host={host}, port={port}, timeout={timeout}, snippets_count={len(snippets)}")
        client = TypesenseIndex(
            collection_name=collection_name,
            host=host,
            port=port,
            timeout=timeout,
            api_key=api_key,
            read_only=False,
        )
        
        logger.info(f"TypesenseIndex created, is_available={client.is_available}")
        if not client.is_available:
            logger.warning(f"Typesense client for domain '{domain}' is not available after initialization")
            logger.warning(f"Check connection parameters: host={host}, port={port}, timeout={timeout}")
            return None
        
        # Check if collection needs to be populated
        doc_count = client.get_document_count()
        logger.info(f"Collection '{collection_name}' has {doc_count} documents")
        
        if doc_count == 0:
            logger.info(f"Populating collection '{collection_name}' with {len(snippets)} snippets")
            
            # Add snippets as documents
            for i, snippet in enumerate(snippets):
                doc_id = f"{domain}_snippet_{i}_{uuid.uuid4().hex[:8]}"
                try:
                    doc = {
                        "id": doc_id,
                        "source": domain,
                        "chunk_index": i,
                        "num_tokens": len(snippet.split()),
                        "content": snippet,
                        "text": snippet,
                    }
                    # Use upsert to avoid errors if document already exists
                    client.documents.upsert(doc)
                    logger.debug(f"Added snippet {i+1}/{len(snippets)}: {doc_id}")
                except Exception as e:
                    logger.error(f"Failed to add snippet {i}: {e}")
                    raise
            
            # Verify population
            final_count = client.get_document_count()
            logger.info(f"Collection '{collection_name}' now has {final_count} documents")
        else:
            logger.info(f"Collection '{collection_name}' already populated, skipping load")
        
        # Register client
        _typesense_registry[domain] = client
        logger.info(f"Typesense client registered for domain '{domain}'")
        
        return client
        
    except TypesenseIndexError as e:
        logger.warning(f"Failed to initialize Typesense for domain '{domain}': {e}", exc_info=True)
        logger.warning(f"Connection parameters were: host={host}, port={port}, timeout={timeout}")
        return None
    except Exception as e:
        logger.error(f"Unexpected error initializing Typesense for domain '{domain}': {e}", exc_info=True)
        logger.error(f"Connection parameters were: host={host}, port={port}, timeout={timeout}")
        return None


def get_typesense_for_domain(domain: str) -> Optional[TypesenseIndex]:
    """
    Get Typesense client for a specific domain.
    
    Args:
        domain: Domain identifier
        
    Returns:
        TypesenseIndex instance or None if not found
    """
    client = _typesense_registry.get(domain)
    if client is None:
        logger.warning(f"No Typesense client found for domain '{domain}'")
    return client


def clear_registry() -> None:
    """Clear the Typesense registry (mainly for testing)."""
    global _typesense_registry
    _typesense_registry = {}
    logger.info("Typesense registry cleared")

