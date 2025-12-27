"""Quantivate Compliance Case Management - Check Access Tool."""

from pydantic import BaseModel, Field, ConfigDict
from typing import Dict, Any

from mcp_core import InMemoryDatabase, Tool
from mcp_core.utils.schema_utils import get_schema_without_refs
from mcp_tools_library.sandbox_neobank_support.main.models import (
    QuantivateAccess,
    Employee,
)


class QuantivateCheckAccessInput(BaseModel):
    """Input model for Quantivate check access."""
    
    model_config = ConfigDict(extra='forbid')
    
    email: str = Field(..., description="Employee email address", examples=["john.smith@vdb.com"])


class QuantivateCheckAccessOutput(BaseModel):
    """Output model for Quantivate check access."""
    
    model_config = ConfigDict(extra='forbid')
    
    has_access: bool = Field(..., description="Whether employee has active Quantivate access")
    role: str | None = Field(None, description="Current role if any")


class QuantivateCheckAccessTool(Tool):
    """Tool for verifying employee's Quantivate access status."""
    
    @property
    def name(self) -> str:
        return "quantivate_api_check_access"
    
    @property
    def description(self) -> str:
        return "Verify employee's Quantivate access status. Checks whether an employee has access to the Quantivate case management system and returns their role."
    
    @property
    def input_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(QuantivateCheckAccessInput)
    
    @property
    def output_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(QuantivateCheckAccessOutput)
    
    @property
    def request_model(self) -> type[BaseModel]:
        return QuantivateCheckAccessInput
    
    @property
    def output_model(self) -> type[BaseModel]:
        return QuantivateCheckAccessOutput
    
    async def run(self, db: InMemoryDatabase, request: QuantivateCheckAccessInput) -> QuantivateCheckAccessOutput:
        """Check Quantivate access for an employee."""
        # Validate employee exists
        all_employees = db.get_all(Employee)
        employees = [e for e in all_employees if e.email == request.email]
        
        if not employees:
            raise Tool.ExecutionError(f"Employee not found: {request.email}")
        
        employee = employees[0]
        
        # Check for active access
        all_access = db.get_all(QuantivateAccess)
        active_access = [a for a in all_access if a.employee_id == employee.id and a.is_active]
        
        if active_access:
            return QuantivateCheckAccessOutput(
                has_access=True,
                role=active_access[0].role
            )
        else:
            return QuantivateCheckAccessOutput(
                has_access=False,
                role=None
            )
