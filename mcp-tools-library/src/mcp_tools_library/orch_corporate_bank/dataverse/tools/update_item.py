"""Update an existing item in Dataverse table.

Update one or more fields for a client portal access record. Identify the target 
via 'id' (primary key) or 'filter'. Provide only the fields to update in 'item' object. 
Typically used for status changes (suspend, revoke, reactivate) or updating revocation details.
"""

from typing import Optional, Type, Dict, Union
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool, InMemoryDatabase
from ..models import ClientPortalAccess


class UpdateItemInput(BaseModel):
    """Input model for update_item tool."""
    
    table: str = Field(
        ...,
        description="Target table name (ClientPortalAccess).",
        examples=["ClientPortalAccess"]
    )
    id: Optional[str] = Field(
        None,
        description="Unique identifier of the record (access_id). Alternative to 'filter'.",
        examples=["ACC-00001"]
    )
    filter: Optional[Dict[str, str]] = Field(
        None,
        description="Filter identifying the record to update (alternative to 'id').",
        examples=[{"contact_email": "john.smith@clientcorp.com"}, {"client_id": "CLI-00123"}]
    )
    item: Dict[str, Union[str, int, float, bool, None]] = Field(
        ...,
        description="Fields to update on the record.",
        examples=[{"status": "Revoked", "revoked_reason": "Security policy violation"}, {"access_level": "ReadOnly"}]
    )


class UpdateItemOutput(BaseModel):
    """Output model for update_item tool."""
    
    model_config = ConfigDict(extra='forbid')
    
    success: bool = Field(..., description="Whether the update was successful")


class UpdateItem(Tool):
    """Update one or more fields for a record in Dataverse table."""
    
    @property
    def name(self) -> str:
        return "update_item"
    
    @property
    def description(self) -> str:
        return (
            "Update one or more fields for a client portal access record. "
            "Commonly used for: (1) revoking access (update status, revoked_by, revoked_at, revoked_reason), "
            "(2) suspending access temporarily, (3) reactivating suspended access, "
            "(4) changing access level or system scope."
        )
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return UpdateItemInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return UpdateItemOutput
    
    async def run(self, db: InMemoryDatabase, request: UpdateItemInput) -> UpdateItemOutput:
        """Execute the tool logic."""
        # Validate that either id or filter is provided, but not both
        if not request.id and not request.filter:
            raise Tool.ExecutionError("Either 'id' or 'filter' must be provided")
        
        if request.id and request.filter:
            raise Tool.ExecutionError("Cannot provide both 'id' and 'filter' - choose one")
        
        # Validate table name
        if request.table != "ClientPortalAccess":
            raise Tool.ExecutionError(f"Unknown table: {request.table}")
        
        # Get all items
        all_items = db.get_all(ClientPortalAccess)
        
        # Find the item to update
        target_item = None
        if request.id:
            # Search by primary key
            for item in all_items:
                if item.get_id() == request.id:
                    target_item = item
                    break
        else:
            # Search by filter criteria
            for item in all_items:
                match = True
                for key, value in request.filter.items():
                    item_value = getattr(item, key, None)
                    # Handle enum comparison
                    if hasattr(item_value, 'value'):
                        item_value = item_value.value
                    if item_value != value:
                        match = False
                        break
                if match:
                    target_item = item
                    break
        
        if not target_item:
            criteria = f"id={request.id}" if request.id else f"filter={request.filter}"
            raise Tool.ExecutionError(f"No item found in {request.table} with {criteria}")
        
        # Update the item fields
        item_dict = target_item.model_dump()
        for key, value in request.item.items():
            if key in item_dict:
                item_dict[key] = value
        
        # Create updated instance and save to database
        updated_item = ClientPortalAccess(**item_dict)
        db.update(updated_item)
        
        return UpdateItemOutput(success=True)
