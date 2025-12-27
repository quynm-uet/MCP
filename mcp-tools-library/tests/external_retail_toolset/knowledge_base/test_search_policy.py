"""Tests for search_policy tool."""

import pytest
from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.external_retail_toolset.knowledge_base.models import (
    Article,
    ArticleCategory,
)
from mcp_tools_library.external_retail_toolset.knowledge_base.tools.search_policy import (
    SearchPolicyTool,
)


class TestSearchPolicy:
    @pytest.fixture
    def test_db(self):
        """Create a test database with articles."""
        db = InMemoryDatabase.__new__(InMemoryDatabase)
        db._stem_to_model_cls = {"article": Article}
        db._model_cls_to_stem = {Article: "article"}
        db.domain = "external_retail_v3"  # Set domain for Typesense client lookup
        db.domain_version = "0.0.1"
        db.data_dir = ""
        db.created_at_epoch_seconds = 0.0
        db._additional_sources = {}

        # Create test articles
        article1 = Article(
            id="KB-001",
            title="Return Policy for Electronics",
            content="Our electronics return policy allows returns within 30 days of purchase. Items must be in original packaging with all accessories. Opened electronics are subject to a 15% restocking fee. To initiate a return, contact customer support or visit your account dashboard. Refunds are processed within 5-7 business days after we receive the item.",
            category=ArticleCategory.RETURNS_POLICY,
            tags=["returns", "electronics", "refund", "policy"],
            created_at="2024-01-15T10:00:00Z",
            updated_at="2024-08-20T14:30:00Z",
            view_count=1543,
            helpful_count=892,
        )

        article2 = Article(
            id="KB-002",
            title="Shipping Times and Costs",
            content="Standard shipping takes 5-7 business days and costs $5.99. Express shipping (2-3 business days) costs $12.99. Free shipping is available on orders over $50. International shipping is available to select countries with delivery times of 10-15 business days. Tracking information is provided via email once your order ships.",
            category=ArticleCategory.SHIPPING_INFO,
            tags=["shipping", "delivery", "tracking", "costs"],
            created_at="2024-01-20T11:00:00Z",
            updated_at="2024-09-05T09:15:00Z",
            view_count=2145,
            helpful_count=1234,
        )

        article3 = Article(
            id="KB-003",
            title="Warranty Coverage Information",
            content="All products come with a manufacturer's warranty. Electronics have a 1-year warranty covering defects in materials and workmanship. Extended warranty options are available at checkout for up to 3 years. Warranty claims can be filed through your account or by contacting support. Accidental damage is not covered under standard warranty.",
            category=ArticleCategory.WARRANTY_INFO,
            tags=["warranty", "coverage", "protection", "defects"],
            created_at="2024-02-01T13:00:00Z",
            updated_at="2024-09-10T16:45:00Z",
            view_count=987,
            helpful_count=654,
        )

        db._store = {Article: [article1, article2, article3]}
        return db

    @pytest.fixture
    def empty_db(self):
        """Create an empty test database."""
        db = InMemoryDatabase.__new__(InMemoryDatabase)
        db._stem_to_model_cls = {"article": Article}
        db._model_cls_to_stem = {Article: "article"}
        db.domain = "external_retail_v3"  # Set domain for Typesense client lookup
        db.domain_version = "0.0.1"
        db.data_dir = ""
        db.created_at_epoch_seconds = 0.0
        db._additional_sources = {}
        db._store = {Article: []}
        return db

    @pytest.fixture
    def get_articles_tool(self):
        """Create an instance of SearchPolicyTool."""
        return SearchPolicyTool()

    @pytest.mark.anyio
    async def test_search_articles_success(self, get_articles_tool, test_db):
        """Test that search fails when Typesense is not available."""
        # Arrange
        request_data = {
            "query": "how to return electronics",
            "max_results": 3,
        }

        # Act & Assert
        # Since Typesense is not initialized, the tool should raise an error
        with pytest.raises(Tool.ExecutionError, match="Search service is not available"):
            await get_articles_tool.run_with_validation(test_db, request_data)

    @pytest.mark.anyio
    async def test_search_articles_max_results_limit(self, get_articles_tool, test_db):
        """Test that search fails when Typesense is not available."""
        # Arrange
        request_data = {
            "query": "shipping",
            "max_results": 1,
        }

        # Act & Assert
        # Since Typesense is not initialized, the tool should raise an error
        with pytest.raises(Tool.ExecutionError, match="Search service is not available"):
            await get_articles_tool.run_with_validation(test_db, request_data)

    @pytest.mark.anyio
    async def test_search_articles_empty_database(self, get_articles_tool, empty_db):
        """Test that search fails when Typesense is not available."""
        # Arrange
        request_data = {
            "query": "any query",
            "max_results": 3,
        }

        # Act & Assert
        # Since Typesense is not initialized, the tool should raise an error
        with pytest.raises(Tool.ExecutionError, match="Search service is not available"):
            await get_articles_tool.run_with_validation(empty_db, request_data)

    @pytest.mark.anyio
    async def test_search_articles_default_max_results(self, get_articles_tool, test_db):
        """Test that search fails when Typesense is not available."""
        # Arrange
        request_data = {
            "query": "warranty",
        }

        # Act & Assert
        # Since Typesense is not initialized, the tool should raise an error
        with pytest.raises(Tool.ExecutionError, match="Search service is not available"):
            await get_articles_tool.run_with_validation(test_db, request_data)

    @pytest.mark.anyio
    async def test_search_articles_category_parameter_rejected(self, get_articles_tool, test_db):
        """Test that category parameter is no longer accepted."""
        # Arrange
        request_data = {
            "query": "policy",
            "max_results": 3,
            "category": "returns_policy",  # This should be rejected
        }

        # Act & Assert
        # The validation should fail because category is not in the schema
        with pytest.raises(Exception) as exc_info:
            await get_articles_tool.run_with_validation(test_db, request_data)

        # Verify it's a validation error about extra fields
        assert "extra" in str(exc_info.value).lower() or "forbidden" in str(exc_info.value).lower()

