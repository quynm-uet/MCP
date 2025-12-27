"""Tool for creating a new record in an Azure table."""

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
    UserCreateInput,
    MfastatuCreateInput,
    GroupCreateInput,
    GroupMembershipCreateInput,
    LicenseCreateInput,
    DeviceCreateInput,
)


class CreateItemInput(BaseModel):
    """Input model for CreateItem tool."""

    model_config = ConfigDict(extra="forbid")

    table: TableName = Field(
        ...,
        description="Target table name.",
        examples=["GroupMemberships"],
    )
    item: Union[
        UserCreateInput,
        MfastatuCreateInput,
        GroupCreateInput,
        GroupMembershipCreateInput,
        LicenseCreateInput,
        DeviceCreateInput,
    ] = Field(
        ...,
        description="Field values for the new record. The structure depends on the table type.",
        examples=[{"group_id": "GRP-0009", "user_id": "USER-00123"}],
    )


class CreateItemOutput(BaseModel):
    """Output model for CreateItem tool."""

    model_config = ConfigDict(extra="forbid")

    id: Optional[str] = Field(
        None,
        description="Identifier of the created item, if available.",
        examples=["GRP-0009|USER-00123"],
    )


class CreateItemTool(Tool):
    """Tool for creating a new record in an Azure table."""

    # Table name to model class mapping
    TABLE_MODELS = {
        TableName.USERS.value: User,
        TableName.MFA_STATUS.value: Mfastatu,
        TableName.GROUPS.value: Group,
        TableName.GROUP_MEMBERSHIPS.value: GroupMembership,
        TableName.LICENSES.value: License,
        TableName.DEVICES.value: Device,
    }

    @property
    def name(self) -> str:
        return "create_item"

    @property
    def description(self) -> str:
        return "Create a new record in a specified table."

    @property
    def request_model(self) -> Type[BaseModel]:
        return CreateItemInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return CreateItemOutput

    async def run(self, db: InMemoryDatabase, request: CreateItemInput) -> CreateItemOutput:
        """Execute the tool to create a new item."""
        try:
            # Get table name as string
            table_name = request.table.value

            # Get model class
            model_class = self.TABLE_MODELS[table_name]

            # Convert item input to dict
            item_data = request.item.model_dump(exclude_unset=True)

            # Validate foreign key relationships
            self._validate_relationships(db, table_name, item_data)

            # Check for duplicate primary key
            self._check_duplicate(db, table_name, item_data)

            # Create the new item
            try:
                new_item = model_class(**item_data)
            except Exception as e:
                raise Tool.ExecutionError(f"Invalid data for {table_name}: {str(e)}")

            # Save to database
            db.create(new_item)

            # Return the ID
            item_id = new_item.get_id()
            return CreateItemOutput(id=item_id)

        except Tool.ExecutionError:
            raise
        except Exception as e:
            raise Tool.ExecutionError(f"Failed to create item: {str(e)}")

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

    def _check_duplicate(
        self,
        db: InMemoryDatabase,
        table: str,
        item: dict
    ) -> None:
        """Check for duplicate primary keys."""
        model_class = self.TABLE_MODELS[table]
        collection = db.get_all(model_class)

        # Get primary key field(s)
        primary_keys_map = {
            TableName.USERS.value: ["user_id"],
            TableName.MFA_STATUS.value: ["user_id"],
            TableName.GROUPS.value: ["group_id"],
            TableName.GROUP_MEMBERSHIPS.value: ["group_id", "user_id"],
            TableName.LICENSES.value: ["user_id"],
            TableName.DEVICES.value: ["device_id"],
        }

        primary_keys = primary_keys_map.get(table, [])

        # Check for duplicates
        for entity in collection:
            if table == TableName.GROUP_MEMBERSHIPS.value:
                # Composite key check
                if all(getattr(entity, pk) == item.get(pk) for pk in primary_keys):
                    raise Tool.ExecutionError(
                        f"Item with {', '.join([f'{pk}={item.get(pk)}' for pk in primary_keys])} "
                        f"already exists in {table}"
                    )
            else:
                # Single key check
                pk = primary_keys[0]
                if getattr(entity, pk) == item.get(pk):
                    raise Tool.ExecutionError(
                        f"Item with {pk}='{item.get(pk)}' already exists in {table}"
                    )
