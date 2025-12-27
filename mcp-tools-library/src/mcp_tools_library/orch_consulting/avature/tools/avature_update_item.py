"""Update one or more fields in an existing Avature ATS record.

Updates an existing item in the specified Avature table. Use to move candidates to new stages, 
update escalation flags, change assigned recruiters, or modify job requisition details. 
Cannot create new records.
"""

from typing import Type, Dict, Union
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool, InMemoryDatabase
from ..models import Candidate, CandidatePersonalInfo, JobRequisition


class AvatureUpdateItemInput(BaseModel):
    """Input model for avature_update_item tool."""
    
    table: str = Field(..., description="Target table name: Candidates, CandidatePersonalInfo, or JobRequisitions", examples=["Candidates"])
    id: str = Field(..., description="Unique identifier of the record to update", examples=["CAND-00001"])
    item: Dict[str, Union[str, int, float, bool, None]] = Field(..., description="Fields to update with new values. Only include fields that should be changed.", examples=[{"current_stage": "Offer Accepted"}])


class AvatureUpdateItemOutput(BaseModel):
    """Output model for avature_update_item tool."""
    
    model_config = ConfigDict(extra='forbid')
    
    success: bool = Field(..., description="Whether the update was successful")


class AvatureUpdateItem(Tool):
    """Update one or more fields in an existing Avature ATS record."""
    
    # Mapping of table names to model classes
    TABLE_MODELS = {
        "Candidates": Candidate,
        "CandidatePersonalInfo": CandidatePersonalInfo,
        "JobRequisitions": JobRequisition,
    }
    
    @property
    def name(self) -> str:
        return "update_item"
    
    @property
    def description(self) -> str:
        return "Update one or more fields in an existing Avature ATS record"
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return AvatureUpdateItemInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return AvatureUpdateItemOutput
    
    async def run(self, db: InMemoryDatabase, request: AvatureUpdateItemInput) -> AvatureUpdateItemOutput:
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
        
        # Update the item with new values
        item_dict = item.model_dump()
        item_dict.update(request.item)
        
        # Create updated model instance
        updated_item = model_class.model_validate(item_dict)
        
        # Update in database
        db.update(updated_item)
        
        return AvatureUpdateItemOutput(success=True)
