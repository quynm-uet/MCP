"""Tool for creating a new record in a Concur table."""

from typing import Optional, Type, Union

from mcp_core import InMemoryDatabase, Tool
from pydantic import BaseModel, ConfigDict, Field

from ..models import (
    TableType,
    User,
    TravelRequest,
    CorporateCardTransaction,
    CardTransactionDispute,
    ExpenseItem,
    ExpenseReport,
    ExpenseLine,
    Receipt,
    CostCenter,
    Project,
    ReportExport,
    UserCreateInput,
    TravelRequestCreateInput,
    CorporateCardTransactionCreateInput,
    CardTransactionDisputeCreateInput,
    ExpenseItemCreateInput,
    ExpenseReportCreateInput,
    ExpenseLineCreateInput,
    ReceiptCreateInput,
    CostCenterCreateInput,
    ProjectCreateInput,
    ReportExportCreateInput,
)


class CreateItemInput(BaseModel):
    """Input model for CreateItem tool."""

    model_config = ConfigDict(extra="forbid")

    table: TableType = Field(
        ...,
        description="Target table name.",
        examples=["TravelRequests"]
    )
    item: Union[
        UserCreateInput,
        TravelRequestCreateInput,
        CorporateCardTransactionCreateInput,
        CardTransactionDisputeCreateInput,
        ExpenseItemCreateInput,
        ExpenseReportCreateInput,
        ExpenseLineCreateInput,
        ReceiptCreateInput,
        CostCenterCreateInput,
        ProjectCreateInput,
        ReportExportCreateInput,
    ] = Field(
        ...,
        description="Field values for the new record. The structure depends on the table type.",
        examples=[{
            "user_id": "USER-00123",
            "destinations": ["Mexico City, MX"],
            "dates": {"start": "2025-08-10", "end": "2025-08-12"},
            "purpose": "Vendor meetings",
            "cost_estimate": 18000,
            "status": "Draft"
        }]
    )


class CreateItemOutput(BaseModel):
    """Output model for CreateItem tool."""

    model_config = ConfigDict(extra="forbid")

    id: Optional[str] = Field(
        default=None,
        description="Identifier of the created item, if available."
    )


class CreateItem(Tool):
    """Tool for creating a new record in a Concur table."""

    # Table name to model class mapping
    TABLE_MODELS = {
        TableType.USERS.value: User,
        TableType.TRAVEL_REQUESTS.value: TravelRequest,
        TableType.CORPORATE_CARD_TRANSACTIONS.value: CorporateCardTransaction,
        TableType.CARD_TRANSACTION_DISPUTES.value: CardTransactionDispute,
        TableType.EXPENSE_ITEMS.value: ExpenseItem,
        TableType.EXPENSE_REPORTS.value: ExpenseReport,
        TableType.EXPENSE_LINES.value: ExpenseLine,
        TableType.RECEIPTS.value: Receipt,
        TableType.COST_CENTERS.value: CostCenter,
        TableType.PROJECTS.value: Project,
        TableType.REPORT_EXPORTS.value: ReportExport,
    }

    # ID prefixes for different entity types
    ID_PREFIXES = {
        TableType.USERS.value: "USER",
        TableType.TRAVEL_REQUESTS.value: "REQ",
        TableType.CORPORATE_CARD_TRANSACTIONS.value: "TXN",
        TableType.CARD_TRANSACTION_DISPUTES.value: "DIS",
        TableType.EXPENSE_ITEMS.value: "EXP",
        TableType.EXPENSE_REPORTS.value: "REP",
        TableType.EXPENSE_LINES.value: "LINE",
        TableType.RECEIPTS.value: "REC",
        TableType.COST_CENTERS.value: "CC",
        TableType.PROJECTS.value: "PROJ",
        TableType.REPORT_EXPORTS.value: "EXP",
    }

    # Primary key field names
    PRIMARY_KEYS = {
        TableType.USERS.value: "user_id",
        TableType.TRAVEL_REQUESTS.value: "request_id",
        TableType.CORPORATE_CARD_TRANSACTIONS.value: "txn_id",
        TableType.CARD_TRANSACTION_DISPUTES.value: "txn_id",
        TableType.EXPENSE_ITEMS.value: "id",
        TableType.EXPENSE_REPORTS.value: "report_id",
        TableType.EXPENSE_LINES.value: "line_id",
        TableType.RECEIPTS.value: "receipt_id",
        TableType.COST_CENTERS.value: "cost_center_code",
        TableType.PROJECTS.value: "project_code",
        TableType.REPORT_EXPORTS.value: "export_id",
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

            # Generate ID if not provided
            primary_key = self.PRIMARY_KEYS[table_name]
            if primary_key not in item_data or not item_data[primary_key]:
                item_data[primary_key] = self._generate_id(db, table_name)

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
            TableType.TRAVEL_REQUESTS.value: [
                ("user_id", User, "user_id"),
                ("approver_id", User, "user_id"),
            ],
            TableType.CORPORATE_CARD_TRANSACTIONS.value: [
                ("user_id", User, "user_id"),
            ],
            TableType.CARD_TRANSACTION_DISPUTES.value: [
                ("txn_id", CorporateCardTransaction, "txn_id"),
            ],
            TableType.EXPENSE_ITEMS.value: [
                ("user_id", User, "user_id"),
            ],
            TableType.EXPENSE_REPORTS.value: [
                ("owner_user_id", User, "user_id"),
            ],
            TableType.EXPENSE_LINES.value: [
                ("report_id", ExpenseReport, "report_id"),
                ("user_id", User, "user_id"),
                ("receipt_id", Receipt, "receipt_id"),
                ("cost_center", CostCenter, "cost_center_code"),
                ("project_code", Project, "project_code"),
            ],
            TableType.RECEIPTS.value: [
                ("uploaded_by_user_id", User, "user_id"),
            ],
            TableType.REPORT_EXPORTS.value: [
                ("report_id", ExpenseReport, "report_id"),
            ],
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

        # Get primary key field
        primary_key = self.PRIMARY_KEYS[table]

        # Check for duplicates
        if primary_key in item:
            for entity in collection:
                if getattr(entity, primary_key) == item[primary_key]:
                    raise Tool.ExecutionError(
                        f"Item with {primary_key}='{item[primary_key]}' already exists in {table}"
                    )

    def _generate_id(self, db: InMemoryDatabase, table: str) -> str:
        """Generate a deterministic ID for a new entity."""
        model_class = self.TABLE_MODELS[table]
        collection = db.get_all(model_class)
        prefix = self.ID_PREFIXES[table]
        primary_key = self.PRIMARY_KEYS[table]

        # Find the highest existing ID number
        max_num = 0
        for entity in collection:
            entity_id = getattr(entity, primary_key)
            # Extract number from ID like "USER-00001" -> 1
            try:
                if "-" in entity_id:
                    num_part = entity_id.split("-")[-1]
                    num = int(num_part)
                    max_num = max(max_num, num)
            except (ValueError, IndexError):
                pass

        # Generate new ID with next number
        new_num = max_num + 1
        return f"{prefix}-{new_num:05d}"
