from typing import Optional, Union, Any
from pydantic import BaseModel, Field, ValidationError, model_validator
from mcp_core.db.database import InMemoryDatabase
from mcp_core.tool import Tool
from ..models import (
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
    EmployeeCreateInput,
    EmploymentDetailsCreateInput,
    CompensationCreateInput,
    EmergencyContactsCreateInput,
    TeamDirectoryCreateInput,
    EmployeeDocumentsCreateInput,
    TimeOffBalancesCreateInput,
    HolidayCalendarCreateInput,
    TeamPtoCalendarCreateInput,
    OrgChartCreateInput,
    TrainingAssignmentsCreateInput,
    DepartmentCreateInput,
    TimeOffRequestCreateInput,
    BenefitsEnrollmentCreateInput,
    TimeEntryCreateInput,
    TimeCorrectionRequestCreateInput,
)


class CreateItemRequest(BaseModel):
    """Request model for create_item tool."""
    table: TableName = Field(
        ...,
        description="Target table name.",
        examples=["Employees", "TimeOffRequests"],
    )
    item: Union[
        EmployeeCreateInput,
        EmploymentDetailsCreateInput,
        CompensationCreateInput,
        EmergencyContactsCreateInput,
        TeamDirectoryCreateInput,
        EmployeeDocumentsCreateInput,
        TimeOffBalancesCreateInput,
        HolidayCalendarCreateInput,
        TeamPtoCalendarCreateInput,
        OrgChartCreateInput,
        TrainingAssignmentsCreateInput,
        DepartmentCreateInput,
        TimeOffRequestCreateInput,
        BenefitsEnrollmentCreateInput,
        TimeEntryCreateInput,
        TimeCorrectionRequestCreateInput,
    ] = Field(
        ...,
        description="Field values for the new record. The structure depends on the table type.",
        examples=[
            {
                "employee_id": "EMP-00123",
                "email": "jane.doe@example.com",
                "name": "Jane Doe",
                "employment_status": "Active"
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

            if table_enum == TableName.employee:
                try:
                    EmployeeCreateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid EmployeeCreateInput: {e}")
            elif table_enum == TableName.employment_details:
                try:
                    EmploymentDetailsCreateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid EmploymentDetailsCreateInput: {e}")
            elif table_enum == TableName.compensation:
                try:
                    CompensationCreateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid CompensationCreateInput: {e}")
            elif table_enum == TableName.emergency_contacts:
                try:
                    EmergencyContactsCreateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid EmergencyContactsCreateInput: {e}")
            elif table_enum == TableName.team_directory:
                try:
                    TeamDirectoryCreateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid TeamDirectoryCreateInput: {e}")
            elif table_enum == TableName.employee_documents:
                try:
                    EmployeeDocumentsCreateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid EmployeeDocumentsCreateInput: {e}")
            elif table_enum == TableName.time_off_balances:
                try:
                    TimeOffBalancesCreateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid TimeOffBalancesCreateInput: {e}")
            elif table_enum == TableName.holiday_calendar:
                try:
                    HolidayCalendarCreateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid HolidayCalendarCreateInput: {e}")
            elif table_enum == TableName.team_pto_calendar:
                try:
                    TeamPtoCalendarCreateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid TeamPtoCalendarCreateInput: {e}")
            elif table_enum == TableName.org_chart:
                try:
                    OrgChartCreateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid OrgChartCreateInput: {e}")
            elif table_enum == TableName.training_assignments:
                try:
                    TrainingAssignmentsCreateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid TrainingAssignmentsCreateInput: {e}")
            elif table_enum == TableName.department:
                try:
                    DepartmentCreateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid DepartmentCreateInput: {e}")
            elif table_enum == TableName.time_off_request:
                try:
                    TimeOffRequestCreateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid TimeOffRequestCreateInput: {e}")
            elif table_enum == TableName.benefits_enrollment:
                try:
                    BenefitsEnrollmentCreateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid BenefitsEnrollmentCreateInput: {e}")
            elif table_enum == TableName.time_entry:
                try:
                    TimeEntryCreateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid TimeEntryCreateInput: {e}")
            elif table_enum == TableName.time_correction_request:
                try:
                    TimeCorrectionRequestCreateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid TimeCorrectionRequestCreateInput: {e}")

        return data


class CreateItemResponse(BaseModel):
    id: Optional[str] = Field(default=None, description="Primary key of created item.")


class CreateItemTool(Tool):

    @property
    def name(self):
        return "create_item"

    @property
    def description(self):
        return "Create a new Workday record."

    @property
    def request_model(self):
        return CreateItemRequest

    @property
    def output_model(self):
        return CreateItemResponse

    async def run(self, db: InMemoryDatabase, request: CreateItemRequest) -> CreateItemResponse:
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

        # Convert item input to dict and create model instance
        item_data = request.item.model_dump(exclude_unset=True)
        try:
            obj = model_cls(**item_data)
        except (ValidationError, ValueError) as e:
            raise Tool.ExecutionError(f"Validation failed: {e}")
        except Exception as e:
            raise Tool.ExecutionError(f"Unexpected error: {e}")

        try:
            db.create(obj)
        except Exception as e:
            raise Tool.ExecutionError(f"Failed to create item: {e}")

        return CreateItemResponse(id=obj.get_id())
