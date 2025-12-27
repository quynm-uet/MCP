"""Tests for Typesense registry with testcontainers."""

import logging
import pytest

from mcp_core.search.typesense_registry import (
    clear_registry,
    get_typesense_for_domain,
    initialize_typesense_for_domain,
)

# Configure logging for tests
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)


@pytest.fixture(autouse=True)
def clear_registry_before_test():
    """Clear registry before each test."""
    clear_registry()
    yield
    clear_registry()


class TestTypesenseRegistry:
    """Test Typesense registry functionality."""

    def test_initialize_typesense_for_domain(self, typesense_container):
        """Test initializing Typesense for a domain."""
        logger.info(f"Test: initializing Typesense with container config: {typesense_container}")
        snippets = [
            "Return Policy: All items can be returned within 30 days.",
            "Shipping: Standard shipping takes 3-5 business days.",
        ]
        
        logger.info(
            f"Calling initialize_typesense_for_domain with "
            f"host={typesense_container['host']}, port={typesense_container['port']}"
        )
        client = initialize_typesense_for_domain(
            domain="test_domain",
            snippets=snippets,
            host=typesense_container["host"],
            port=typesense_container["port"],
            timeout=30.0,  # Increased timeout for collection creation with embeddings
            api_key="xyz",
        )
        
        logger.info(f"Client initialized: {client is not None}, is_available={client.is_available if client else None}")
        assert client is not None
        assert client.is_available
        
        # Verify collection was created
        doc_count = client.get_document_count()
        assert doc_count == len(snippets), f"Expected {len(snippets)} documents, got {doc_count}"

    def test_collection_name_generation(self, typesense_container):
        """Test that collection names are deterministic based on snippets."""
        snippets1 = [
            "Return Policy: All items can be returned within 30 days.",
            "Shipping: Standard shipping takes 3-5 business days.",
        ]
        
        snippets2 = [
            "Return Policy: All items can be returned within 30 days.",
            "Shipping: Standard shipping takes 3-5 business days.",
        ]
        
        # Initialize with same snippets
        client1 = initialize_typesense_for_domain(
            domain="test_domain_1",
            snippets=snippets1,
            host=typesense_container["host"],
            port=typesense_container["port"],
            timeout=30.0,  # Increased timeout for collection creation with embeddings
            api_key="xyz",
        )
        
        clear_registry()
        
        client2 = initialize_typesense_for_domain(
            domain="test_domain_1",
            snippets=snippets2,
            host=typesense_container["host"],
            port=typesense_container["port"],
            timeout=30.0,  # Increased timeout for collection creation with embeddings
            api_key="xyz",
        )
        
        # Collection names should be the same
        assert client1.collection_name == client2.collection_name

    def test_different_domains_get_different_collections(self, typesense_container):
        """Test that different domains get different collections."""
        snippets = [
            "Return Policy: All items can be returned within 30 days.",
            "Shipping: Standard shipping takes 3-5 business days.",
        ]
        
        client1 = initialize_typesense_for_domain(
            domain="domain_a",
            snippets=snippets,
            host=typesense_container["host"],
            port=typesense_container["port"],
            timeout=30.0,  # Increased timeout for collection creation with embeddings
            api_key="xyz",
        )
        
        client2 = initialize_typesense_for_domain(
            domain="domain_b",
            snippets=snippets,
            host=typesense_container["host"],
            port=typesense_container["port"],
            timeout=30.0,  # Increased timeout for collection creation with embeddings
            api_key="xyz",
        )
        
        # Collection names should be different (different domain prefix)
        assert client1.collection_name != client2.collection_name
        assert client1.collection_name.startswith("domain_a_")
        assert client2.collection_name.startswith("domain_b_")

    def test_get_typesense_for_domain(self, typesense_container):
        """Test retrieving Typesense client for a domain."""
        snippets = [
            "Return Policy: All items can be returned within 30 days.",
        ]
        
        # Initialize
        initialize_typesense_for_domain(
            domain="test_domain",
            snippets=snippets,
            host=typesense_container["host"],
            port=typesense_container["port"],
            timeout=30.0,  # Increased timeout for collection creation with embeddings
            api_key="xyz",
        )
        
        # Retrieve
        client = get_typesense_for_domain("test_domain")
        assert client is not None
        assert client.is_available

    def test_get_typesense_for_nonexistent_domain(self):
        """Test retrieving client for non-existent domain returns None."""
        client = get_typesense_for_domain("nonexistent_domain")
        assert client is None

    def test_empty_snippets_skips_initialization(self, typesense_container):
        """Test that empty snippets list skips initialization."""
        client = initialize_typesense_for_domain(
            domain="test_domain",
            snippets=[],
            host=typesense_container["host"],
            port=typesense_container["port"],
            timeout=30.0,  # Increased timeout for collection creation with embeddings
            api_key="xyz",
        )
        
        assert client is None
        
        # Should not be registered
        retrieved = get_typesense_for_domain("test_domain")
        assert retrieved is None

    def test_snippets_reload_on_second_init(self, typesense_container):
        """Test that reinitializing with same snippets doesn't duplicate data."""
        snippets = [
            "Return Policy: All items can be returned within 30 days.",
            "Shipping: Standard shipping takes 3-5 business days.",
        ]
        
        # First initialization
        client1 = initialize_typesense_for_domain(
            domain="test_domain",
            snippets=snippets,
            host=typesense_container["host"],
            port=typesense_container["port"],
            timeout=30.0,  # Increased timeout for collection creation with embeddings
            api_key="xyz",
        )
        
        doc_count1 = client1.get_document_count()
        assert doc_count1 == len(snippets)
        
        # Clear registry but keep collection
        clear_registry()
        
        # Second initialization with same snippets
        client2 = initialize_typesense_for_domain(
            domain="test_domain",
            snippets=snippets,
            host=typesense_container["host"],
            port=typesense_container["port"],
            timeout=30.0,  # Increased timeout for collection creation with embeddings
            api_key="xyz",
        )
        
        # Should detect existing documents and not duplicate
        doc_count2 = client2.get_document_count()
        assert doc_count2 == len(snippets), "Should not duplicate documents"
        assert doc_count1 == doc_count2

    def test_search_functionality(self, typesense_container):
        """Test that search works after initialization."""
        snippets = [
            "Return Policy: All items can be returned within 30 days of purchase with proof of receipt.",
            "Shipping: Standard shipping takes 3-5 business days. Express shipping delivers in 1-2 business days.",
        ]
        
        client = initialize_typesense_for_domain(
            domain="test_domain",
            snippets=snippets,
            host=typesense_container["host"],
            port=typesense_container["port"],
            timeout=30.0,  # Increased timeout for collection creation with embeddings
            api_key="xyz",
        )
        
        # Perform search
        results = client.universal_search("return policy", keywords=[])
        
        assert len(results) > 0
        # Check that results contain relevant content
        result_texts = [r.get("text", "") for r in results]
        assert any("return" in text.lower() for text in result_texts)

    def test_universal_search_with_full_text_returns_complete_documents(self, typesense_container):
        """Test that universal_search_with_full_text returns full text, not snippets."""
        # Create a long document that would be truncated if snippets were used
        long_document = (
            "## ORDER MODIFICATIONS\n\n"
            "### Order Cancellation\n\n"
            "**Cancellation eligibility by status:**\n"
            "- `pending_payment` or `processing`: Eligible, full refund, no fees\n"
            "- `shipped`, `installation_scheduled`, `delivered`, `cancelled`: NOT eligible\n\n"
            "**For ineligible statuses:**\n"
            "- `shipped`: Order cannot be cancelled once shipped.\n"
            "- `installation_scheduled`: Cancellation requires contacting installation team.\n"
            "- `delivered`: Order has been delivered. Use return process instead.\n"
            "- `cancelled`: Order is already cancelled.\n\n"
            "**Cancellation process:**\n"
            "1. Log into your account\n"
            "2. Navigate to Orders section\n"
            "3. Select the order you wish to cancel\n"
            "4. Click 'Cancel Order' button\n"
            "5. Confirm cancellation\n\n"
            "**Refund timeline:**\n"
            "- Refunds are processed within 5-7 business days\n"
            "- Payment method refunded: Original payment method"
        )
        
        snippets = [
            long_document,
            "Shipping: Standard shipping takes 3-5 business days.",
        ]
        
        client = initialize_typesense_for_domain(
            domain="test_domain_full_text",
            snippets=snippets,
            host=typesense_container["host"],
            port=typesense_container["port"],
            timeout=30.0,  # Increased timeout for collection creation with embeddings
            api_key="xyz",
        )
        
        # Perform search with full text method
        results = client.universal_search_with_full_text("order cancellation", keywords=[])
        
        assert len(results) > 0
        
        # Get the first result
        first_result = results[0]
        result_text = first_result.get("text", "")
        
        # Verify it contains the full document, not just a snippet
        assert "ORDER MODIFICATIONS" in result_text
        assert "Order Cancellation" in result_text
        assert "Cancellation eligibility by status" in result_text
        assert "pending_payment" in result_text
        assert "processing" in result_text
        assert "shipped" in result_text
        assert "installation_scheduled" in result_text
        assert "Cancellation process" in result_text
        assert "Refund timeline" in result_text
        assert "5-7 business days" in result_text
        
        # Verify the text is NOT truncated (should be much longer than 300-400 chars)
        assert len(result_text) > 500, f"Expected full text (>500 chars), got {len(result_text)} chars"
        
        # Compare with regular universal_search to verify difference
        snippet_results = client.universal_search("order cancellation", keywords=[])
        if snippet_results:
            snippet_text = snippet_results[0].get("text", "")
            # Full text should be longer than snippet (or equal if document is short)
            assert len(result_text) >= len(snippet_text), (
                f"Full text ({len(result_text)} chars) should be >= snippet ({len(snippet_text)} chars)"
            )

