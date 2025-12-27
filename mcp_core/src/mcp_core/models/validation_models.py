from typing import Any
from pydantic import BaseModel, Field


class ValidationResponse(BaseModel):
    testcase_id: str
    conversation_id: str
    current_database_hash: str
    expected_database_hash: str
    is_database_in_expected_state: bool
    verdict: bool


class DatabaseResponse(BaseModel):
    database_hash: str
    database_state: dict


class SandboxResponse(BaseModel):
    sandbox_session_id: str
    db: dict
    database_hash: str


class DataPatchRequest(BaseModel):
    db: dict


class GenerateDataPatchRequest(BaseModel):
    query: str
    monday_subitem_id: str = "18191235583"
    project_id: str = "sandbox_in_thinking_box"
    source: str = "tech:data_patch_generator"


class GenerateDataPatchResponse(BaseModel):
    data_patch: dict


class SandboxInitRequest(BaseModel):
    data_patch: dict | None = None


class InitSandboxMcpRequest(BaseModel):
    data_patch: dict | None
    golden_test_case: dict | None
    return_golden: bool = True  # For backward compatibility, default to old format


class InitSandboxMcpResponse(BaseModel):
    db: dict
    database_hash: str | None = None  # Hash of the initialized database
    golden_db: dict | None = None  # Optional for backward compatibility
    golden_db_hash: str | None = None  # Optional for backward compatibility


class GetSandboxStateResponse(BaseModel):
    db: dict
    database_hash: str


class GetRunResultsRequest(BaseModel):
    data_patch: dict | None
    golden_test_case: dict | None


class DiffItem(BaseModel):
    path: str
    type: str
    result: Any | None = None
    golden: Any | None = None


class GetRunResultsResponse(BaseModel):
    result_db_state: dict
    result_db_hash: str
    golden_db_state: dict
    golden_db_hash: str
    diff: list[DiffItem]


class SandboxMetadataResponse(BaseModel):
    server_key: str
    server_title: str
    policy: str | None
    data_generation_rules: str | None
    document_store_url: str | None
    agent_link: str | None = Field(
        default=None,
        description="Optional link to the dedicated agent experience for this domain",
    )


class DomainItem(BaseModel):
    """Single domain item in the domains list response."""
    domain: str
    title: str
    base_url: str


class DomainsListResponse(BaseModel):
    """Response model for /v1/agentic-rlgym/domains endpoint."""
    items: list[DomainItem]
