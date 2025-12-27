"""Typesense search client for MCP tools."""

import logging
import os
import re
from pathlib import Path
from typing import Any

try:
    import typesense
    import typesense.exceptions
    TYPESENSE_AVAILABLE = True
except ImportError:
    TYPESENSE_AVAILABLE = False
    typesense = None  # type: ignore

logger = logging.getLogger(__name__)


class TypesenseIndexError(Exception):
    """Exception raised when Typesense operations fail."""
    pass


HIGHLIGHT_SETTINGS = {
    "highlight_fields": "text",
    "highlight_full_fields": "text",
    "highlight_affix_num_tokens": 20,
    "highlight_num_snippets": 5,
    "highlight_snippet_threshold": 5,
    "highlight_start_tag": "<mark>",
    "highlight_end_tag": "</mark>",
}


SCHEMA_FIELDS = [
    {"name": "id", "type": "string"},
    {
        "name": "source",
        "type": "string",
        "facet": True,
    },
    {"name": "chunk_index", "type": "int32"},
    {"name": "num_tokens", "type": "int32"},
    {"name": "content", "type": "string"},
    {"name": "text", "type": "string"},
    {
        "name": "embedding",
        "type": "float[]",
        "embed": {
            "from": ["text"],
            "model_config": {
                "model_name": "ts/e5-small",
            },
        },
    },
]


def get_api_key(api_key_file: str | Path | None = None) -> str:
    """Get Typesense API key from file or environment."""
    if api_key_file is not None:
        try:
            with open(api_key_file, "r", encoding="utf8") as f:
                return f.read().strip()
        except FileNotFoundError:
            raise TypesenseIndexError(f"API key file {api_key_file} does not exist.")
    return os.environ.get("TYPESENSE_API_KEY", "Fake")


class TypesenseIndex:
    """Client for searching documents in Typesense."""

    def __init__(
        self,
        collection_name: str,
        host: str = "127.0.0.1",
        port: int = 8108,
        timeout: float = 30.0,
        api_key: str | None = None,
        api_key_file: str | Path | None = None,
        read_only: bool = True,
    ):
        """Initialize Typesense client.
        
        Args:
            collection_name: Name of the Typesense collection
            host: Typesense server host
            port: Typesense server port
            timeout: Connection timeout in seconds
            api_key: API key as string (takes precedence over api_key_file and env)
            api_key_file: Path to file containing API key
            read_only: Whether client is read-only
            
        Raises:
            TypesenseIndexError: If initialization fails
        """
        if not TYPESENSE_AVAILABLE:
            raise TypesenseIndexError(
                "Typesense library not available. Install with: pip install typesense"
            )
            
        self.collection_name = collection_name
        self.allowed_sources: list[str] = []
        self.read_only = read_only
        self.is_available = False
        
        try:
            # Use provided api_key, or get from file/env
            if api_key:
                typesense_api_key = api_key
            else:
                typesense_api_key = get_api_key(api_key_file)
            api_key_preview = f"{typesense_api_key[:4]}..." if len(typesense_api_key) > 4 else "***"
            logger.info(
                f"Initializing Typesense client: host={host}, port={port}, timeout={timeout}, "
                f"collection={collection_name}, api_key={api_key_preview}"
            )

            self.client = typesense.Client(  # type: ignore
                {
                    "api_key": typesense_api_key,
                    "nodes": [{"host": host, "port": str(port), "protocol": "http"}],
                    "connection_timeout_seconds": timeout,
                }
            )
            logger.debug("Typesense client created, ensuring collection exists...")
            self._ensure_collection()
            logger.debug("Collection ensured, getting documents interface...")
            self.documents = self.client.collections[self.collection_name].documents
            self.is_available = True
            logger.info(f"Typesense client initialized successfully for collection '{collection_name}'")
        except Exception as e:
            # Log error details for debugging
            logger.error(f"Failed to initialize Typesense client: {e}", exc_info=True)
            logger.error(
                f"Connection details: host={host}, port={port}, "
                f"timeout={timeout}, collection={collection_name}"
            )
            self.is_available = False

    def _ensure_collection(self):
        """Ensure collection exists."""
        if not self.client:
            logger.warning("Typesense client is None, cannot ensure collection")
            return
            
        collection_exists = True
        try:
            logger.debug(f"Checking if collection '{self.collection_name}' exists...")
            self.client.collections[self.collection_name].retrieve()
            logger.debug(f"Collection '{self.collection_name}' already exists")
        except typesense.exceptions.ObjectNotFound:  # type: ignore
            collection_exists = False
            logger.debug(f"Collection '{self.collection_name}' does not exist, will create if not read-only")
        except Exception as e:
            logger.error(f"Error checking collection existence: {e}", exc_info=True)
            raise
            
        if not collection_exists and not self.read_only:
            try:
                logger.info(f"Creating collection '{self.collection_name}'...")
                self.client.collections.create(
                    {
                        "name": self.collection_name,
                        "fields": SCHEMA_FIELDS,
                    }
                )
                logger.info(f"Collection '{self.collection_name}' created successfully")
            except typesense.exceptions.ObjectAlreadyExists:  # type: ignore
                # Collection was created between check and create (race condition)
                logger.info(f"Collection '{self.collection_name}' already exists (created concurrently)")
            except Exception as e:
                logger.error(f"Failed to create collection '{self.collection_name}': {e}", exc_info=True)
                raise

    def set_allowed_search_sources(self, allowed_sources: list[str]):
        """Set allowed sources for filtering search results."""
        self.allowed_sources = allowed_sources.copy()

    def get_document_count(self) -> int:
        """Get total number of documents in collection.
        
        Returns:
            Number of documents in collection
            
        Raises:
            TypesenseIndexError: If operation fails
        """
        if not self.is_available:
            raise TypesenseIndexError("Typesense client not available")
            
        try:
            # Use search with empty query to get count
            result = self.documents.search({
                "q": "*",
                "query_by": "text",
                "per_page": 0,
            })
            count = result.get("found", 0)
            logger.debug(f"Typesense collection '{self.collection_name}' has {count} documents")
            return count
        except Exception as e:
            logger.error(f"Failed to get document count: {e}")
            raise TypesenseIndexError(f"Failed to get document count: {e}")

    def add_document(self, document_id: str, title: str, content: str, source: str) -> bool:
        """Add a single document to the collection.
        
        Args:
            document_id: Unique document identifier
            title: Document title
            content: Document content
            source: Source identifier (e.g., article ID)
            
        Returns:
            True if successful
            
        Raises:
            TypesenseIndexError: If operation fails
        """
        if not self.is_available:
            raise TypesenseIndexError("Typesense client not available")
            
        if self.read_only:
            raise TypesenseIndexError("Client is configured as read-only")
            
        try:
            # Combine title and content for better search
            text = f"{title}\n\n{content}"
            
            doc = {
                "id": document_id,
                "source": source,
                "chunk_index": 0,
                "num_tokens": len(text.split()),
                "content": content,
                "text": text,
            }
            
            self.documents.upsert(doc)
            logger.debug(f"Added document {document_id} (source: {source}) to Typesense")
            return True
        except Exception as e:
            logger.error(f"Failed to add document {document_id}: {e}")
            raise TypesenseIndexError(f"Failed to add document: {e}")

    def document_exists(self, document_id: str) -> bool:
        """Check if a document exists in the collection.
        
        Args:
            document_id: Document identifier to check
            
        Returns:
            True if document exists, False otherwise
        """
        if not self.is_available:
            return False
            
        try:
            # Use search to check if document exists (more reliable than retrieve)
            result = self.documents.search({  # type: ignore
                "q": "*",
                "query_by": "text",
                "filter_by": f"id:={document_id}",
                "per_page": 1,
            })
            found = result.get("found", 0) > 0
            logger.debug(f"Document {document_id} exists: {found}")
            return found
        except Exception as e:
            logger.warning(f"Error checking document existence: {e}")
            return False

    def _get_allowed_sources_filter_config(self) -> dict[str, str]:
        """Get filter configuration for allowed sources."""
        source_settings = {}
        if self.allowed_sources:
            source_filters = [f"source:={source}" for source in self.allowed_sources]
            source_settings["filter_by"] = " || ".join(source_filters)
        return source_settings

    def _typesense_multi_search(self, query: str, keywords: list[str]) -> dict[str, Any]:
        """Perform multi-search combining vector and text search."""
        if not self.is_available:
            raise TypesenseIndexError("Typesense client not available")
            
        common_search_params = {
            "collection": self.collection_name,
            "group_by": "source",
            "exclude_fields": "embedding",
            "per_page": 10,
            **HIGHLIGHT_SETTINGS,
            **self._get_allowed_sources_filter_config(),
        }
        vector_search_settings = {
            "q": query,
            "query_by": "embedding,text",
            "sort_by": "_text_match:desc,_vector_distance:asc",
        }
        kw_query = " ".join([f'"{x}"' for x in keywords])
        text_search_settings = {
            "q": kw_query,
            "query_by": "text",
            "sort_by": "_text_match:desc",
        }
        multisearch_settings = {
            "searches": [vector_search_settings, text_search_settings]
        }
        return self.client.multi_search.perform(  # type: ignore
            multisearch_settings, common_search_params  # type: ignore
        )

    def universal_search(self, query: str, keywords: list[str] | None = None) -> list[dict[str, Any]]:
        """Perform universal search combining vector and text search.
        
        Args:
            query: Natural language search query
            keywords: Optional list of keywords for text search
            
        Returns:
            List of search results with source, score, vector_distance, and text
            
        Raises:
            TypesenseIndexError: If search fails
        """
        if keywords is None:
            keywords = []
            
        if not self.is_available:
            raise TypesenseIndexError("Typesense client not available")
            
        try:
            result = self._typesense_multi_search(query, keywords)
            merged_results = merge_typesense_results(result, query, keywords)
            merged_results = sorted(merged_results, key=lambda x: x["vector_distance"])
            return merged_results
        except Exception as e:
            raise TypesenseIndexError(
                "Error performing universal search. Please check your query and keywords."
            ) from e

    def universal_search_with_full_text(self, query: str, keywords: list[str] | None = None) -> list[dict[str, Any]]:
        """Perform universal search combining vector and text search, returning full text instead of snippets.
        
        Args:
            query: Natural language search query
            keywords: Optional list of keywords for text search
            
        Returns:
            List of search results with source, score, vector_distance, and full text content
            
        Raises:
            TypesenseIndexError: If search fails
        """
        if keywords is None:
            keywords = []
            
        if not self.is_available:
            raise TypesenseIndexError("Typesense client not available")
            
        try:
            result = self._typesense_multi_search(query, keywords)
            merged_results = merge_typesense_results_with_full_text(result, query, keywords)
            merged_results = sorted(merged_results, key=lambda x: x["vector_distance"])
            return merged_results
        except Exception as e:
            raise TypesenseIndexError(
                "Error performing universal search. Please check your query and keywords."
            ) from e


def merge_typesense_results(
    result: dict[str, Any], query: str, keywords: list[str]
) -> list[dict[str, Any]]:
    """Merge results from vector and text search."""
    merged_results = []
    for res in result.get("results", []):
        for grouped_hit in res.get("grouped_hits", []):
            hits = grouped_hit.get("hits", [])
            for hit in hits:
                source = hit["document"]["source"]
                snippet = extract_snippet_from_typesense_result(hit, query, keywords)
                if any(
                    r["source"] == source and r["text"] == snippet
                    for r in merged_results
                ):
                    continue
                res_dict = {
                    "source": source,
                    "score": hit["text_match"],
                    "vector_distance": hit.get("vector_distance", 2.0),
                    "text": snippet,
                }
                merged_results.append(res_dict)
    return merged_results


def merge_typesense_results_with_full_text(
    result: dict[str, Any], query: str, keywords: list[str]
) -> list[dict[str, Any]]:
    """Merge results from vector and text search, returning full text instead of snippets."""
    merged_results = []
    for res in result.get("results", []):
        for grouped_hit in res.get("grouped_hits", []):
            hits = grouped_hit.get("hits", [])
            for hit in hits:
                document = hit["document"]
                source = document["source"]
                # Get full text from document - prefer "text" field, fallback to "content"
                full_text = document.get("text") or document.get("content", "")
                if any(
                    r["source"] == source and r["text"] == full_text
                    for r in merged_results
                ):
                    continue
                res_dict = {
                    "source": source,
                    "score": hit["text_match"],
                    "vector_distance": hit.get("vector_distance", 2.0),
                    "text": full_text,
                }
                merged_results.append(res_dict)
    return merged_results


def extract_snippet_from_typesense_result(
    hit: dict[str, Any], query: str, keywords: list[str]
) -> str:
    """Extract a contextual snippet from search hit."""
    document = hit["document"]

    # Check if Typesense provided highlights
    highlights: list[dict[str, Any]] = hit.get("highlights", [])
    if highlights:
        for highlight in highlights:
            if highlight.get("field") == "text":
                highlighted_snippets: list[str] = highlight.get("snippets", [])
                if highlighted_snippets:
                    if len(highlighted_snippets) > 1:
                        combined_snippet = " ... ".join(highlighted_snippets[:2])
                        return substring_word_trim(combined_snippet, end=400)
                    else:
                        snippet = highlighted_snippets[0]
                        return substring_word_trim(snippet, end=300)

    # Fallback: manual snippet extraction
    text: str = document["text"]
    all_terms = [query.lower()] + [kw.lower() for kw in keywords]

    snippet_start = find_best_snippet_position(text, all_terms)
    snippet_length = 300
    snippet_start = max(0, snippet_start - 75)
    snippet = substring_word_trim(
        text,
        start=snippet_start,
        end=snippet_start + snippet_length,
    )
    snippet = highlight_terms(snippet, all_terms)
    return snippet


def find_best_snippet_position(
    text: str, terms: list[str], window_size: int = 200
) -> int:
    """Find the best position to start snippet extraction based on term matches."""
    text_lower = text.lower()
    positions = []

    for term in terms:
        if not term:
            continue
        start = 0
        while True:
            idx = text_lower.find(term, start)
            if idx == -1:
                break
            positions.append(idx)
            start = idx + 1

    if not positions:
        return 0

    positions.sort()
    best_count = 0
    best_start = positions[0]

    left = 0
    for right in range(len(positions)):
        while positions[right] - positions[left] > window_size:
            left += 1
        count = right - left + 1
        if count > best_count:
            best_count = count
            best_start = positions[left]

    return best_start


def highlight_terms(snippet: str, terms: list[str]) -> str:
    """Add highlighting to search terms in snippet."""
    for term in terms:
        if len(term) > 2:
            pattern = re.compile(re.escape(term), re.IGNORECASE)
            snippet = pattern.sub(lambda m: f"<mark>{m.group()}</mark>", snippet)
    return snippet


def substring_word_trim(
    text: str,
    start: int = 0,
    end: int | None = None,
    ellipsis: bool = True,
    max_trim: int = 30,
) -> str:
    """Extract substring and trim to word boundaries."""
    if end is None:
        end = len(text)
    out = text[start:end]
    if start > 0:
        out = left_word_trim(out, ellipsis=ellipsis, max_trim=max_trim)
    if end < len(text):
        out = right_word_trim(out, ellipsis=ellipsis, max_trim=max_trim)
    return out


WORD_SEPARATORS = r"[ \t\n,;.!?:]"


def left_word_trim(
    text: str,
    ellipsis: bool = True,
    max_trim: int = 30,
) -> str:
    """Trim text from left to word boundary."""
    pos = left_find_pattern(WORD_SEPARATORS, text, max_trim)
    if pos == -1:
        return text
    text = text[pos + 1:]
    if ellipsis:
        text = "..." + text
    return text


def right_word_trim(
    text: str,
    ellipsis: bool = True,
    max_trim: int = 30,
) -> str:
    """Trim text from right to word boundary."""
    pos = right_find_pattern(WORD_SEPARATORS, text, max_trim)
    if pos == -1:
        return text
    text = text[:pos]
    if ellipsis:
        text += "..."
    return text


def left_find_pattern(pattern: str, s: str, limit: int | None = None) -> int:
    """Search for first occurrence of pattern in first limit characters."""
    if limit is None:
        limit = len(s)
    head = s[:limit]
    match = re.search(pattern, head)
    if match:
        return match.start()
    return -1


def right_find_pattern(pattern: str, s: str, limit: int | None = None) -> int:
    """Search for last occurrence of pattern in last limit characters."""
    if limit is None:
        limit = len(s)
    tail = s[-limit:][::-1]
    match = re.search(pattern, tail)
    if match:
        return len(s) - limit + (limit - match.start() - 1)
    return -1

