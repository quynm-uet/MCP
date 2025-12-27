from typing import Any, List, Optional, Union
from pydantic import BaseModel, Field, ValidationError, model_validator
from mcp_core.db.database import InMemoryDatabase
from mcp_core.tool import Tool
from ..models import (
    TableName,
    TicketUpdateInput,
    UserUpdateInput,
    CommentUpdateInput,
    IssueLinkUpdateInput,
    FulfillmentUpdateInput,
    AttachmentUpdateInput,
    TicketFilter,
    UserFilter,
    CommentFilter,
    WatcherFilter,
    IssueLinkFilter,
    FulfillmentFilter,
    AttachmentFilter,
    TicketCategoryEnum,
    TicketTypeEnum,
    TicketPriorityEnum,
    TicketStatusEnum,
)

ENUM_MAP = {
    "category": TicketCategoryEnum,
    "issue_type": TicketTypeEnum,
    "priority": TicketPriorityEnum,
    "status": TicketStatusEnum,
}


class UpdateItemRequest(BaseModel):
    """Request model for update_item tool."""
    table: TableName = Field(
        ...,
        description="Target table name (e.g., 'Tickets').",
        examples=["Tickets"],
    )
    filter: Optional[Union[
        TicketFilter,
        UserFilter,
        CommentFilter,
        WatcherFilter,
        IssueLinkFilter,
        FulfillmentFilter,
        AttachmentFilter,
    ]] = Field(
        default=None,
        description="Filter identifying the record to update. The structure depends on the table type.",
        examples=[{"ticket_id": "TCK-20001"}],
    )
    id: Optional[str] = Field(
        default=None,
        description="Unique identifier of the record (alternative to 'filter').",
        examples=["TCK-028"],
    )
    item: Union[
        TicketUpdateInput,
        UserUpdateInput,
        CommentUpdateInput,
        IssueLinkUpdateInput,
        FulfillmentUpdateInput,
        AttachmentUpdateInput,
    ] = Field(
        ...,
        description="Fields to update on the record. The structure depends on the table type.",
        examples=[{"status": "In Progress"}],
    )

    @model_validator(mode='before')
    @classmethod
    def validate_item_based_on_table(cls, data: Any) -> Any:
        """Validate item type based on table value."""
        if isinstance(data, dict):
            table = data.get("table")
            item = data.get("item", {})

            # Filter out None values from item - None means "don't update this field"
            if isinstance(item, dict):
                item = {k: v for k, v in item.items() if v is not None}
                # Update data with filtered item
                data["item"] = item

            if isinstance(table, str):
                table_enum = TableName(table) if table in [e.value for e in TableName] else None
            else:
                table_enum = table

            if table_enum == TableName.TICKETS:
                try:
                    TicketUpdateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid TicketUpdateInput: {e}")
            elif table_enum == TableName.USERS:
                try:
                    UserUpdateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid UserUpdateInput: {e}")
            elif table_enum == TableName.COMMENTS:
                try:
                    CommentUpdateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid CommentUpdateInput: {e}")
            elif table_enum == TableName.WATCHERS:
                raise ValueError("Watchers table does not support updates")
            elif table_enum == TableName.ISSUE_LINKS:
                try:
                    IssueLinkUpdateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid IssueLinkUpdateInput: {e}")
            elif table_enum == TableName.FULFILLMENTS:
                try:
                    FulfillmentUpdateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid FulfillmentUpdateInput: {e}")
            elif table_enum == TableName.ATTACHMENTS:
                try:
                    AttachmentUpdateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid AttachmentUpdateInput: {e}")

        return data


class UpdateItemResponse(BaseModel):
    """Empty response model for update_item."""
    result: List[Any] = Field(default_factory=list, description="Empty list result to align with spec.")


class UpdateItemTool(Tool):
    """Update one or more fields for a record in a table."""

    @property
    def name(self) -> str:
        return "update_item"

    @property
    def description(self) -> str:
        return (
            "Updates an existing item. Identify the target via 'filter' or 'id'. "
            "Provide the fields to update in 'item'."
        )

    @property
    def request_model(self):
        return UpdateItemRequest

    @property
    def output_model(self):
        return UpdateItemResponse

    async def run(self, db: InMemoryDatabase, request: UpdateItemRequest) -> UpdateItemResponse:
        """Update an existing record in the specified table."""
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
            (
                cls
                for cls, stem in db._model_cls_to_stem.items()
                if cls.__name__.lower() == model_name.lower()
            ),
            None,
        )
        if not model_cls:
            raise Tool.ExecutionError(f"Unknown table '{table_name}'")

        id_field = next(
            (f for f in model_cls.model_fields.keys() if f.endswith("_id")),
            "id",
        )

        target_id = None
        if request.id:
            target_id = request.id
        elif request.filter:
            filter_dict = request.filter.model_dump(exclude_unset=True)
            if id_field in filter_dict:
                target_id = filter_dict[id_field]

        if not target_id:
            raise Tool.ExecutionError("Either 'id' or 'filter' with id field must be provided")

        existing_item = db.get_by_id(model_cls, target_id)

        if not existing_item:
            raise Tool.ExecutionError(f"Item with ID '{target_id}' not found in {table_name}")

        existing_data = existing_item.model_dump()
        item_data = request.item.model_dump(exclude_unset=True)
        # Filter out None values - None means "don't update this field"
        item_data = {k: v for k, v in item_data.items() if v is not None}

        # If no fields to update after filtering None values, return success
        if not item_data:
            return UpdateItemResponse()

        updated_data = {**existing_data, **item_data}

        # Validate enum values for Tickets table
        if table_name.lower() == "tickets":
            for field_name, enum_cls in ENUM_MAP.items():
                if field_name in updated_data:
                    value = updated_data[field_name]
                    try:
                        enum_cls(value)
                    except ValueError:
                        allowed = [e.value for e in enum_cls]
                        raise Tool.ExecutionError(
                            f"Invalid value '{value}' for field '{field_name}'. "
                            f"Allowed values: {allowed}"
                        )

        try:
            updated_obj = model_cls(**updated_data)
        except (ValidationError, ValueError) as e:
            raise Tool.ExecutionError(f"Validation failed: {str(e)}")
        except Exception as e:
            raise Tool.ExecutionError(f"Unexpected error: {e}")

        db.update(updated_obj)

        return UpdateItemResponse()
