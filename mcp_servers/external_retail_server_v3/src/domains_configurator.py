"""Domain configuration loader from YAML files.

This module provides functionality to automatically discover and load domain
configurations from YAML files in the domains/ directory.

Each domain folder should contain an application.default.yaml file with the domain
configuration. Environment-specific overrides can be provided via
application.{environment}.yaml files (e.g., application.thinkingbox.yaml).

Environment can be set via:
- MCP_ENVIRONMENT environment variable
- --mcp-environment CLI argument (for stdio mode)
"""

import copy
import os
import logging
from typing import Any, Dict, List, Optional

import yaml
from mcp_core import ToolSet, DomainConfig, DomainConfigRegistry

logger = logging.getLogger(__name__)

BASE_DIR = os.path.dirname(__file__)
DOMAINS_DIR = os.path.join(BASE_DIR, "domains")

DEFAULT_CONFIG_FILE = "application.default.yaml"


def load_from_file(file_path: str) -> Optional[str]:
    """Load content from a file if it exists.

    Args:
        file_path: Absolute path to the file.

    Returns:
        File content as string, or None if file doesn't exist.
    """
    if not os.path.exists(file_path):
        return None
    with open(file_path, "r", encoding="utf-8") as file:
        return file.read()


def load_docindex_snippets(domain_path: str) -> List[str]:
    """Load all document snippets from the docindex folder of a domain.

    Args:
        domain_path: Absolute path to the domain folder.

    Returns:
        List of document contents as strings. Returns empty list if docindex folder doesn't exist.
    """
    docindex_path = os.path.join(domain_path, "docindex")

    if not os.path.exists(docindex_path) or not os.path.isdir(docindex_path):
        return []

    snippets = []

    for filename in sorted(os.listdir(docindex_path)):
        if filename.endswith(".md"):
            file_path = os.path.join(docindex_path, filename)
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                    if content.strip():
                        snippets.append(content)
            except Exception as e:
                logger.warning(f"Failed to read {filename}: {e}")
                continue

    return snippets


def deep_merge(base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
    """Deep merge two dictionaries, with override taking precedence.

    Lists are replaced entirely (not merged).

    Args:
        base: Base dictionary.
        override: Dictionary with override values.

    Returns:
        Merged dictionary.
    """
    result = copy.deepcopy(base)

    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = deep_merge(result[key], value)
        else:
            result[key] = copy.deepcopy(value)

    return result


def load_yaml_config(file_path: str) -> Optional[Dict[str, Any]]:
    """Load YAML configuration from file.

    Args:
        file_path: Path to YAML file.

    Returns:
        Dictionary with config or None if file doesn't exist.
    """
    if not os.path.exists(file_path):
        return None

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    except Exception as e:
        logger.error(f"Failed to parse YAML file '{file_path}': {e}")
        return None


def parse_toolsets(toolsets_config: List[dict]) -> List[ToolSet]:
    """Parse toolset configurations from YAML.

    Args:
        toolsets_config: List of toolset configuration dicts from YAML.

    Returns:
        List of ToolSet objects.
    """
    toolsets = []
    for ts in toolsets_config:
        toolset = ToolSet(
            path=ts["path"],
            namespace=ts.get("namespace"),
        )
        toolsets.append(toolset)
    return toolsets


def load_domain_config(domain_name: str, environment: Optional[str] = None) -> Optional[DomainConfig]:
    """Load domain configuration from application.default.yaml with optional environment override.

    Args:
        domain_name: Name of the domain folder.
        environment: Optional environment name (e.g., 'thinkingbox').
            If provided, will look for application.{environment}.yaml
            and merge it with application.default.yaml.

    Returns:
        DomainConfig object if application.default.yaml exists and is valid, None otherwise.
    """
    domain_path = os.path.join(DOMAINS_DIR, domain_name)
    default_config_path = os.path.join(domain_path, DEFAULT_CONFIG_FILE)

    # Load default config
    config = load_yaml_config(default_config_path)
    if config is None:
        logger.warning(f"No {DEFAULT_CONFIG_FILE} found in domain '{domain_name}', skipping")
        return None

    # Load and merge environment-specific config if provided
    if environment:
        env_config_file = f"application.{environment}.yaml"
        env_config_path = os.path.join(domain_path, env_config_file)
        env_config = load_yaml_config(env_config_path)

        if env_config:
            logger.info(f"Applying environment '{environment}' overrides for domain '{domain_name}'")
            config = deep_merge(config, env_config)
        else:
            logger.debug(f"No {env_config_file} found for domain '{domain_name}', using defaults")

    # Load policy files
    policy_file = config.get("policy_file", "instruction.md")
    full_policy_file = config.get("full_policy_file", "full_instruction.md")
    data_generation_rules_file = config.get("data_generation_rules_file", "data_generation_rules.md")

    policy = load_from_file(os.path.join(domain_path, policy_file))
    full_policy = load_from_file(os.path.join(domain_path, full_policy_file))
    data_generation_rules = load_from_file(os.path.join(domain_path, data_generation_rules_file))

    # Load knowledge base snippets
    knowledge_base_snippets = load_docindex_snippets(domain_path)

    # Parse toolsets
    extra_tools = parse_toolsets(config.get("extra_tools", []))

    # Optional agent link (kept as a single optional string for metadata)
    agent_link = config.get("agent_link")

    return DomainConfig(
        http_mount_path=config["http_mount_path"],
        title=config["title"],
        description=config["description"],
        domain=config["domain"],
        version=config.get("version", "0.0.1"),
        server_name=config["server_name"],
        agent_link=agent_link,
        extra_tools=extra_tools,
        policy=policy,
        full_policy=full_policy if full_policy else policy,
        data_generation_rules=data_generation_rules,
        knowledge_base_snippets=knowledge_base_snippets,
    )


def discover_domains() -> List[str]:
    """Discover all domain folders in the domains directory.

    Returns:
        List of domain folder names.
    """
    if not os.path.exists(DOMAINS_DIR):
        logger.warning(f"Domains directory not found: {DOMAINS_DIR}")
        return []

    domains = []
    for entry in os.listdir(DOMAINS_DIR):
        entry_path = os.path.join(DOMAINS_DIR, entry)
        if os.path.isdir(entry_path):
            domains.append(entry)

    return sorted(domains)


def create_domain_registry(environment: Optional[str] = None) -> DomainConfigRegistry:
    """Create and configure the domain registry by auto-discovering domains.

    This function scans the domains/ directory for folders containing
    application.default.yaml files and registers each valid domain configuration.

    Args:
        environment: Optional environment name (e.g., 'thinkingbox').
            If provided, will look for application.{environment}.yaml
            in each domain folder and merge it with application.default.yaml.

    Returns:
        DomainConfigRegistry with all discovered domains registered.
    """
    registry = DomainConfigRegistry()

    domains = discover_domains()
    logger.info(f"Discovered {len(domains)} domain folders: {domains}")

    if environment:
        logger.info(f"Using environment: {environment}")

    for domain_name in domains:
        config = load_domain_config(domain_name, environment=environment)
        if config:
            registry.register(config)
            logger.info(f"Registered domain '{config.domain}' at '{config.http_mount_path}'")

    return registry
