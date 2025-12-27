"""Quantivate Compliance Case Management - Validate Case ID Tool."""

from pydantic import BaseModel, Field, ConfigDict
from typing import Dict, Any, Optional

from mcp_core import InMemoryDatabase, Tool
from mcp_core.utils.schema_utils import get_schema_without_refs
from mcp_tools_library.sandbox_neobank_support.main.models import ComplianceCase


class QuantivateValidateCaseInput(BaseModel):
    """Input model for Quantivate case validation."""
    
    model_config = ConfigDict(extra='forbid')
    
    case_id: str = Field(..., description="Compliance case ID to validate", examples=["QNT-20251201"])


class QuantivateValidateCaseOutput(BaseModel):
    """Output model for Quantivate case validation."""
    
    model_config = ConfigDict(extra='forbid')
    
    is_valid: bool = Field(..., description="Whether the case ID is valid")
    case_type: Optional[str] = Field(None, description="Type of compliance case")
    status: Optional[str] = Field(None, description="Current case status")


class QuantivateValidateCaseTool(Tool):
    """Tool for validating Quantivate compliance case IDs."""
    
    @property
    def name(self) -> str:
        return "quantivate_api_validate_case_id"
    
    @property
    def description(self) -> str:
        return "Validate a Quantivate compliance case ID and retrieve case details. Returns case type and status if the case exists in the system."
    
    @property
    def input_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(QuantivateValidateCaseInput)
    
    @property
    def output_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(QuantivateValidateCaseOutput)
    
    @property
    def request_model(self) -> type[BaseModel]:
        return QuantivateValidateCaseInput
    
    @property
    def output_model(self) -> type[BaseModel]:
        return QuantivateValidateCaseOutput
    
    async def run(self, db: InMemoryDatabase, request: QuantivateValidateCaseInput) -> QuantivateValidateCaseOutput:
        """Validate compliance case ID and return details."""
        # Search for case by ID
        all_cases = db.get_all(ComplianceCase)
        cases = [c for c in all_cases if c.id == request.case_id]
        
        if cases:
            case = cases[0]
            return QuantivateValidateCaseOutput(
                is_valid=True,
                case_type=case.case_type.value,
                status=case.status.value
            )
        else:
            return QuantivateValidateCaseOutput(
                is_valid=False,
                case_type=None,
                status=None
            )
