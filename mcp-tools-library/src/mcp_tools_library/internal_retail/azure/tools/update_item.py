"""Tool for updating one or more fields for a record in an Azure table."""

from typing import Optional, Type, Union

from mcp_core import InMemoryDatabase, Tool
from pydantic import BaseModel, ConfigDict, Field

from ..models import (
    TableName,
    Device,
    Group,
    GroupMembership,
    License,
    Mfastatu,
    User,
    UserUpdateInput,
    MfastatuUpdateInput,
    GroupUpdateInput,
    GroupMembershipUpdateInput,
    LicenseUpdateInput,
    DeviceUpdateInput,
    UserFilter,
    MfastatuFilter,
    GroupFilter,
    GroupMembershipFilter,
    LicenseFilter,
    DeviceFilter,
)


class UpdateItemInput(BaseModel):
    """Input model for UpdateItem tool."""

    model_config = ConfigDict(extra="forbid")

    table: TableName = Field(
        ...,
        description="Target table name.",
        examples=["MFAStatus"],
    )
    filter: Optional[
        Union[
            UserFilter,
            MfastatuFilter,
            GroupFilter,
            GroupMembershipFilter,
            LicenseFilter,
            DeviceFilter,
        ]
    ] = Field(
        None,
        description="Filter identifying the record to update. The structure depends on the table type.",
        examples=[{"user_id": "USER-00123"}],
    )
    id: Optional[str] = Field(
        None,
        description="Unique identifier of the record (alternative to 'filter').",
        examples=["USER-00123"],
    )
    item: Union[
        UserUpdateInput,
        MfastatuUpdateInput,
        GroupUpdateInput,
        GroupMembershipUpdateInput,
        LicenseUpdateInput,
        DeviceUpdateInput,
    ] = Field(
        ...,
        description="Fields to update on the record. The structure depends on the table type.",
        examples=[{"methods": [], "reset_required": True}],
    )


class UpdateItemOutput(BaseModel):
    """Output model for UpdateItem tool."""

    model_config = ConfigDict(extra="forbid")

    # Update operation typically doesn't return data
    pass


class UpdateItemTool(Tool):
    """Tool for updating one or more fields for a record in an Azure table."""

    # Table name to model class mapping
    TABLE_MODELS = {
        TableName.USERS.value: User,
        TableName.MFA_STATUS.value: Mfastatu,
        TableName.GROUPS.value: Group,
        TableName.GROUP_MEMBERSHIPS.value: GroupMembership,
        TableName.LICENSES.value: License,
        TableName.DEVICES.value: Device,
    }

    # Table name to primary key field mapping
    TABLE_PRIMARY_KEYS = {
        TableName.USERS.value: "user_id",
        TableName.MFA_STATUS.value: "user_id",
        TableName.GROUPS.value: "group_id",
        TableName.GROUP_MEMBERSHIPS.value: None,  # Composite key
        TableName.LICENSES.value: "user_id",
        TableName.DEVICES.value: "device_id",
    }

    @property
    def name(self) -> str:
        return "update_item"

    @property
    def description(self) -> str:
        return "Update one or more fields for a record in a table."

    @property
    def request_model(self) -> Type[BaseModel]:
        return UpdateItemInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return UpdateItemOutput

    async def run(self, db: InMemoryDatabase, request: UpdateItemInput) -> UpdateItemOutput:
        """Execute the tool to update an existing item."""
        try:
            # Validate that either filter or id is provided
            if request.filter is None and request.id is None:
                raise Tool.ExecutionError("Either 'filter' or 'id' must be provided")

            # Get table name as string
            table_name = request.table.value

            # Get model class and primary key
            model_class = self.TABLE_MODELS[table_name]
            primary_key = self.TABLE_PRIMARY_KEYS[table_name]

            # Get all records for this table
            collection = db.get_all(model_class)

            # Find the item to update
            current_item = None

            if request.id:
                # Find by ID
                for entity in collection:
                    if table_name == TableName.GROUP_MEMBERSHIPS.value:
                        if entity.get_id() == request.id:
                            current_item = entity
                            break
                    else:
                        if getattr(entity, primary_key) == request.id:
                            current_item = entity
                            break
            else:
                # Find by filter - convert filter to dict
                if request.filter is None:
                    raise Tool.ExecutionError("Filter is required when id is not provided")
                filter_dict = request.filter.model_dump(exclude_unset=True)
                for entity in collection:
                    matches = True
                    entity_dict = entity.model_dump()

                    for field, value in filter_dict.items():
                        if field not in entity_dict or entity_dict[field] != value:
                            matches = False
                            break

                    if matches:
                        current_item = entity
                        break

            if current_item is None:
                identifier = request.id if request.id else str(request.filter)
                raise Tool.ExecutionError(
                    f"Item with identifier '{identifier}' not found in table '{table_name}'"
                )

            # Merge current item with updates
            # Filter out None values - None means "don't update this field"
            current_dict = current_item.model_dump()
            item_data = request.item.model_dump(exclude_unset=True)
            item_data = {k: v for k, v in item_data.items() if v is not None}

            # If no fields to update after filtering None values, return success
            if not item_data:
                return UpdateItemOutput()

            updated_dict = {**current_dict, **item_data}

            # Validate foreign key relationships if updating relationship fields
            self._validate_relationships(db, table_name, updated_dict)

            # Create updated item
            try:
                updated_item = model_class(**updated_dict)
            except Exception as e:
                raise Tool.ExecutionError(f"Invalid update data for {table_name}: {str(e)}")

            # Update in database
            db.update(updated_item)

            return UpdateItemOutput()

        except Tool.ExecutionError:
            raise
        except Exception as e:
            raise Tool.ExecutionError(f"Failed to update item: {str(e)}")

    def _validate_relationships(
        self,
        db: InMemoryDatabase,
        table: str,
        item: dict
    ) -> None:
        """Validate foreign key relationships."""
        # Define relationship validations: (field_name, model_class, related_field)
        validations = {
            TableName.MFA_STATUS.value: [("user_id", User, "user_id")],
            TableName.GROUP_MEMBERSHIPS.value: [
                ("group_id", Group, "group_id"),
                ("user_id", User, "user_id"),
            ],
            TableName.LICENSES.value: [("user_id", User, "user_id")],
            TableName.DEVICES.value: [("assigned_to_user_id", User, "user_id")],
        }

        # Get validations for the current table
        table_validations = validations.get(table, [])

        # Perform all validations
        for field_name, related_model_class, related_field in table_validations:
            if field_name in item and item[field_name] is not None:
                related_id = item[field_name]
                related_collection = db.get_all(related_model_class)

                # Check if related entity exists
                found = False
                for entity in related_collection:
                    if getattr(entity, related_field) == related_id:
                        found = True
                        break

                if not found:
                    raise Tool.ExecutionError(
                        f"Invalid relationship: {field_name} '{related_id}' references a non-existent entity"
                    )
