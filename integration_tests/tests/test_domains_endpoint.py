import pytest

class TestDomainsEndpoint:
    """Integration tests for /v1/agentic-rlgym/domains endpoint."""

    @pytest.mark.anyio
    async def test_domains_returns_list(self, async_client):
        """Should return list of domains in correct format."""
        response = await async_client.get("/v1/agentic-rlgym/domains")
        assert response.status_code == 200

        data = response.json()
        assert "items" in data, "Missing 'items' field"
        assert isinstance(data["items"], list), "'items' must be a list"

        for item in data["items"]:
            assert isinstance(item, dict), "Each item must be a dict"
            assert "domain" in item, "Missing 'domain' field"
            assert isinstance(item["domain"], str), "'domain' must be a string"
            assert "title" in item, "Missing 'title' field"
            assert isinstance(item["title"], str), "'title' must be a string"
            assert "base_url" in item, "Missing 'base_url' field"
            assert isinstance(item["base_url"], str), "'base_url' must be a string"

    @pytest.mark.anyio
    async def test_domains_not_empty(self, async_client):
        """Domain registry must contain at least one domain."""
        response = await async_client.get("/v1/agentic-rlgym/domains")
        assert response.status_code == 200

        data = response.json()
        assert len(data["items"]) > 0, "Expected at least one domain"

    @pytest.mark.anyio
    async def test_domains_sorted(self, async_client):
        """Ensure returned domains are sorted alphabetically."""
        response = await async_client.get("/v1/agentic-rlgym/domains")
        assert response.status_code == 200

        data = response.json()
        domains = [item["domain"] for item in data["items"]]

        assert domains == sorted(domains), "Domain list must be sorted alphabetically"

    @pytest.mark.anyio
    async def test_domains_unique(self, async_client):
        """Ensure returned domain names are unique."""
        response = await async_client.get("/v1/agentic-rlgym/domains")
        assert response.status_code == 200

        data = response.json()
        domains = [item["domain"] for item in data["items"]]

        assert len(domains) == len(set(domains)), "Domain list must not contain duplicates"

    @pytest.mark.anyio
    async def test_domains_base_url_format(self, async_client):
        """Ensure base_url is properly formatted."""
        response = await async_client.get("/v1/agentic-rlgym/domains")
        assert response.status_code == 200

        data = response.json()
        for item in data["items"]:
            base_url = item["base_url"]
            assert base_url.startswith(("http://", "https://")), f"base_url must start with http:// or https://, got: {base_url}"
            # base_url should contain the domain mount path
            assert "/" in base_url, f"base_url should contain a path, got: {base_url}"
