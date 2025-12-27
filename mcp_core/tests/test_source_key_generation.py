"""Tests for source key generation from module paths."""

import pytest

from mcp_core.server_factory import _generate_source_key_from_path


class TestSourceKeyGeneration:
    """Test source key generation for database model prefixes."""
    
    def test_simple_module_path(self):
        """Test generating source key from simple module path."""
        result = _generate_source_key_from_path("mcp_tools_library.zendesk")
        assert result == "zendesk"
    
    def test_nested_module_path(self):
        """Test generating source key from nested module path."""
        result = _generate_source_key_from_path("mcp_tools_library.external_retail_toolset.stripe")
        assert result == "external_retail_toolset_stripe"
    
    def test_deep_nested_module_path(self):
        """Test generating source key from deeply nested module path."""
        result = _generate_source_key_from_path("mcp_tools_library.external_retail_toolset.oms.models")
        assert result == "external_retail_toolset_oms_models"
    
    def test_without_mcp_prefix(self):
        """Test module path without mcp_tools_library prefix."""
        result = _generate_source_key_from_path("some_other_library.tools")
        assert result == "some_other_library_tools"
    
    def test_single_component_path(self):
        """Test single component path."""
        result = _generate_source_key_from_path("mytools")
        assert result == "mytools"
    
    def test_consistent_generation(self):
        """Test that same path always generates same key."""
        path = "mcp_tools_library.external_retail_toolset.stripe"
        result1 = _generate_source_key_from_path(path)
        result2 = _generate_source_key_from_path(path)
        assert result1 == result2
        assert result1 == "external_retail_toolset_stripe"
    
    def test_different_paths_different_keys(self):
        """Test that different paths generate different keys."""
        key1 = _generate_source_key_from_path("mcp_tools_library.zendesk")
        key2 = _generate_source_key_from_path("mcp_tools_library.stripe")
        assert key1 != key2
        assert key1 == "zendesk"
        assert key2 == "stripe"

