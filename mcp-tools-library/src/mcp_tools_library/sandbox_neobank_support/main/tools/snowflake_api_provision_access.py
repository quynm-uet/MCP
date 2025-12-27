"""Snowflake Data Warehouse - Provision Access Tool."""

from datetime import datetime, timezone
from pydantic import BaseModel, Field, ConfigDict
from typing import Dict, Any, Optional

from mcp_core import InMemoryDatabase, Tool
from mcp_core.utils.schema_utils import get_schema_without_refs
from mcp_tools_library.sandbox_neobank_support.main.models import (
    SnowflakeAccess,
    Employee,
    SnowflakeWarehouseRole,
)

# Fixed timestamp for deterministic testing
FIXED_CURRENT_TIME = datetime(2025, 12, 18, 10, 0, 0, tzinfo=timezone.utc)


class SnowflakeProvisionAccessInput(BaseModel):
    """Input model for Snowflake access provisioning."""
    
    model_config = ConfigDict(extra='forbid')
    
    email: str = Field(..., description="Employee email address", examples=["john.smith@vdb.com"])
    warehouse_role: SnowflakeWarehouseRole = Field(..., description="Snowflake warehouse role: read_only, analyst, data_engineer, admin", examples=["analyst"])
    database_name: Optional[str] = Field(None, description="Specific database to grant access to", examples=["CUSTOMER_DATA"])
    is_temporary: bool = Field(False, description="Whether this is temporary access", examples=[False])
    expires_at: Optional[str] = Field(None, description="Expiration date in ISO 8601 format", examples=["2025-12-25T00:00:00+00:00"])


class SnowflakeProvisionAccessOutput(BaseModel):
    """Output model for Snowflake access provisioning."""
    
    model_config = ConfigDict(extra='forbid')
    
    snowflake_access_id: str = Field(..., description="Unique identifier for the access record (format: SNF-########)")
    granted_at: str = Field(..., description="Timestamp when access was granted in ISO 8601 format")


class SnowflakeProvisionAccessTool(Tool):
    """Tool for provisioning Snowflake warehouse access."""
    
    @property
    def name(self) -> str:
        return "snowflake_api_provision_access"
    
    @property
    def description(self) -> str:
        return "Grant Snowflake data warehouse access to an employee. Supports role-based access control with optional database-specific permissions and temporary access with expiration."
    
    @property
    def input_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(SnowflakeProvisionAccessInput)
    
    @property
    def output_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(SnowflakeProvisionAccessOutput)
    
    @property
    def request_model(self) -> type[BaseModel]:
        return SnowflakeProvisionAccessInput
    
    @property
    def output_model(self) -> type[BaseModel]:
        return SnowflakeProvisionAccessOutput
    
    async def run(self, db: InMemoryDatabase, request: SnowflakeProvisionAccessInput) -> SnowflakeProvisionAccessOutput:
        """Provision Snowflake access for an employee."""
        # Validate employee exists
        all_employees = db.get_all(Employee)
        employees = [e for e in all_employees if e.email == request.email]
        
        if not employees:
            raise Tool.ExecutionError(f"Employee not found: {request.email}")
        
        employee = employees[0]
        
        # Check for duplicate active access with same role and database
        all_access = db.get_all(SnowflakeAccess)
        existing_access = [
            a for a in all_access 
            if a.employee_id == employee.id 
            and a.warehouse_role == request.warehouse_role
            and a.database_name == request.database_name
            and a.is_active
        ]
        
        if existing_access:
            db_info = f" for database {request.database_name}" if request.database_name else ""
            raise Tool.ExecutionError(
                f"Employee already has active {request.warehouse_role} access{db_info}"
            )
        
        # Parse expiration date if provided
        expires_at = None
        if request.expires_at:
            try:
                expires_at = datetime.fromisoformat(request.expires_at)
            except ValueError:
                raise Tool.ExecutionError("Invalid expires_at format. Use ISO 8601 format")
        
        # Generate access ID with SNF- prefix (deterministic)
        next_id = len(all_access) + 1
        access_id = f"SNF-{next_id:08d}"
        
        # Create new access record
        new_access = SnowflakeAccess(
            id=access_id,
            employee_id=employee.id,
            warehouse_role=request.warehouse_role,
            database_name=request.database_name,
            is_temporary=request.is_temporary,
            expires_at=expires_at,
            is_active=True,
            granted_at=FIXED_CURRENT_TIME
        )
        
        db.create(new_access)
        
        return SnowflakeProvisionAccessOutput(
            snowflake_access_id=access_id,
            granted_at=FIXED_CURRENT_TIME.isoformat()
        )
