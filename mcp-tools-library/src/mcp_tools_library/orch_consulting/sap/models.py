from __future__ import annotations

from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field


class ProjectStatus(str, Enum):
    PROPOSAL = "Proposal"
    ACTIVE = "Active"
    ON_HOLD = "On Hold"
    COMPLETED = "Completed"
    CANCELLED = "Cancelled"


class ProjectCode(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        validate_assignment=True,
        populate_by_name=True,
    )

    project_code: str = Field(..., description="Unique project code identifier")
    project_name: str = Field(..., description="Descriptive project name")
    project_status: ProjectStatus = Field(..., description="Project lifecycle status")
    project_partner_id: Optional[str] = Field(
        None,
        description="Project Partner employee ID",
    )
    project_end_date: Optional[str] = Field(
        None,
        description="Project end date (ISO format)",
    )
    azure_ad_group: Optional[str] = Field(
        None,
        description="Azure AD group ID for project access control",
    )

    def get_id(self) -> str:
        return self.project_code


class ClientContract(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        validate_assignment=True,
        populate_by_name=True,
    )

    contract_id: str = Field(..., description="Unique contract identifier")
    client_id: str = Field(..., description="Unique client identifier")
    client_name: str = Field(..., description="Client organization name")
    project_codes: Optional[list[str]] = Field(
        None,
        description="Array of project codes under this contract",
    )

    def get_id(self) -> str:
        return self.contract_id


class Item(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        validate_assignment=True,
        populate_by_name=True,
    )

    dynamicProperties: Optional[dict[str, Any]] = Field(
        None,
        description="All fields for the item as key/value pairs",
    )


__all__ = [
    "ProjectCode",
    "ProjectStatus",
    "ClientContract",
    "Item",
]
