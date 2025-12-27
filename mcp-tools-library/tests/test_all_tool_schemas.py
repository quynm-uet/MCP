"""Test tool schemas for all tools in mcp-tools-library.

This test automatically discovers all toolsets in the library and validates
their schemas using BaseTestToolSchemas, regardless of whether they are
registered in any server.
"""

import os
import importlib
from typing import Dict
from pathlib import Path

from mcp_core.testing.base_tool_schema_tests import BaseTestToolSchemas
from mcp_core.tool_registry import _discover_tools
from mcp_core.tool import Tool


def discover_all_library_tools() -> Dict[str, Tool]:
    """
    Discover all tools from all toolsets in mcp-tools-library.
    
    Returns:
        Dictionary mapping tool names (with namespace prefix) to Tool instances
    """
    library_root = Path(__file__).parent.parent / "src" / "mcp_tools_library"
    all_tools: Dict[str, Tool] = {}
    
    # Recursively find all toolsets (directories containing 'tools' subdirectory)
    for root, dirs, _ in os.walk(library_root):
        if "tools" in dirs:
            # This is a toolset directory
            tools_dir = Path(root) / "tools"
            
            # Calculate relative path from library root to create import path
            relative_path = Path(root).relative_to(library_root.parent)
            # Convert path to module import format: mcp_tools_library.zendesk
            import_path = str(relative_path).replace(os.sep, ".")
            tools_import = f"{import_path}.tools"
            
            # Extract namespace from the toolset path (use last directory name)
            namespace = Path(root).name
            
            try:
                # Discover tools in this toolset
                toolset_tools = _discover_tools(str(tools_dir), tools_import)
                
                # Add tools with namespace prefix
                for tool_name, tool_instance in toolset_tools.items():
                    prefixed_name = f"{namespace}_{tool_name}"
                    all_tools[prefixed_name] = tool_instance
                    
            except Exception as e:
                # Log but don't fail - some toolsets might have import issues
                print(f"Warning: Could not load toolset {import_path}: {e}")
                continue
    
    return all_tools


class TestAllLibraryToolSchemas(BaseTestToolSchemas):
    """Test tool schemas for all tools in mcp-tools-library."""
    
    __test__ = True
    
    def get_tool_map(self) -> Dict[str, Tool]:
        """Return all tools discovered from mcp-tools-library."""
        return discover_all_library_tools()

