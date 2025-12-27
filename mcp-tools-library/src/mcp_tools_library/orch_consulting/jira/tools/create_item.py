"""Create a new record in a specified table.

Creates a new item in the specified Jira table. Use to create new IT service tickets (hardware requests, 
incidents, access requests, facility issues) or register new hardware assets in inventory. Due dates are 
automatically calculated based on priority and SLA rules.
"""

from typing import Type, Union, Any
from datetime import datetime, timedelta, timezone
from pydantic import BaseModel, Field, ConfigDict, model_validator

from mcp_core import Tool, InMemoryDatabase
from ..models import (
    Ticket, 
    HardwareAsset, 
    TicketType, 
    TicketCategory, 
    TicketStatus, 
    Priority,
    TicketCreateInput,
    HardwareAssetCreateInput,
    TableName,
)

# Fixed current time for deterministic behavior
FIXED_CURRENT_TIME = datetime(2025, 11, 25, 10, 0, 0, tzinfo=timezone.utc)


class JiraCreateItemInput(BaseModel):
    """Input model for jira_create_item tool."""
    
    table: TableName = Field(
        ..., 
        description="Target table name: Tickets or HardwareAssets", 
        examples=["Tickets"]
    )
    item: Union[TicketCreateInput, HardwareAssetCreateInput] = Field(
        ..., 
        description="Fields for the new record. The structure depends on the table type.",
        examples=[{
            "ticket_type": "Service Request",
            "category": "Hardware",
            "summary": "New laptop request",
            "priority": "High"
        }]
    )
    
    @model_validator(mode='before')
    @classmethod
    def validate_item_based_on_table(cls, data: Any) -> Any:
        """Validate item type based on table value."""
        if isinstance(data, dict):
            table = data.get("table")
            item = data.get("item", {})
            
            if isinstance(table, str):
                table_enum = TableName(table) if table in [e.value for e in TableName] else None
            else:
                table_enum = table
            
            if table_enum == TableName.TICKETS:
                try:
                    TicketCreateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid TicketCreateInput: {e}")
            elif table_enum == TableName.HARDWARE_ASSETS:
                try:
                    HardwareAssetCreateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid HardwareAssetCreateInput: {e}")
        
        return data


class JiraCreateItemOutput(BaseModel):
    """Output model for jira_create_item tool."""
    
    model_config = ConfigDict(extra='forbid')
    
    id: str = Field(..., description="Unique identifier of the created item")


class JiraCreateItem(Tool):
    """Create a new record in a specified table."""
    
    @property
    def name(self) -> str:
        return "create_item"
    
    @property
    def description(self) -> str:
        return "Create a new record in a Jira table"
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return JiraCreateItemInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return JiraCreateItemOutput
    
    async def run(self, db: InMemoryDatabase, request: JiraCreateItemInput) -> JiraCreateItemOutput:
        """Execute the tool logic."""
        if request.table == TableName.TICKETS:
            return await self._create_ticket(db, request.item)
        elif request.table == TableName.HARDWARE_ASSETS:
            return await self._create_hardware_asset(db, request.item)
        else:
            raise Tool.ExecutionError(f"Unknown table: {request.table}. Valid tables: Tickets, HardwareAssets")
    
    async def _create_ticket(self, db: InMemoryDatabase, item: Union[TicketCreateInput, Any]) -> JiraCreateItemOutput:
        """Create a new ticket."""
        # Generate sequential ticket ID
        all_tickets = db.get_all(Ticket)
        ticket_num = len(all_tickets) + 10001  # Start from ITSM-10001
        ticket_id = f"ITSM-{ticket_num}"
        
        # Convert item to dict
        item_data = item.model_dump(exclude_unset=True) if isinstance(item, BaseModel) else item
        
        # Calculate due date based on priority (SLA rules)
        priority = item_data.get("priority", Priority.MEDIUM)
        if isinstance(priority, str):
            priority = Priority(priority)
        
        if priority == Priority.CRITICAL:
            due_days = 1
        elif priority == Priority.HIGH:
            due_days = 3
        elif priority == Priority.MEDIUM:
            due_days = 7
        else:  # Low
            due_days = 14
        
        due_date = (FIXED_CURRENT_TIME + timedelta(days=due_days)).strftime("%Y-%m-%d")
        
        # Set default status if not provided
        status = item_data.get("status", TicketStatus.OPEN)
        if isinstance(status, str):
            status = TicketStatus(status)
        
        # Convert string values to enums
        ticket_type = item_data.get("ticket_type")
        if isinstance(ticket_type, str):
            ticket_type = TicketType(ticket_type)
        
        category = item_data.get("category")
        if category and isinstance(category, str):
            category = TicketCategory(category)
        
        # Create ticket with provided and generated fields
        ticket_data = {
            "ticket_id": ticket_id,
            "ticket_type": ticket_type,
            "category": category,
            "project": item_data.get("project", "ITSM"),
            "summary": item_data.get("summary"),
            "description": item_data.get("description"),
            "priority": priority,
            "requester_employee_id": item_data.get("requester_employee_id"),
            "assigned_to": item_data.get("assigned_to"),
            "status": status,
            "due_date": item_data.get("due_date", due_date),
            "labels": item_data.get("labels"),
            "completed_date": item_data.get("completed_date"),
            "depends_on": item_data.get("depends_on"),
            "resolution_description": item_data.get("resolution_description"),
            "updated_at": FIXED_CURRENT_TIME.isoformat()
        }
        
        ticket = Ticket(**ticket_data)
        db.create(ticket)
        
        return JiraCreateItemOutput(id=ticket_id)
    
    async def _create_hardware_asset(self, db: InMemoryDatabase, item: Union[HardwareAssetCreateInput, Any]) -> JiraCreateItemOutput:
        """Create a new hardware asset."""
        # Generate sequential asset ID
        all_assets = db.get_all(HardwareAsset)
        asset_num = len(all_assets) + 1
        asset_id = f"ASSET-{asset_num:05d}"
        
        # Convert item to dict
        item_data = item.model_dump(exclude_unset=True) if isinstance(item, BaseModel) else item
        
        # Create asset with provided and generated fields
        asset_data = {
            "asset_id": asset_id,
            "serial_number": item_data.get("serial_number"),
            "asset_tag": item_data.get("asset_tag"),
            "model": item_data.get("model"),
            "purchase_date": item_data.get("purchase_date"),
            "warranty_expiration": item_data.get("warranty_expiration"),
            "assigned_to_employee_id": item_data.get("assigned_to_employee_id")
        }
        
        asset = HardwareAsset(**asset_data)
        db.create(asset)
        
        return JiraCreateItemOutput(id=asset_id)
