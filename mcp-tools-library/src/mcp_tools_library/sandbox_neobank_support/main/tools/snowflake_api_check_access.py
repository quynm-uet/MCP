"""Snowflake Data Warehouse - Check Access Tool."""

from pydantic import BaseModel, Field, ConfigDict
from typing import Dict, Any, List

from mcp_core import InMemoryDatabase, Tool
from mcp_core.utils.schema_utils import get_schema_without_refs
from mcp_tools_library.sandbox_neobank_support.main.models import (
    SnowflakeAccess,
    Employee,
)


class SnowflakeCheckAccessInput(BaseModel):
    """Input model for Snowflake access check."""
    
    model_config = ConfigDict(extra='forbid')
    
    email: str = Field(..., description="Employee email address", examples=["john.smith@vdb.com"])


class SnowflakeAccessRecord(BaseModel):
    """Single Snowflake access record."""
    
    model_config = ConfigDict(extra='forbid')
    
    access_id: str = Field(..., description="Unique access identifier")
    warehouse_role: str = Field(..., description="Snowflake warehouse role")
    database_name: str | None = Field(None, description="Specific database access")
    is_temporary: bool = Field(..., description="Whether this is temporary access")
    expires_at: str | None = Field(None, description="Expiration timestamp")
    granted_at: str = Field(..., description="When access was granted")


class SnowflakeCheckAccessOutput(BaseModel):
    """Output model for Snowflake access check."""
    
    model_config = ConfigDict(extra='forbid')
    
    access_records: List[SnowflakeAccessRecord] = Field(..., description="List of active access records")


class SnowflakeCheckAccessTool(Tool):
    """Tool for checking employee's Snowflake access."""
    
    @property
    def name(self) -> str:
        return "snowflake_api_check_access"
    
    @property
    def description(self) -> str:
        return "Check employee's Snowflake data warehouse access. Returns all active access records including roles, databases, and expiration details."
    
    @property
    def input_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(SnowflakeCheckAccessInput)
    
    @property
    def output_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(SnowflakeCheckAccessOutput)
    
    @property
    def request_model(self) -> type[BaseModel]:
        return SnowflakeCheckAccessInput
    
    @property
    def output_model(self) -> type[BaseModel]:
        return SnowflakeCheckAccessOutput
    
    async def run(self, db: InMemoryDatabase, request: SnowflakeCheckAccessInput) -> SnowflakeCheckAccessOutput:
        """Check Snowflake access for an employee."""
        # Validate employee exists
        all_employees = db.get_all(Employee)
        employees = [e for e in all_employees if e.email == request.email]
        
        if not employees:
            raise Tool.ExecutionError(f"Employee not found: {request.email}")
        
        employee = employees[0]
        
        # Get all active access records
        all_access = db.get_all(SnowflakeAccess)
        active_access = [a for a in all_access if a.employee_id == employee.id and a.is_active]
        
        # Convert to output format
        access_records = [
            SnowflakeAccessRecord(
                access_id=access.id,
                warehouse_role=access.warehouse_role,
                database_name=access.database_name,
                is_temporary=access.is_temporary,
                expires_at=access.expires_at.isoformat() if access.expires_at else None,
                granted_at=access.granted_at.isoformat()
            )
            for access in active_access
        ]
        
        return SnowflakeCheckAccessOutput(access_records=access_records)
