import pytest
from mcp_tools_library.internal_retail.servicenow.tools.search_kb import SearchKb


@pytest.fixture
def tested_tool():
    return SearchKb()


@pytest.mark.anyio
class TestSearchKb:

    async def test_search_kb_by_query(self, tested_tool, real_db):
        """Should search knowledge base articles by query."""
        request = {
            "query": "VPN connection"
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert "articles" in result
        assert isinstance(result["articles"], list)
        assert len(result["articles"]) >= 1
        
        # Check article structure
        article = result["articles"][0]
        assert "sys_id" in article
        assert "number" in article
        assert "short_description" in article
        assert "snippet" in article

    async def test_search_kb_relevance(self, tested_tool, real_db):
        """Should return relevant articles for VPN query."""
        request = {
            "query": "VPN"
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert len(result["articles"]) >= 1
        # Check that returned articles contain VPN-related content
        article = result["articles"][0]
        assert "VPN" in article["short_description"] or "VPN" in article["snippet"]

    async def test_search_kb_with_category_filter(self, tested_tool, real_db):
        """Should filter articles by category."""
        request = {
            "query": "connection",
            "category": "network/vpn"
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert "articles" in result
        for article in result["articles"]:
            assert article["kb_category"] == "network/vpn"

    async def test_search_kb_with_knowledge_base_filter(self, tested_tool, real_db):
        """Should filter articles by knowledge base."""
        request = {
            "query": "VPN",
            "knowledge_base": "kb_base_001"
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert "articles" in result
        for article in result["articles"]:
            assert article["knowledge_base"] == "kb_base_001"

    async def test_search_kb_with_limit(self, tested_tool, real_db):
        """Should respect limit parameter."""
        request = {
            "query": "connection",
            "limit": 2
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert "articles" in result
        assert len(result["articles"]) <= 2

    async def test_search_kb_default_limit(self, tested_tool, real_db):
        """Should apply default limit of 5."""
        request = {
            "query": "troubleshooting"
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert "articles" in result
        assert len(result["articles"]) <= 5

    async def test_search_kb_no_results(self, tested_tool, real_db):
        """Should return empty array when no articles match."""
        request = {
            "query": "nonexistent_query_xyz123"
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert "articles" in result
        assert len(result["articles"]) == 0

    async def test_search_kb_snippet_generation(self, tested_tool, real_db):
        """Should generate snippet from article text."""
        request = {
            "query": "VPN"
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        if len(result["articles"]) > 0:
            article = result["articles"][0]
            assert "snippet" in article
            assert isinstance(article["snippet"], str)
            assert len(article["snippet"]) > 0