"""Tests for ToolSet functionality with optional namespace."""

import os
import sys

import pytest

from mcp_core.toolset import ToolSet
from mcp_core.tool_registry import init_tool_registry, register_tool_set, get_tool_map
from mcp_core.db.database import InMemoryDatabase


class TestToolSetModel:
    """Test ToolSet model."""
    
    def test_toolset_with_namespace(self):
        """Test creating ToolSet with namespace."""
        toolset = ToolSet(path="mcp_tools_library.zendesk", namespace="zendesk")
        assert toolset.path == "mcp_tools_library.zendesk"
        assert toolset.namespace == "zendesk"
    
    def test_toolset_without_namespace(self):
        """Test creating ToolSet without namespace (root mounting)."""
        toolset = ToolSet(path="mcp_tools_library.oms")
        assert toolset.path == "mcp_tools_library.oms"
        assert toolset.namespace is None
    
    def test_toolset_with_none_namespace(self):
        """Test creating ToolSet with explicit None namespace."""
        toolset = ToolSet(path="mcp_tools_library.oms", namespace=None)
        assert toolset.path == "mcp_tools_library.oms"
        assert toolset.namespace is None
    
    def test_toolset_repr_with_namespace(self):
        """Test ToolSet string representation with namespace."""
        toolset = ToolSet(path="mcp_tools_library.zendesk", namespace="zendesk")
        assert "zendesk" in repr(toolset)
        assert "mcp_tools_library.zendesk" in repr(toolset)
    
    def test_toolset_repr_without_namespace(self):
        """Test ToolSet string representation without namespace."""
        toolset = ToolSet(path="mcp_tools_library.oms")
        assert "mcp_tools_library.oms" in repr(toolset)


class TestToolSetRootMounting:
    """Test mounting tools at root without namespace prefix."""
    
    def test_register_tool_set_at_root(self):
        """Test that tools can be registered at root without namespace prefix."""
        init_tool_registry(tools_package_path="", tools_package_import="")
        
        # Add tests directory to Python path
        tests_dir = os.path.dirname(__file__)
        if tests_dir not in sys.path:
            sys.path.insert(0, tests_dir)
        
        test_tools_dir = os.path.join(tests_dir, "test_tools_namespace")
        tools_path = os.path.join(test_tools_dir, "tools")
        
        # Register without namespace (None)
        register_tool_set(
            namespace=None,
            tools_package_path=tools_path,
            tools_package_import="test_tools_namespace.tools"
        )
        
        # Verify tools were registered WITHOUT namespace prefix
        tool_map = get_tool_map()
        
        assert "create_item" in tool_map
        assert "list_items" in tool_map
        
        # Should NOT have prefixed versions
        assert "testns_create_item" not in tool_map
        assert "testns_list_items" not in tool_map
        
        create_tool = tool_map["create_item"]
        list_tool = tool_map["list_items"]
        
        assert create_tool.name == "create_item"
        assert list_tool.name == "list_items"
    
    def test_register_tool_set_at_root_with_empty_string(self):
        """Test that empty string namespace also mounts at root."""
        init_tool_registry(tools_package_path="", tools_package_import="")
        
        tests_dir = os.path.dirname(__file__)
        if tests_dir not in sys.path:
            sys.path.insert(0, tests_dir)
        
        test_tools_dir = os.path.join(tests_dir, "test_tools_namespace")
        tools_path = os.path.join(test_tools_dir, "tools")
        
        # Register with empty string namespace
        register_tool_set(
            namespace="",
            tools_package_path=tools_path,
            tools_package_import="test_tools_namespace.tools"
        )
        
        tool_map = get_tool_map()
        
        # Tools should be at root
        assert "create_item" in tool_map
        assert "list_items" in tool_map
    
    @pytest.mark.anyio
    async def test_root_mounted_tools_execute_correctly(self):
        """Test that root-mounted tools execute correctly."""
        init_tool_registry(tools_package_path="", tools_package_import="")
        
        tests_dir = os.path.dirname(__file__)
        if tests_dir not in sys.path:
            sys.path.insert(0, tests_dir)
        
        test_tools_dir = os.path.join(tests_dir, "test_tools_namespace")
        tools_path = os.path.join(test_tools_dir, "tools")
        data_dir = os.path.join(test_tools_dir, "initial_data")
        
        register_tool_set(
            namespace=None,
            tools_package_path=tools_path,
            tools_package_import="test_tools_namespace.tools"
        )
        
        # Create database
        additional_sources = {
            "__root_1": (data_dir, "test_tools_namespace.models")
        }
        db = InMemoryDatabase(additional_sources=additional_sources)
        
        tool_map = get_tool_map()
        create_tool = tool_map["create_item"]
        list_tool = tool_map["list_items"]
        
        # Test list_items
        list_result = await list_tool.run_with_validation(db, {})
        assert list_result["success"] is True
        assert list_result["count"] == 2
        
        # Test create_item
        create_result = await create_tool.run_with_validation(db, {
            "name": "Root Item",
            "value": 88
        })
        assert create_result["success"] is True
        assert create_result["item"]["name"] == "Root Item"
        
        # Verify item was added
        list_result2 = await list_tool.run_with_validation(db, {})
        assert list_result2["count"] == 3


class TestToolNameUniqueness:
    """Test tool name uniqueness validation across namespaces and root."""
    
    def test_duplicate_tool_name_in_same_namespace_not_allowed(self):
        """Test that registering duplicate tool in same namespace raises error."""
        init_tool_registry(tools_package_path="", tools_package_import="")
        
        tests_dir = os.path.dirname(__file__)
        if tests_dir not in sys.path:
            sys.path.insert(0, tests_dir)
        
        test_tools_dir = os.path.join(tests_dir, "test_tools_namespace")
        tools_path = os.path.join(test_tools_dir, "tools")
        
        # Register once
        register_tool_set(
            namespace="testns",
            tools_package_path=tools_path,
            tools_package_import="test_tools_namespace.tools"
        )
        
        # Try to register again with same namespace - should fail
        with pytest.raises(ValueError, match="Tool name conflict"):
            register_tool_set(
                namespace="testns",
                tools_package_path=tools_path,
                tools_package_import="test_tools_namespace.tools"
            )
    
    def test_duplicate_tool_name_at_root_not_allowed(self):
        """Test that registering duplicate tool at root raises error."""
        init_tool_registry(tools_package_path="", tools_package_import="")
        
        tests_dir = os.path.dirname(__file__)
        if tests_dir not in sys.path:
            sys.path.insert(0, tests_dir)
        
        test_tools_dir = os.path.join(tests_dir, "test_tools_namespace")
        tools_path = os.path.join(test_tools_dir, "tools")
        
        # Register at root
        register_tool_set(
            namespace=None,
            tools_package_path=tools_path,
            tools_package_import="test_tools_namespace.tools"
        )
        
        # Try to register again at root - should fail
        with pytest.raises(ValueError, match="Tool name conflict"):
            register_tool_set(
                namespace=None,
                tools_package_path=tools_path,
                tools_package_import="test_tools_namespace.tools"
            )
    
    def test_tool_name_conflict_between_root_and_namespace(self):
        """Test that tool name conflict between root and namespace is detected."""
        init_tool_registry(tools_package_path="", tools_package_import="")
        
        tests_dir = os.path.dirname(__file__)
        if tests_dir not in sys.path:
            sys.path.insert(0, tests_dir)
        
        test_tools_dir = os.path.join(tests_dir, "test_tools_namespace")
        tools_path = os.path.join(test_tools_dir, "tools")
        
        # Register at root first
        register_tool_set(
            namespace=None,
            tools_package_path=tools_path,
            tools_package_import="test_tools_namespace.tools"
        )
        
        # Try to register with namespace that would create "create_item_something" 
        # is OK, but registering again at root should fail
        with pytest.raises(ValueError, match="Tool name conflict"):
            register_tool_set(
                namespace="",  # Empty string = root
                tools_package_path=tools_path,
                tools_package_import="test_tools_namespace.tools"
            )
    
    def test_different_namespaces_same_tool_names_allowed(self):
        """Test that same tool names in different namespaces is allowed."""
        init_tool_registry(tools_package_path="", tools_package_import="")
        
        tests_dir = os.path.dirname(__file__)
        if tests_dir not in sys.path:
            sys.path.insert(0, tests_dir)
        
        test_tools_dir = os.path.join(tests_dir, "test_tools_namespace")
        tools_path = os.path.join(test_tools_dir, "tools")
        
        # Register in namespace1
        register_tool_set(
            namespace="ns1",
            tools_package_path=tools_path,
            tools_package_import="test_tools_namespace.tools"
        )
        
        # Register in namespace2 - should succeed
        register_tool_set(
            namespace="ns2",
            tools_package_path=tools_path,
            tools_package_import="test_tools_namespace.tools"
        )
        
        tool_map = get_tool_map()
        assert "ns1_create_item" in tool_map
        assert "ns2_create_item" in tool_map
        
        # Should be different instances
        assert tool_map["ns1_create_item"] is not tool_map["ns2_create_item"]
    
    def test_error_message_includes_conflict_details(self):
        """Test that error message includes useful conflict information."""
        init_tool_registry(tools_package_path="", tools_package_import="")
        
        tests_dir = os.path.dirname(__file__)
        if tests_dir not in sys.path:
            sys.path.insert(0, tests_dir)
        
        test_tools_dir = os.path.join(tests_dir, "test_tools_namespace")
        tools_path = os.path.join(test_tools_dir, "tools")
        
        # Register at root
        register_tool_set(
            namespace=None,
            tools_package_path=tools_path,
            tools_package_import="test_tools_namespace.tools"
        )
        
        # Try to register in namespace that conflicts with root tool name
        # Note: "create_item" exists at root, so can't register in any form
        with pytest.raises(ValueError) as exc_info:
            register_tool_set(
                namespace=None,
                tools_package_path=tools_path,
                tools_package_import="test_tools_namespace.tools"
            )
        
        error_msg = str(exc_info.value)
        assert "Tool name conflict" in error_msg
        assert "already registered" in error_msg
        assert "root" in error_msg


class TestMixedRootAndNamespacedTools:
    """Test using both root-mounted and namespaced tools together."""
    
    def test_mix_root_and_namespaced_tools(self):
        """Test that we can have both root and namespaced tools together."""
        init_tool_registry(tools_package_path="", tools_package_import="")
        
        tests_dir = os.path.dirname(__file__)
        if tests_dir not in sys.path:
            sys.path.insert(0, tests_dir)
        
        test_tools_dir = os.path.join(tests_dir, "test_tools_namespace")
        tools_path = os.path.join(test_tools_dir, "tools")
        
        # Register at root
        register_tool_set(
            namespace=None,
            tools_package_path=tools_path,
            tools_package_import="test_tools_namespace.tools"
        )
        
        # Register same tools under a namespace - should succeed
        # because "ns1_create_item" != "create_item"
        register_tool_set(
            namespace="ns1",
            tools_package_path=tools_path,
            tools_package_import="test_tools_namespace.tools"
        )
        
        tool_map = get_tool_map()
        
        # Should have both root and namespaced versions
        assert "create_item" in tool_map
        assert "list_items" in tool_map
        assert "ns1_create_item" in tool_map
        assert "ns1_list_items" in tool_map
        
        # Should be different instances
        assert tool_map["create_item"] is not tool_map["ns1_create_item"]
    
    @pytest.mark.anyio
    async def test_mix_root_and_namespaced_tools_execute(self):
        """Test that mixed root and namespaced tools can execute correctly."""
        init_tool_registry(tools_package_path="", tools_package_import="")
        
        tests_dir = os.path.dirname(__file__)
        if tests_dir not in sys.path:
            sys.path.insert(0, tests_dir)
        
        test_tools_dir = os.path.join(tests_dir, "test_tools_namespace")
        tools_path = os.path.join(test_tools_dir, "tools")
        data_dir = os.path.join(test_tools_dir, "initial_data")
        
        # Register at root
        register_tool_set(
            namespace=None,
            tools_package_path=tools_path,
            tools_package_import="test_tools_namespace.tools"
        )
        
        # Register with namespace
        register_tool_set(
            namespace="ns1",
            tools_package_path=tools_path,
            tools_package_import="test_tools_namespace.tools"
        )
        
        # Create database
        additional_sources = {
            "__root_1": (data_dir, "test_tools_namespace.models")
        }
        db = InMemoryDatabase(additional_sources=additional_sources)
        
        tool_map = get_tool_map()
        
        # Execute root tool
        root_list = tool_map["list_items"]
        root_result = await root_list.run_with_validation(db, {})
        assert root_result["success"] is True
        assert root_result["count"] == 2
        
        # Execute namespaced tool
        ns_list = tool_map["ns1_list_items"]
        ns_result = await ns_list.run_with_validation(db, {})
        assert ns_result["success"] is True
        assert ns_result["count"] == 2
        
        # Both should access the same database
        # (they're different tool instances but share the same DB)
        assert root_result["count"] == ns_result["count"]

