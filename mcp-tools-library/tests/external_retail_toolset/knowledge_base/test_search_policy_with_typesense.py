"""Tests for search_policy tool with Typesense integration."""

import os
import pytest

from mcp_core import InMemoryDatabase
from mcp_core.search.typesense_registry import (
    clear_registry,
    initialize_typesense_for_domain,
)

from mcp_tools_library.external_retail_toolset.knowledge_base.tools.search_policy import (
    SearchPolicyInput,
    SearchPolicyTool,
)


@pytest.fixture(autouse=True)
def setup_typesense(typesense_container):
    """Initialize Typesense for test domain before each test."""
    snippets = [
        "Return Policy: All items can be returned within 30 days of purchase with proof of receipt. Electronics have a 14-day return window.",
        "Shipping: Standard shipping takes 3-5 business days. Express shipping delivers in 1-2 business days. Free shipping on orders over $50.",
        "Warranty: All products come with a manufacturer's warranty. Electronics have a 1-year warranty covering defects in materials and workmanship.",
    ]
    
    # Set environment variables for Typesense connection
    os.environ["TYPESENSE_HOST"] = typesense_container["host"]
    os.environ["TYPESENSE_PORT"] = str(typesense_container["port"])
    
    # Initialize Typesense for domain
    initialize_typesense_for_domain(
        domain="external_retail_v3",
        snippets=snippets,
        host=typesense_container["host"],
        port=typesense_container["port"],
        timeout=30.0,  # Increased timeout for collection creation with embeddings
        api_key="xyz",
    )
    
    yield
    
    # Cleanup
    clear_registry()
    if "TYPESENSE_HOST" in os.environ:
        del os.environ["TYPESENSE_HOST"]
    if "TYPESENSE_PORT" in os.environ:
        del os.environ["TYPESENSE_PORT"]


@pytest.fixture
def test_db():
    """Create a test database with domain set."""
    db = InMemoryDatabase.__new__(InMemoryDatabase)
    db._stem_to_model_cls = {}
    db._model_cls_to_stem = {}
    db._store = {}
    db.domain = "external_retail_v3"
    db.domain_version = "0.0.1"
    db.created_at_epoch_seconds = 0.0
    db.data_dir = ""
    db._additional_sources = {}
    return db


@pytest.fixture
def search_tool():
    """Create an instance of SearchPolicyTool."""
    return SearchPolicyTool()


class TestSearchPolicyWithTypesense:
    """Test search_policy tool with Typesense integration."""

    @pytest.mark.anyio
    async def test_search_success(self, search_tool, test_db):
        """Test successfully searching with Typesense."""
        # Arrange
        request = SearchPolicyInput(
            query="how to return a product",
            max_results=3,
        )
        
        # Act
        result = await search_tool.run(test_db, request)
        
        # Assert
        assert result.snippets is not None
        assert len(result.snippets) > 0
        assert len(result.snippets) <= 3
        
        # Check that results contain relevant content
        result_texts = [s.get("text", "") for s in result.snippets]
        assert any("return" in text.lower() for text in result_texts)

    @pytest.mark.anyio
    async def test_search_max_results_limit(self, search_tool, test_db):
        """Test that max_results parameter limits the number of results."""
        # Arrange
        request = SearchPolicyInput(
            query="shipping",
            max_results=1,
        )
        
        # Act
        result = await search_tool.run(test_db, request)
        
        # Assert
        assert len(result.snippets) <= 1

    @pytest.mark.anyio
    async def test_search_default_max_results(self, search_tool, test_db):
        """Test that default max_results is used when not specified."""
        # Arrange
        request = SearchPolicyInput(query="warranty")
        
        # Act
        result = await search_tool.run(test_db, request)
        
        # Assert
        assert len(result.snippets) <= 3  # Default is 3

    @pytest.mark.anyio
    async def test_search_max_results_validation(self, search_tool, test_db):
        """Test that max_results is clamped to valid range."""
        # Arrange - test with value > 10
        request = SearchPolicyInput(
            query="return",
            max_results=15,  # Should be clamped to 10
        )
        
        # Act
        result = await search_tool.run(test_db, request)
        
        # Assert
        assert len(result.snippets) <= 10

    @pytest.mark.anyio
    async def test_search_without_typesense_fails(self, search_tool):
        """Test that search fails when Typesense is not available for domain."""
        # Arrange - database without domain or with domain that has no Typesense
        db_no_domain = InMemoryDatabase.__new__(InMemoryDatabase)
        db_no_domain._stem_to_model_cls = {}
        db_no_domain._model_cls_to_stem = {}
        db_no_domain._store = {}
        db_no_domain.domain = None  # No domain
        db_no_domain.domain_version = None
        db_no_domain.created_at_epoch_seconds = 0.0
        db_no_domain.data_dir = ""
        db_no_domain._additional_sources = {}
        
        request = SearchPolicyInput(query="test")
        
        # Act & Assert
        with pytest.raises(search_tool.ExecutionError) as exc_info:
            await search_tool.run(db_no_domain, request)
        
        assert "not available" in str(exc_info.value).lower()

    @pytest.mark.anyio
    async def test_search_different_domains(self, typesense_container):
        """Test that different domains use different Typesense collections."""
        # Setup second domain
        snippets_domain2 = [
            "Internal Policy: All employees must follow company guidelines.",
        ]
        
        initialize_typesense_for_domain(
            domain="internal_retail_v1",
            snippets=snippets_domain2,
            host=typesense_container["host"],
            port=typesense_container["port"],
            timeout=30.0,  # Increased timeout for collection creation with embeddings
            api_key="xyz",
        )
        
        # Create databases for both domains
        db1 = InMemoryDatabase.__new__(InMemoryDatabase)
        db1.domain = "external_retail_v3"
        db1._stem_to_model_cls = {}
        db1._model_cls_to_stem = {}
        db1._store = {}
        
        db2 = InMemoryDatabase.__new__(InMemoryDatabase)
        db2.domain = "internal_retail_v1"
        db2._stem_to_model_cls = {}
        db2._model_cls_to_stem = {}
        db2._store = {}
        
        tool = SearchPolicyTool()
        
        # Search in domain 1
        result1 = await tool.run(
            db1,
            SearchPolicyInput(query="return policy", max_results=3)
        )
        
        # Search in domain 2
        result2 = await tool.run(
            db2,
            SearchPolicyInput(query="company guidelines", max_results=3)
        )
        
        # Both should work but return different results
        assert len(result1.snippets) > 0
        assert len(result2.snippets) > 0
        
        # Results should be domain-specific
        texts1 = [s.get("text", "") for s in result1.snippets]
        texts2 = [s.get("text", "") for s in result2.snippets]
        
        # Domain 1 should have return policy content
        assert any("return" in text.lower() for text in texts1)
        
        # Domain 2 should have internal policy content
        assert any("employee" in text.lower() or "company" in text.lower() for text in texts2)

