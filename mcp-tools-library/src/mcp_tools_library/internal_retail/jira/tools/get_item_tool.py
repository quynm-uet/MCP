from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

from mcp_core.db.database import InMemoryDatabase
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.jira.models import Item, TableName


class GetItemRequest(BaseModel):
    """Request model for get_item tool."""
    table: TableName = Field(
        ...,
        description="Target table name.",
        examples=[TableName.TICKETS],
    )
    id: str = Field(
        ...,
        description="Unique identifier of the record to retrieve.",
        examples=["TCK-12345"],
    )
    select: Optional[List[str]] = Field(
        default=None,
        description="Optional list of columns to return.",
        examples=[["ticket_id", "status", "summary"]],
    )


class GetItemResponse(BaseModel):
    """Response model for get_item tool."""
    item: Item = Field(
        ...,
        description="The retrieved item as key/value pairs.",
        examples=[
            {
                "dynamicProperties": {
                    "ticket_id": "TCK-12345",
                    "status": "Open",
                    "summary": "Linux VPN client request"
                }
            }
        ],
    )


class GetItemTool(Tool):
    """Retrieve a single item from a table by unique identifier."""

    @property
    def name(self) -> str:
        return "get_item"

    @property
    def description(self) -> str:
        return (
            "Reads one record from a specified table by its unique id. "
            "Optionally limit returned columns using 'select'."
        )

    @property
    def request_model(self):
        return GetItemRequest

    @property
    def output_model(self):
        return GetItemResponse

    async def run(self, db: InMemoryDatabase, request: GetItemRequest) -> GetItemResponse:
        """
        Retrieve a single record from the specified table by ID.
        Apply optional field selection if provided.
        """
        # Get table name value from enum
        table_name = request.table.value

        # Map table names (plural) to model names (singular)
        TABLE_TO_MODEL = {
            "Tickets": "Ticket",
            "Users": "User",
            "Comments": "Comment",
            "Watchers": "Watcher",
            "IssueLinks": "IssueLink",
            "Fulfillments": "Fulfillment",
            "Attachments": "Attachment",
        }

        model_name = TABLE_TO_MODEL.get(table_name, table_name)
        model_cls = next(
            (cls for cls in db._stem_to_model_cls.values() if cls.__name__.lower() == model_name.lower()),
            None,
        )
        if not model_cls:
            raise Tool.ExecutionError(f"Unknown table '{table_name}'")

        obj = db.get_by_id(model_cls, request.id)
        if not obj:
            raise Tool.ExecutionError(f"Item with id '{request.id}' not found in '{table_name}'")

        item_dict: Dict[str, Any] = obj.model_dump()

        normalized_dict: Dict[str, Any] = {}
        for key, value in item_dict.items():
            if key.startswith("pickup_window_"):
                dotted = key.replace("pickup_window_", "pickup_window.")
                normalized_dict[dotted] = value
            else:
                normalized_dict[key] = value

        if request.select:
            normalized_dict = {k: v for k, v in normalized_dict.items() if k in request.select}

        wrapped_item = Item(dynamicProperties=normalized_dict)
        return GetItemResponse(item=wrapped_item)
