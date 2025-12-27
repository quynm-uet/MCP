"""Update one or more fields in an existing record.

Updates an existing item in the specified Jira table. Use to change ticket status, reassign tickets to 
different IT staff, update priorities, add resolution descriptions, or change hardware asset assignments. 
Common workflows: Open→In Progress→Resolved→Closed for tickets, assigning/unassigning hardware assets.
"""

from typing import Type, Dict, Union, List
from datetime import datetime, timezone
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool, InMemoryDatabase
from ..models import Ticket, HardwareAsset, TicketType, TicketCategory, TicketStatus, Priority, TableName

# Fixed current time for deterministic behavior
FIXED_CURRENT_TIME = datetime(2025, 11, 25, 10, 0, 0, tzinfo=timezone.utc)


class JiraUpdateItemInput(BaseModel):
    """Input model for jira_update_item tool."""
    
    table: TableName = Field(
        ..., 
        description="Target table name: Tickets or HardwareAssets", 
        examples=["Tickets"]
    )
    id: str = Field(
        ..., 
        description="Unique identifier of the record to update", 
        examples=["ITSM-12345"]
    )
    item: Dict[str, Union[str, int, float, bool, List, None]] = Field(
        ..., 
        description="Fields to update with new values", 
        examples=[{"status": "Resolved", "resolution_description": "Issue resolved"}]
    )


class JiraUpdateItemOutput(BaseModel):
    """Output model for jira_update_item tool."""
    
    model_config = ConfigDict(extra='forbid')
    
    success: bool = Field(..., description="Whether the update was successful")


class JiraUpdateItem(Tool):
    """Update one or more fields in an existing record."""
    
    @property
    def name(self) -> str:
        return "update_item"
    
    @property
    def description(self) -> str:
        return "Update one or more fields in an existing Jira record"
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return JiraUpdateItemInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return JiraUpdateItemOutput
    
    async def run(self, db: InMemoryDatabase, request: JiraUpdateItemInput) -> JiraUpdateItemOutput:
        """Execute the tool logic."""
        if request.table == TableName.TICKETS:
            return await self._update_ticket(db, request.id, request.item)
        elif request.table == TableName.HARDWARE_ASSETS:
            return await self._update_hardware_asset(db, request.id, request.item)
        else:
            raise Tool.ExecutionError(f"Unknown table: {request.table}. Valid tables: Tickets, HardwareAssets")
    
    async def _update_ticket(self, db: InMemoryDatabase, ticket_id: str, item: Dict) -> JiraUpdateItemOutput:
        """Update a ticket."""
        # Find the ticket
        all_tickets = db.get_all(Ticket)
        ticket = None
        for t in all_tickets:
            if t.ticket_id == ticket_id:
                ticket = t
                break
        
        if not ticket:
            raise Tool.ExecutionError(f"Ticket not found: {ticket_id}")
        
        # Merge the update fields into the current ticket
        ticket_dict = ticket.model_dump()
        for key, value in item.items():
            if key == "ticket_type" and isinstance(value, str):
                ticket_dict[key] = TicketType(value)
            elif key == "category" and isinstance(value, str):
                ticket_dict[key] = TicketCategory(value)
            elif key == "status" and isinstance(value, str):
                ticket_dict[key] = TicketStatus(value)
            elif key == "priority" and isinstance(value, str):
                ticket_dict[key] = Priority(value)
            else:
                ticket_dict[key] = value
        
        # Update updated_at timestamp
        ticket_dict["updated_at"] = FIXED_CURRENT_TIME.isoformat()
        
        # Create updated ticket with merged data
        updated_ticket = Ticket(**ticket_dict)
        
        # Update in database
        db.update(updated_ticket)
        
        return JiraUpdateItemOutput(success=True)
    
    async def _update_hardware_asset(self, db: InMemoryDatabase, asset_id: str, item: Dict) -> JiraUpdateItemOutput:
        """Update a hardware asset."""
        # Find the asset
        all_assets = db.get_all(HardwareAsset)
        asset = None
        for a in all_assets:
            if a.asset_id == asset_id:
                asset = a
                break
        
        if not asset:
            raise Tool.ExecutionError(f"Hardware asset not found: {asset_id}")
        
        # Merge the update fields into the current asset
        asset_dict = asset.model_dump()
        for key, value in item.items():
            asset_dict[key] = value
        
        # Create updated asset with merged data
        updated_asset = HardwareAsset(**asset_dict)
        
        # Update in database
        db.update(updated_asset)
        
        return JiraUpdateItemOutput(success=True)
