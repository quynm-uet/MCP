"""Domain configuration for MCP servers."""

from typing import List, Optional
from pydantic import BaseModel, Field


class DomainConfig(BaseModel):
    """
    Configuration for a single domain within an MCP server.

    A domain represents a logical grouping of tools, data, and policies
    that are served under a specific HTTP mount path.
    """

    http_mount_path: str = Field(
        ...,
        description="HTTP path where this domain is mounted (e.g., '/external-retail-v3')"
    )

    title: str = Field(
        ...,
        description="Human-readable title for this domain"
    )

    description: str = Field(
        ...,
        description="Detailed description of the domain's purpose and functionality"
    )

    domain: str = Field(
        ...,
        description="Domain identifier (e.g., 'external_retail', 'healthcare')"
    )

    version: str = Field(
        default="0.0.1",
        description="Version of this domain configuration"
    )

    server_name: str = Field(
        ...,
        description="Internal server name for this domain"
    )

    agent_link: Optional[str] = Field(
        default=None,
        description="Optional link to the dedicated agent experience for this domain"
    )

    extra_tools: List = Field(
        default_factory=list,
        description="List of ToolSet configurations for this domain"
    )

    data_generation_rules: Optional[str] = Field(
        default=None,
        description="Rules for data generation in this domain"
    )

    policy: Optional[str] = Field(
        default=None,
        description="Policy document for this domain"
    )

    full_policy: Optional[str] = Field(
        default=None,
        description="Full policy document for this domain"
    )

    knowledge_base_snippets: List[str] = Field(
        default_factory=list,
        description="List of knowledge base snippets for semantic search (Typesense)"
    )

    model_config = {"arbitrary_types_allowed": True}