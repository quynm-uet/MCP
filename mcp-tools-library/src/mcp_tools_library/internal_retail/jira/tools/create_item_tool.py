from typing import Optional, Tuple, Union, Any
from pydantic import BaseModel, Field, ValidationError, model_validator
from mcp_core.db.database import InMemoryDatabase
from mcp_core.tool import Tool

from mcp_tools_library.internal_retail.jira.models import (
    TableName,
    TicketCategoryEnum,
    TicketTypeEnum,
    TicketPriorityEnum,
    TicketStatusEnum,
    TicketCreateInput,
    UserCreateInput,
    CommentCreateInput,
    WatcherCreateInput,
    IssueLinkCreateInput,
    FulfillmentCreateInput,
    AttachmentCreateInput,
)

ENUM_MAP = {
    "category": TicketCategoryEnum,
    "issue_type": TicketTypeEnum,
    "priority": TicketPriorityEnum,
    "status": TicketStatusEnum,
}


class CreateItemRequest(BaseModel):
    """Request model for create_item tool."""
    table: TableName = Field(
        ...,
        description="Target table name (e.g., 'Tickets').",
        examples=["Tickets"],
    )
    item: Union[
        TicketCreateInput,
        UserCreateInput,
        CommentCreateInput,
        WatcherCreateInput,
        IssueLinkCreateInput,
        FulfillmentCreateInput,
        AttachmentCreateInput,
    ] = Field(
        ...,
        description="Field values for the new record. The structure depends on the table type.",
        examples=[
            {
                "issue_type": "incident",
                "category": "Network/VPN",
                "summary": "Linux VPN client request",
                "description": "email body...",
                "requester_id": "EMP-00001",
                "priority": "P3",
            }
        ],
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
            elif table_enum == TableName.USERS:
                try:
                    UserCreateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid UserCreateInput: {e}")
            elif table_enum == TableName.COMMENTS:
                try:
                    CommentCreateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid CommentCreateInput: {e}")
            elif table_enum == TableName.WATCHERS:
                try:
                    WatcherCreateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid WatcherCreateInput: {e}")
            elif table_enum == TableName.ISSUE_LINKS:
                try:
                    IssueLinkCreateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid IssueLinkCreateInput: {e}")
            elif table_enum == TableName.FULFILLMENTS:
                try:
                    FulfillmentCreateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid FulfillmentCreateInput: {e}")
            elif table_enum == TableName.ATTACHMENTS:
                try:
                    AttachmentCreateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid AttachmentCreateInput: {e}")
        
        return data


class CreateItemResponse(BaseModel):
    """Response model for create_item tool."""
    id: Optional[str] = Field(
        default=None,
        description="Identifier of the created item, if available.",
        examples=["TCK-30001"],
    )


def infer_id_field_and_prefix(model_cls: type) -> Tuple[str, str]:
    """Infer the primary ID field and generate a readable prefix."""
    PREFIX_MAP: dict[str, str] = {
        "user": "USR",
        "ticket": "TCK",
        "comment": "CMT",
        "watcher": "WAT",
        "issuelink": "LNK",
        "fulfillment": "FLF",
        "attachment": "ATT",
    }

    # Check for "id" field first (for Watcher, IssueLink)
    # This must come before checking _id fields to avoid matching ticket_id or user_id
    if "id" in model_cls.model_fields:
        model_name = model_cls.__name__.lower()
        prefix = PREFIX_MAP.get(model_name, "GEN")
        return "id", prefix

    # Check for fields ending with "_id" (for Ticket, User, Comment, Attachment)
    for field_name in model_cls.model_fields.keys():
        if isinstance(field_name, str) and field_name.endswith("_id"):
            base = field_name[:-3].lower()
            prefix = PREFIX_MAP.get(base, base[:3].upper() if len(base) >= 3 else base.upper())
            return field_name, prefix

    return "id", "GEN"


class CreateItemTool(Tool):
    """Create a new record in a specified table."""

    @property
    def name(self) -> str:
        return "create_item"

    @property
    def description(self) -> str:
        return "Inserts a new item into the target table using the provided field values."

    @property
    def request_model(self):
        return CreateItemRequest

    @property
    def output_model(self):
        return CreateItemResponse

    async def run(self, db: InMemoryDatabase, request: CreateItemRequest) -> CreateItemResponse:
        """Create and insert a new record in the specified table."""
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

        # Convert item input to dict
        item_data = request.item.model_dump(exclude_unset=True)

        if table_name.lower() == "tickets":
            for field_name, enum_cls in ENUM_MAP.items():
                if field_name in item_data:
                    value = item_data[field_name]
                    try:
                        enum_cls(value)
                    except ValueError:
                        allowed = [e.value for e in enum_cls]
                        raise Tool.ExecutionError(
                            f"Invalid value '{value}' for field '{field_name}'. "
                            f"Allowed values: {allowed}"
                        )

        id_field, prefix = infer_id_field_and_prefix(model_cls)
        existing = db.get_all(model_cls)
        existing_ids = {getattr(i, id_field) for i in existing if hasattr(i, id_field)}

        # Special handling for models with just "id" field (Watcher, IssueLink)
        if id_field == "id":
            count = 1
            while True:
                new_id = f"{prefix}-{count:03d}"
                if new_id not in existing_ids:
                    break
                count += 1
            new_item_data = {id_field: new_id, **item_data}
        else:
            # For models with _id suffix (ticket_id, user_id, etc.)
            count = 1
            while True:
                new_id = f"{prefix}-{count:03d}"
                if new_id not in existing_ids:
                    break
                count += 1
            new_item_data = {id_field: new_id, **item_data}

        try:
            new_obj = model_cls(**new_item_data)
        except (ValidationError, ValueError) as e:
            raise Tool.ExecutionError(f"Validation failed: {e}")
        except Exception as e:
            raise Tool.ExecutionError(f"Unexpected error for {table_name}: {e}")

        db.create(new_obj)
        return CreateItemResponse(id=new_id)
