"""Retrieve a single record from Avature ATS by unique identifier.

Reads one record from a specified Avature table by its unique ID. Use to get candidate details, 
job requisition information, or personal contact info.
"""

from typing import Union, Type
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool, InMemoryDatabase
from ..models import Candidate, CandidatePersonalInfo, JobRequisition


class AvatureGetItemInput(BaseModel):
    """Input model for avature_get_item tool."""
    
    table: str = Field(..., description="Target table name: Candidates, CandidatePersonalInfo, or JobRequisitions", examples=["Candidates"])
    id: str = Field(..., description="Unique identifier of the record", examples=["CAND-00001"])


class AvatureGetItemOutput(BaseModel):
    """Output model for avature_get_item tool."""
    
    model_config = ConfigDict(extra='forbid')
    
    item: Union[Candidate, CandidatePersonalInfo, JobRequisition] = Field(..., description="The retrieved item from specified table")


class AvatureGetItem(Tool):
    """Retrieve a single record from Avature ATS by unique identifier."""
    
    # Mapping of table names to model classes
    TABLE_MODELS = {
        "Candidates": Candidate,
        "CandidatePersonalInfo": CandidatePersonalInfo,
        "JobRequisitions": JobRequisition,
    }
    
    @property
    def name(self) -> str:
        return "get_item"
    
    @property
    def description(self) -> str:
        return "Retrieve a single record from Avature ATS by unique identifier"
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return AvatureGetItemInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return AvatureGetItemOutput
    
    async def run(self, db: InMemoryDatabase, request: AvatureGetItemInput) -> AvatureGetItemOutput:
        """Execute the tool logic."""
        # Validate table name
        if request.table not in self.TABLE_MODELS:
            raise Tool.ExecutionError(
                f"Invalid table name: {request.table}. "
                f"Valid tables are: {', '.join(self.TABLE_MODELS.keys())}"
            )
        
        # Get the model class for this table
        model_class = self.TABLE_MODELS[request.table]
        
        # Get all items from the table
        all_items = db.get_all(model_class)
        
        # Find the item with matching ID
        item = None
        for record in all_items:
            if record.get_id() == request.id:
                item = record
                break
        
        if not item:
            raise Tool.ExecutionError(
                f"Item not found in table {request.table} with id: {request.id}"
            )
        
        return AvatureGetItemOutput(item=item)
