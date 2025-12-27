from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

from mcp_core.db.database import InMemoryDatabase
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.workday.models import (
    Item,
    TableName,
    Employee,
    EmploymentDetails,
    EmergencyContacts,
    Compensation,
    TeamDirectory,
    EmployeeDocuments,
    Department,
    TimeOffRequest,
    TimeOffBalances,
    HolidayCalendar,
    TeamPtoCalendar,
    BenefitsEnrollment,
    OrgChart,
    TimeEntry,
    TimeCorrectionRequest,
    TrainingAssignments,
)


class GetItemRequest(BaseModel):
    """Request model for get_item tool."""

    table: TableName = Field(
        ...,
        description="Target table name (e.g., 'Employees').",
        examples=["Employees"],
    )
    id: str = Field(
        ...,
        description="Unique identifier of the record to retrieve.",
        examples=["EMP-00123"],
    )
    select: Optional[List[str]] = Field(
        default=None,
        description="Optional list of columns to return.",
        examples=[
            ["employee_id", "name", "title", "employment_status", "base_salary"]
        ],
    )


class GetItemResponse(BaseModel):
    """Response model for get_item tool."""

    item: Item = Field(
        ...,
        description="The retrieved item as key/value pairs.",
        examples=[
            {
                "dynamicProperties": {
                    "employee_id": "EMP-00123",
                    "name": "Jane Doe",
                    "title": "Analyst",
                    "employment_status": "Active",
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
            "Reads one record from a specified table by its unique id or filter. "
            "Optionally limit returned columns using 'select'."
        )

    @property
    def request_model(self):
        return GetItemRequest

    @property
    def output_model(self):
        return GetItemResponse

    async def run(
        self, db: InMemoryDatabase, request: GetItemRequest
    ) -> GetItemResponse:
        """Retrieve a single record from the specified table by ID."""
        # Map table names to model classes
        table_to_model = {
            TableName.employee: Employee,
            TableName.employment_details: EmploymentDetails,
            TableName.emergency_contacts: EmergencyContacts,
            TableName.compensation: Compensation,
            TableName.team_directory: TeamDirectory,
            TableName.employee_documents: EmployeeDocuments,
            TableName.department: Department,
            TableName.time_off_request: TimeOffRequest,
            TableName.time_off_balances: TimeOffBalances,
            TableName.holiday_calendar: HolidayCalendar,
            TableName.team_pto_calendar: TeamPtoCalendar,
            TableName.benefits_enrollment: BenefitsEnrollment,
            TableName.org_chart: OrgChart,
            TableName.time_entry: TimeEntry,
            TableName.time_correction_request: TimeCorrectionRequest,
            TableName.training_assignments: TrainingAssignments,
        }

        model_cls = table_to_model.get(request.table)
        if not model_cls:
            raise Tool.ExecutionError(f"Unknown table '{request.table.value}'")

        obj = db.get_by_id(model_cls, request.id)
        if not obj:
            raise Tool.ExecutionError(
                f"Item with id '{request.id}' not found in '{request.table.value}'"
            )

        item_dict: Dict[str, Any] = obj.model_dump()

        if request.select:
            item_dict = {k: v for k, v in item_dict.items() if k in request.select}

        wrapped_item = Item(dynamicProperties=item_dict)
        return GetItemResponse(item=wrapped_item)
