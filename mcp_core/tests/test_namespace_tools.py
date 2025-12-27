"""Tests for namespace tool functionality."""

import os
import sys
import tempfile
import types

import pytest
from pydantic import BaseModel, Field

from mcp_core.db.database import InMemoryDatabase
from mcp_core.db.cache import DatabaseCache
from mcp_core.tool_registry import init_tool_registry, register_tool_set, get_tool_map


class TestNamespaceDatabase:
    """Test namespace functionality in InMemoryDatabase."""

    def test_database_with_additional_sources(self, tmp_path, monkeypatch):
        """Test that InMemoryDatabase can load data from additional sources."""
        
        main_db_dir = tmp_path / "main_db"
        main_db_dir.mkdir()
        
        ns_db_dir = tmp_path / "namespace_db"
        ns_db_dir.mkdir()
        
        test_data_file = ns_db_dir / "test_items.json"
        test_data_file.write_text('[{"id": "TEST-001", "name": "Test Item"}]')

        class TestItem(BaseModel):
            id: str = Field(..., description="Test ID")
            name: str = Field(..., description="Test name")
            
            def get_id(self):
                return self.id
        
        def mock_import_module(module_name):
            if module_name == "test_namespace.models":
                mock_module = types.SimpleNamespace()
                mock_module.TestItem = TestItem
                return mock_module
            raise ModuleNotFoundError(f"No module named '{module_name}'")
        
        monkeypatch.setattr("importlib.import_module", mock_import_module)
        
        additional_sources = {
            "testns": (str(ns_db_dir), "test_namespace.models")
        }
        
        db = InMemoryDatabase(
            data_dir=str(main_db_dir),
            additional_sources=additional_sources
        )
        
        items = db.get_all(TestItem)
        assert len(items) == 1
        assert items[0].id == "TEST-001"
        assert items[0].name == "Test Item"
        
        # Database now uses underscore notation for namespaced models
        assert "testns_test_items" in db._stem_to_model_cls


class TestNamespaceDatabaseCache:
    """Test namespace functionality in DatabaseCache."""

    def test_cache_with_additional_sources(self, tmp_path, monkeypatch):
        """Test that DatabaseCache passes additional sources to databases."""
        
        main_db_dir = tmp_path / "main_db"
        main_db_dir.mkdir()
        
        ns_db_dir = tmp_path / "namespace_db"
        ns_db_dir.mkdir()
        
        test_data_file = ns_db_dir / "test_items.json"
        test_data_file.write_text('[{"id": "TEST-001", "name": "Test Item"}]')
        
        class TestItem(BaseModel):
            id: str = Field(..., description="Test ID")
            name: str = Field(..., description="Test name")
            
            def get_id(self):
                return self.id
        
        def mock_import_module(module_name):
            if module_name == "test_namespace.models":
                # Create a mock module object
                mock_module = types.SimpleNamespace()
                mock_module.TestItem = TestItem
                return mock_module
            raise ModuleNotFoundError(f"No module named '{module_name}'")
        
        monkeypatch.setattr("importlib.import_module", mock_import_module)
        
        # Create cache with additional sources
        additional_sources = {
            "testns": (str(ns_db_dir), "test_namespace.models")
        }
        
        cache = DatabaseCache(
            data_dir=str(main_db_dir),
            ttl_seconds=60,
            additional_sources=additional_sources
        )
        
        db = cache.get_or_create("test_conversation")
        
        items = db.get_all(TestItem)
        assert len(items) == 1
        assert items[0].id == "TEST-001"


class TestNamespaceToolRegistry:
    """Test namespace functionality in tool registry."""

    def test_register_tool_set_with_namespace(self):
        """Test that tools from namespace get prefixed names and work correctly."""
        init_tool_registry(tools_package_path="", tools_package_import="")
        
        # Add tests directory to Python path so test_tools_namespace can be imported
        tests_dir = os.path.dirname(__file__)
        if tests_dir not in sys.path:
            sys.path.insert(0, tests_dir)
        
        test_tools_dir = os.path.join(tests_dir, "test_tools_namespace")
        tools_path = os.path.join(test_tools_dir, "tools")
        
        register_tool_set(
            namespace="testns",
            tools_package_path=tools_path,
            tools_package_import="test_tools_namespace.tools"
        )
        
        # Verify tools were registered with namespace prefix
        tool_map = get_tool_map()
        
        assert "testns_create_item" in tool_map
        assert "testns_list_items" in tool_map
        
        create_tool = tool_map["testns_create_item"]
        list_tool = tool_map["testns_list_items"]
        
        assert create_tool.name == "create_item"
        assert list_tool.name == "list_items"
        
        assert "create" in create_tool.description.lower()
        assert "list" in list_tool.description.lower()

    @pytest.mark.anyio
    async def test_namespaced_tools_execute_correctly(self, tmp_path):
        """Test that namespaced tools can be executed and interact with database."""
        init_tool_registry(tools_package_path="", tools_package_import="")
        
        tests_dir = os.path.dirname(__file__)
        if tests_dir not in sys.path:
            sys.path.insert(0, tests_dir)
        
        test_tools_dir = os.path.join(tests_dir, "test_tools_namespace")
        tools_path = os.path.join(test_tools_dir, "tools")
        data_dir = os.path.join(test_tools_dir, "initial_data")
        
        register_tool_set(
            namespace="testns",
            tools_package_path=tools_path,
            tools_package_import="test_tools_namespace.tools"
        )
        
        # Create database with initial data using additional_sources
        additional_sources = {
            "testns": (data_dir, "test_tools_namespace.models")
        }
        db = InMemoryDatabase(additional_sources=additional_sources)
        
        tool_map = get_tool_map()
        create_tool = tool_map["testns_create_item"]
        list_tool = tool_map["testns_list_items"]
        
        # Test list_items - should return initial items
        list_result = await list_tool.run_with_validation(db, {})
        assert list_result["success"] is True
        assert list_result["count"] == 2
        assert len(list_result["items"]) == 2
        
        create_result = await create_tool.run_with_validation(db, {
            "name": "New Item",
            "value": 75
        })
        assert create_result["success"] is True
        assert create_result["item"]["name"] == "New Item"
        assert create_result["item"]["value"] == 75
        assert create_result["item"]["id"] == "ITEM-003"
        
        # Verify item was added to database
        list_result2 = await list_tool.run_with_validation(db, {})
        assert list_result2["count"] == 3
        assert len(list_result2["items"]) == 3
        
    @pytest.mark.anyio
    async def test_namespaced_tools_filtering(self, tmp_path):
        """Test that namespaced tools with filtering work correctly."""
        init_tool_registry(tools_package_path="", tools_package_import="")
        
        tests_dir = os.path.dirname(__file__)
        if tests_dir not in sys.path:
            sys.path.insert(0, tests_dir)
        
        test_tools_dir = os.path.join(tests_dir, "test_tools_namespace")
        tools_path = os.path.join(test_tools_dir, "tools")
        data_dir = os.path.join(test_tools_dir, "initial_data")
        
        register_tool_set(
            namespace="testns",
            tools_package_path=tools_path,
            tools_package_import="test_tools_namespace.tools"
        )
        
        # Create database using additional_sources
        additional_sources = {
            "testns": (data_dir, "test_tools_namespace.models")
        }
        db = InMemoryDatabase(additional_sources=additional_sources)
        
        tool_map = get_tool_map()
        list_tool = tool_map["testns_list_items"]
        
        # Test filtering with min_value
        result = await list_tool.run_with_validation(db, {"min_value": 75})
        assert result["success"] is True
        assert result["count"] == 1
        assert len(result["items"]) == 1
        assert result["items"][0]["value"] == 100
        
    def test_multiple_namespaces(self):
        """Test registering multiple tool sets with different namespaces."""
        init_tool_registry(tools_package_path="", tools_package_import="")
        
        tests_dir = os.path.dirname(__file__)
        if tests_dir not in sys.path:
            sys.path.insert(0, tests_dir)
        
        test_tools_dir = os.path.join(tests_dir, "test_tools_namespace")
        tools_path = os.path.join(test_tools_dir, "tools")
        
        # Register same tools under different namespaces
        register_tool_set(
            namespace="ns1",
            tools_package_path=tools_path,
            tools_package_import="test_tools_namespace.tools"
        )
        
        register_tool_set(
            namespace="ns2",
            tools_package_path=tools_path,
            tools_package_import="test_tools_namespace.tools"
        )
        
        # Verify both namespaces are registered
        tool_map = get_tool_map()
        
        assert "ns1_create_item" in tool_map
        assert "ns1_list_items" in tool_map
        assert "ns2_create_item" in tool_map
        assert "ns2_list_items" in tool_map
        
        # Verify they are different instances
        assert tool_map["ns1_create_item"] is not tool_map["ns2_create_item"]
        assert tool_map["ns1_list_items"] is not tool_map["ns2_list_items"]
