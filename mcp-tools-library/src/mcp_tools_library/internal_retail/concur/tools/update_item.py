"""Tool for updating one or more fields for a record in a Concur table."""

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
    UserUpdateInput,
    TravelRequestUpdateInput,
    CorporateCardTransactionUpdateInput,
    CardTransactionDisputeUpdateInput,
    ExpenseItemUpdateInput,
    ExpenseReportUpdateInput,
    ExpenseLineUpdateInput,
    ReceiptUpdateInput,
    CostCenterUpdateInput,
    ProjectUpdateInput,
    ReportExportUpdateInput,
    UserFilter,
    TravelRequestFilter,
    CorporateCardTransactionFilter,
    CardTransactionDisputeFilter,
    ExpenseItemFilter,
    ExpenseReportFilter,
    ExpenseLineFilter,
    ReceiptFilter,
    CostCenterFilter,
    ProjectFilter,
    ReportExportFilter,
)


class UpdateItemInput(BaseModel):
    """Input model for UpdateItem tool."""

    model_config = ConfigDict(extra="forbid")

    table: TableType = Field(
        ...,
        description="Target table name.",
        examples=["CorporateCardTransactions"]
    )
    filter: Optional[
        Union[
            UserFilter,
            TravelRequestFilter,
            CorporateCardTransactionFilter,
            CardTransactionDisputeFilter,
            ExpenseItemFilter,
            ExpenseReportFilter,
            ExpenseLineFilter,
            ReceiptFilter,
            CostCenterFilter,
            ProjectFilter,
            ReportExportFilter,
        ]
    ] = Field(
        default=None,
        description="Filter identifying the record to update. The structure depends on the table type.",
        examples=[{"txn_id": "TXN-123"}]
    )
    id: Optional[str] = Field(
        default=None,
        description="Unique identifier of the record (alternative to filter).",
        examples=["REQ-001234"]
    )
    item: Union[
        UserUpdateInput,
        TravelRequestUpdateInput,
        CorporateCardTransactionUpdateInput,
        CardTransactionDisputeUpdateInput,
        ExpenseItemUpdateInput,
        ExpenseReportUpdateInput,
        ExpenseLineUpdateInput,
        ReceiptUpdateInput,
        CostCenterUpdateInput,
        ProjectUpdateInput,
        ReportExportUpdateInput,
    ] = Field(
        ...,
        description="Fields to update on the record. The structure depends on the table type.",
        examples=[{
            "status": "Submitted",
            "approver_id": "USER-CFO-01"
        }]
    )


class UpdateItemOutput(BaseModel):
    """Output model for UpdateItem tool."""

    model_config = ConfigDict(extra="forbid")

    # Update operation typically doesn't return data
    pass


class UpdateItem(Tool):
    """Tool for updating one or more fields for a record in a Concur table."""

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

    # Table name to primary key field mapping
    TABLE_PRIMARY_KEYS = {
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
