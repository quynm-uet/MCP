"""Get a single item from Dataverse table by ID or filter.

Retrieve a specific client portal access record by its unique ID or 
by filtering on other fields. Supports field selection to return only 
specific columns.
"""

from typing import Optional, Type, Dict, Union
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool, InMemoryDatabase
from ..models import ClientPortalAccess


class GetItemInput(BaseModel):
    """Input model for get_item tool."""
    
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
        description="Filter object to identify the record (alternative to 'id'). Example: {'contact_email': 'user@example.com'}",
        examples=[{"contact_email": "john.smith@clientcorp.com"}]
    )
    select: Optional[str] = Field(
        None,
        alias="$select",
        description="Comma-separated list of column unique names to return.",
        examples=["access_id,contact_email,status"]
    )
    
    model_config = ConfigDict(populate_by_name=True)


class GetItemOutput(BaseModel):
    """Output model for get_item tool."""
    
    model_config = ConfigDict(extra='forbid')
    
    item: Dict[str, Union[str, int, float, bool, None]] = Field(
        ...,
        description="The requested item with all or selected fields."
    )


class GetItem(Tool):
    """Tool for retrieving a single item from Dataverse table."""
    
    @property
    def name(self) -> str:
        return "get_item"
    
    @property
    def description(self) -> str:
        return (
            "Retrieve a specific client portal access record by its unique ID or by filtering "
            "on other fields. Returns the full record or selected fields. Useful for checking "
            "access status, viewing grant details, or verifying revocation information for a "
            "specific client contact."
        )
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return GetItemInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return GetItemOutput
    
    async def run(self, db: InMemoryDatabase, request: GetItemInput) -> GetItemOutput:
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
        
        # Find the item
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
        
        # Convert to dict
        result_item = target_item.model_dump()
        
        # Apply field selection if requested
        if request.select:
            fields = [f.strip() for f in request.select.split(',')]
            # Always include primary key
            if "access_id" not in fields:
                fields.append("access_id")
            result_item = {k: v for k, v in result_item.items() if k in fields}
        
        return GetItemOutput(item=result_item)
