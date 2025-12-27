"""Actimize AML Platform - Check Access Tool."""

from pydantic import BaseModel, Field, ConfigDict
from typing import Dict, Any

from mcp_core import InMemoryDatabase, Tool
from mcp_core.utils.schema_utils import get_schema_without_refs
from mcp_tools_library.sandbox_neobank_support.main.models import (
    ActimizeAccess,
    Employee,
)


class ActimizeCheckAccessInput(BaseModel):
    """Input model for Actimize check access."""
    
    model_config = ConfigDict(extra='forbid')
    
    email: str = Field(..., description="Employee email address", examples=["john.smith@vdb.com"])


class ActimizeCheckAccessOutput(BaseModel):
    """Output model for Actimize check access."""
    
    model_config = ConfigDict(extra='forbid')
    
    has_access: bool = Field(..., description="Whether employee has active Actimize access")
    access_level: str | None = Field(None, description="Current access level if any")


class ActimizeCheckAccessTool(Tool):
    """Tool for verifying employee's Actimize access status."""
    
    @property
    def name(self) -> str:
        return "actimize_api_check_access"
    
    @property
    def description(self) -> str:
        return "Verify employee's Actimize access status. Checks whether an employee has access to the Actimize transaction monitoring system and returns their access level."
    
    @property
    def input_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(ActimizeCheckAccessInput)
    
    @property
    def output_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(ActimizeCheckAccessOutput)
    
    @property
    def request_model(self) -> type[BaseModel]:
        return ActimizeCheckAccessInput
    
    @property
    def output_model(self) -> type[BaseModel]:
        return ActimizeCheckAccessOutput
    
    async def run(self, db: InMemoryDatabase, request: ActimizeCheckAccessInput) -> ActimizeCheckAccessOutput:
        """Check Actimize access for an employee."""
        # Validate employee exists
        all_employees = db.get_all(Employee)
        employees = [e for e in all_employees if e.email == request.email]
        
        if not employees:
            raise Tool.ExecutionError(f"Employee not found: {request.email}")
        
        employee = employees[0]
        
        # Check for active access
        all_access = db.get_all(ActimizeAccess)
        active_access = [a for a in all_access if a.employee_id == employee.id and a.is_active]
        
        if active_access:
            return ActimizeCheckAccessOutput(
                has_access=True,
                access_level=active_access[0].access_level.value
            )
        else:
            return ActimizeCheckAccessOutput(
                has_access=False,
                access_level=None
            )