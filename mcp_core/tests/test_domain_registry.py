"""Tests for DomainConfigRegistry."""

import pytest
from mcp_core import DomainConfig, DomainConfigRegistry, ToolSet


class TestDomainConfigRegistry:
    """Test domain configuration registry functionality."""

    def test_empty_registry(self):
        """Test that a new registry is empty."""
        registry = DomainConfigRegistry()
        assert len(registry) == 0
        assert registry.get_all_domains() == []
        assert registry.get_all_paths() == []

    def test_register_single_domain(self):
        """Test registering a single domain."""
        registry = DomainConfigRegistry()
        
        config = DomainConfig(
            http_mount_path="/test-domain",
            title="Test Domain",
            description="Test domain description",
            domain="test_domain",
            version="0.0.1",
            server_name="test-domain-server",
            extra_tools=[],
        )
        
        registry.register(config)
        
        assert len(registry) == 1
        assert "test_domain" in registry
        assert registry.get_by_domain("test_domain") == config
        assert registry.get_by_path("/test-domain") == config

    def test_register_multiple_domains(self):
        """Test registering multiple domains."""
        registry = DomainConfigRegistry()
        
        config1 = DomainConfig(
            http_mount_path="/domain1",
            title="Domain 1",
            description="First domain",
            domain="domain1",
            version="0.0.1",
            server_name="domain1-server",
            extra_tools=[],
        )
        
        config2 = DomainConfig(
            http_mount_path="/domain2",
            title="Domain 2",
            description="Second domain",
            domain="domain2",
            version="0.0.2",
            server_name="domain2-server",
            extra_tools=[],
        )
        
        registry.register(config1)
        registry.register(config2)
        
        assert len(registry) == 2
        assert "domain1" in registry
        assert "domain2" in registry
        
        all_domains = registry.get_all_domains()
        assert len(all_domains) == 2
        assert config1 in all_domains
        assert config2 in all_domains
        
        all_paths = registry.get_all_paths()
        assert len(all_paths) == 2
        assert "/domain1" in all_paths
        assert "/domain2" in all_paths

    def test_duplicate_domain_raises_error(self):
        """Test that registering duplicate domain identifier raises error."""
        registry = DomainConfigRegistry()
        
        config1 = DomainConfig(
            http_mount_path="/domain1",
            title="Domain 1",
            description="First domain",
            domain="test_domain",
            version="0.0.1",
            server_name="domain1-server",
            extra_tools=[],
        )
        
        config2 = DomainConfig(
            http_mount_path="/domain2",
            title="Domain 2",
            description="Second domain",
            domain="test_domain",  # Same domain identifier
            version="0.0.1",
            server_name="domain2-server",
            extra_tools=[],
        )
        
        registry.register(config1)
        
        with pytest.raises(ValueError, match="Domain 'test_domain' is already registered"):
            registry.register(config2)

    def test_duplicate_path_raises_error(self):
        """Test that registering duplicate HTTP mount path raises error."""
        registry = DomainConfigRegistry()
        
        config1 = DomainConfig(
            http_mount_path="/test-path",
            title="Domain 1",
            description="First domain",
            domain="domain1",
            version="0.0.1",
            server_name="domain1-server",
            extra_tools=[],
        )
        
        config2 = DomainConfig(
            http_mount_path="/test-path",  # Same path
            title="Domain 2",
            description="Second domain",
            domain="domain2",
            version="0.0.1",
            server_name="domain2-server",
            extra_tools=[],
        )
        
        registry.register(config1)
        
        with pytest.raises(ValueError, match="HTTP mount path '/test-path' is already used"):
            registry.register(config2)

    def test_get_nonexistent_domain_returns_none(self):
        """Test that getting non-existent domain returns None."""
        registry = DomainConfigRegistry()
        
        assert registry.get_by_domain("nonexistent") is None
        assert registry.get_by_path("/nonexistent") is None

    def test_domain_with_tools(self):
        """Test registering domain with toolsets."""
        registry = DomainConfigRegistry()
        
        toolsets = [
            ToolSet(path="mcp_tools_library.zendesk", namespace="zendesk"),
            ToolSet(path="mcp_tools_library.stripe"),
        ]
        
        config = DomainConfig(
            http_mount_path="/retail",
            title="Retail Domain",
            description="Retail operations",
            domain="retail",
            version="1.0.0",
            server_name="retail-server",
            extra_tools=toolsets,
            policy="Retail policy",
            data_generation_rules="Generation rules",
        )
        
        registry.register(config)
        
        retrieved = registry.get_by_domain("retail")
        assert retrieved is not None
        assert len(retrieved.extra_tools) == 2
        assert retrieved.policy == "Retail policy"
        assert retrieved.data_generation_rules == "Generation rules"

