import importlib
import inspect
import pkgutil
from typing import Dict, List, Optional

import mcp.types as types

from .tool import Tool

# Domain-scoped tool registries
# Each domain has its own tool map and namespace map
_DOMAIN_TOOL_MAPS: Dict[str, Dict[str, Tool]] = {}  # domain -> (tool_name -> Tool)
_DOMAIN_TOOL_NAMESPACE_MAPS: Dict[str, Dict[str, str]] = {}  # domain -> (tool_name -> namespace)

SANDBOX_TOOLS = [
        types.Tool(
            name="__init_sandbox",
            description="[INTERNAL] Initialize a new sandbox",
            inputSchema={
                "type": "object",
                "properties": {
                    "data_patch": {
                        "type": "object",
                        "description": "Optional data patch to apply",
                        "additionalProperties": True
                    },
                    "golden_test_case": {
                        "type": "object",
                        "description": "Golden test case",
                        "additionalProperties": True
                    },
                    "return_golden": {
                        "type": "boolean",
                        "description": "Whether to return golden data in response (legacy format)",
                        "default": True
                    }
                },
                "additionalProperties": False
            }
        ),
        types.Tool(
            name="__get_sandbox_state",
            description="[INTERNAL] Get the current sandbox state (legacy compatibility)",
            inputSchema={
                "type": "object",
                "properties": {},
                "additionalProperties": False
            }
        ),
        types.Tool(
            name="__get_run_results",
            description="[INTERNAL] Get run results with golden state and diff",
            inputSchema={
                "type": "object",
                "properties": {
                    "data_patch": {
                        "type": "object",
                        "description": "Optional data patch to apply",
                        "additionalProperties": True
                    },
                    "golden_test_case": {
                        "type": "object",
                        "description": "Golden test case",
                        "additionalProperties": True
                    }
                },
                "additionalProperties": False
            }
        )
    ]


def _discover_tools(package_dir: str, package_name: str) -> Dict[str, Tool]:
    discovered: Dict[str, Tool] = {}
    for module_info in pkgutil.iter_modules([package_dir]):
        module_name = module_info.name
        if module_name in {"__init__"}:
            continue
        module = importlib.import_module(f"{package_name}.{module_name}")
        for name, obj in inspect.getmembers(module):
            if (
                inspect.isclass(obj)
                and issubclass(obj, Tool)
                and obj != Tool
                and not inspect.isabstract(obj)
            ):
                tool_instance = obj()
                discovered[tool_instance.name] = tool_instance
    return discovered


def init_tool_registry(tools_package_path: str, tools_package_import: str, domain: str = "default") -> None:
    """
    Initialize tool registry for a specific domain.
    
    Args:
        tools_package_path: Path to tools package
        tools_package_import: Import path for tools package
        domain: Domain identifier (default: "default")
    """
    global _DOMAIN_TOOL_MAPS, _DOMAIN_TOOL_NAMESPACE_MAPS
    # If tools_package_path or tools_package_import are empty, initialize empty registry
    if not tools_package_path or not tools_package_import:
        _DOMAIN_TOOL_MAPS[domain] = {}
        _DOMAIN_TOOL_NAMESPACE_MAPS[domain] = {}
    else:
        _DOMAIN_TOOL_MAPS[domain] = _discover_tools(tools_package_path, tools_package_import)
        _DOMAIN_TOOL_NAMESPACE_MAPS[domain] = {name: "" for name in _DOMAIN_TOOL_MAPS[domain].keys()}


def register_tool_set(
    namespace: Optional[str],
    tools_package_path: str,
    tools_package_import: str,
    domain: str = "default"
) -> None:
    """
    Register an additional tool set for a specific domain, optionally under a namespace.
    
    If namespace is None or empty string, tools are mounted at root without prefix.
    If namespace is provided, tools will be registered with the namespace prefix
    (e.g., "excel_create_table").
    
    Args:
        namespace: Optional namespace identifier (e.g., "excel"). If None, tools are
                  mounted at root without prefix.
        tools_package_path: Path to the tools package directory
        tools_package_import: Python import path for the tools package
        domain: Domain identifier (default: "default")
    
    Raises:
        ValueError: If a tool name conflicts with an existing tool name in the same domain
    """
    global _DOMAIN_TOOL_MAPS, _DOMAIN_TOOL_NAMESPACE_MAPS
    
    # Initialize domain if not exists
    if domain not in _DOMAIN_TOOL_MAPS:
        _DOMAIN_TOOL_MAPS[domain] = {}
        _DOMAIN_TOOL_NAMESPACE_MAPS[domain] = {}
    
    # Discover tools from the toolset
    toolset_tools = _discover_tools(tools_package_path, tools_package_import)
    
    # Determine the effective namespace (empty string for root)
    effective_namespace = namespace if namespace else ""
    
    # Register tools with or without namespace prefix
    for tool_name, tool_instance in toolset_tools.items():
        # Determine the final name (with or without prefix)
        if effective_namespace:
            final_name = f"{effective_namespace}_{tool_name}"
        else:
            final_name = tool_name
        
        # Check for conflicts within the same domain
        if final_name in _DOMAIN_TOOL_MAPS[domain]:
            existing_namespace = _DOMAIN_TOOL_NAMESPACE_MAPS[domain].get(final_name, "")
            existing_location = f"namespace '{existing_namespace}'" if existing_namespace else "root"
            new_location = f"namespace '{effective_namespace}'" if effective_namespace else "root"
            raise ValueError(
                f"Tool name conflict in domain '{domain}': '{final_name}' is already registered in {existing_location}. "
                f"Cannot register it again in {new_location}. "
                f"Tool names must be unique within a domain."
            )
        
        # Register the tool for this domain
        _DOMAIN_TOOL_MAPS[domain][final_name] = tool_instance
        _DOMAIN_TOOL_NAMESPACE_MAPS[domain][final_name] = effective_namespace


def get_tool_map(domain: str = "default") -> Dict[str, Tool]:
    """
    Get tool map for a specific domain.
    
    Args:
        domain: Domain identifier (default: "default")
    
    Returns:
        Dictionary mapping tool names to Tool instances for the specified domain
    """
    if domain not in _DOMAIN_TOOL_MAPS:
        return {}
    return _DOMAIN_TOOL_MAPS[domain]


def get_all_tool_maps() -> Dict[str, Dict[str, Tool]]:
    """
    Get all domain tool maps.
    
    Returns:
        Dictionary mapping domain names to their tool maps
    """
    return _DOMAIN_TOOL_MAPS.copy()


def get_mcp_tool_definitions(domain: str = "default") -> List[types.Tool]:
    """
    Get MCP tool definitions for a specific domain.
    
    Args:
        domain: Domain identifier (default: "default")
    
    Returns:
        List of MCP Tool definitions for the specified domain
    """
    tool_map = get_tool_map(domain)
    tools: List[types.Tool] = []
    for tool_name, tool in tool_map.items():
        tools.append(
            types.Tool(
                name=tool_name,  # Use the key from domain tool map (includes namespace prefix)
                description=tool.description,
                inputSchema=tool.input_schema,
            )
        )
    return tools


