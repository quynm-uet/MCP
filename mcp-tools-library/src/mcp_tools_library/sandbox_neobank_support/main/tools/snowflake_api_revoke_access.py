"""Snowflake Data Warehouse - Revoke Access Tool."""

from datetime import datetime, timezone
from pydantic import BaseModel, Field, ConfigDict
from typing import Dict, Any

from mcp_core import InMemoryDatabase, Tool
from mcp_core.utils.schema_utils import get_schema_without_refs
from mcp_tools_library.sandbox_neobank_support.main.models import (
    SnowflakeAccess,
    Employee,
)

# Fixed timestamp for deterministic testing
FIXED_CURRENT_TIME = datetime(2025, 12, 18, 10, 0, 0, tzinfo=timezone.utc)


class SnowflakeRevokeAccessInput(BaseModel):
    """Input model for Snowflake access revocation."""
    
    model_config = ConfigDict(extra='forbid')
    
    email: str = Field(..., description="Employee email address", examples=["john.smith@vdb.com"])
    warehouse_role: str = Field(..., description="Warehouse role to revoke: analyst, developer, admin", examples=["analyst"])


class SnowflakeRevokeAccessOutput(BaseModel):
    """Output model for Snowflake access revocation."""
    
    model_config = ConfigDict(extra='forbid')
    
    revoked: bool = Field(..., description="Whether access was successfully revoked")
    revoked_at: str = Field(..., description="Timestamp of revocation in ISO 8601 format")


class SnowflakeRevokeAccessTool(Tool):
    """Tool for revoking Snowflake warehouse access."""
    
    @property
    def name(self) -> str:
        return "snowflake_api_revoke_access"
    
    @property
    def description(self) -> str:
        return "Remove Snowflake data warehouse access for an employee. Revokes the specified warehouse role access."
    
    @property
    def input_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(SnowflakeRevokeAccessInput)
    
    @property
    def output_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(SnowflakeRevokeAccessOutput)
    
    @property
    def request_model(self) -> type[BaseModel]:
        return SnowflakeRevokeAccessInput
    
    @property
    def output_model(self) -> type[BaseModel]:
        return SnowflakeRevokeAccessOutput
    
    async def run(self, db: InMemoryDatabase, request: SnowflakeRevokeAccessInput) -> SnowflakeRevokeAccessOutput:
        """Revoke Snowflake access for an employee."""
        # Validate employee exists
        all_employees = db.get_all(Employee)
        employees = [e for e in all_employees if e.email == request.email]
        
        if not employees:
            raise Tool.ExecutionError(f"Employee not found: {request.email}")
        
        employee = employees[0]
        
        # Find all active access records with matching role
        all_access = db.get_all(SnowflakeAccess)
        matching_access = [
            a for a in all_access
            if a.employee_id == employee.id
            and a.warehouse_role == request.warehouse_role
            and a.is_active
        ]
        
        if not matching_access:
            raise Tool.ExecutionError(
                f"No active access found to revoke"
            )
        
        # Revoke all matching access records
        for access in matching_access:
            access.is_active = False
            db.update(access)
        
        return SnowflakeRevokeAccessOutput(
            revoked=True,
            revoked_at=FIXED_CURRENT_TIME.isoformat()
        )
