from typing import Any, List, Optional, Union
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
    EmployeeUpdateInput,
    EmploymentDetailsUpdateInput,
    CompensationUpdateInput,
    EmergencyContactsUpdateInput,
    TeamDirectoryUpdateInput,
    EmployeeDocumentsUpdateInput,
    TimeOffBalancesUpdateInput,
    HolidayCalendarUpdateInput,
    TeamPtoCalendarUpdateInput,
    OrgChartUpdateInput,
    TrainingAssignmentsUpdateInput,
    DepartmentUpdateInput,
    TimeOffRequestUpdateInput,
    BenefitsEnrollmentUpdateInput,
    TimeEntryUpdateInput,
    TimeCorrectionRequestUpdateInput,
    EmployeeFilter,
    EmploymentDetailsFilter,
    CompensationFilter,
    EmergencyContactsFilter,
    TeamDirectoryFilter,
    EmployeeDocumentsFilter,
    TimeOffBalancesFilter,
    HolidayCalendarFilter,
    TeamPtoCalendarFilter,
    OrgChartFilter,
    TrainingAssignmentsFilter,
    DepartmentFilter,
    TimeOffRequestFilter,
    BenefitsEnrollmentFilter,
    TimeEntryFilter,
    TimeCorrectionRequestFilter,
)


class UpdateItemRequest(BaseModel):
    """Request model for update_item tool."""
    table: TableName = Field(
        ...,
        description="Target table name (e.g., 'Employees').",
        examples=["Employees"],
    )
    filter: Optional[
        Union[
            EmployeeFilter,
            EmploymentDetailsFilter,
            CompensationFilter,
            EmergencyContactsFilter,
            TeamDirectoryFilter,
            EmployeeDocumentsFilter,
            TimeOffBalancesFilter,
            HolidayCalendarFilter,
            TeamPtoCalendarFilter,
            OrgChartFilter,
            TrainingAssignmentsFilter,
            DepartmentFilter,
            TimeOffRequestFilter,
            BenefitsEnrollmentFilter,
            TimeEntryFilter,
            TimeCorrectionRequestFilter,
        ]
    ] = Field(
        default=None,
        description="Filter identifying the record to update. The structure depends on the table type.",
        examples=[{"employee_id": "EMP-00123"}],
    )
    id: Optional[str] = Field(
        default=None,
        description="Unique identifier of the record (alternative to 'filter').",
        examples=["EMP-00123"],
    )
    item: Union[
        EmployeeUpdateInput,
        EmploymentDetailsUpdateInput,
        CompensationUpdateInput,
        EmergencyContactsUpdateInput,
        TeamDirectoryUpdateInput,
        EmployeeDocumentsUpdateInput,
        TimeOffBalancesUpdateInput,
        HolidayCalendarUpdateInput,
        TeamPtoCalendarUpdateInput,
        OrgChartUpdateInput,
        TrainingAssignmentsUpdateInput,
        DepartmentUpdateInput,
        TimeOffRequestUpdateInput,
        BenefitsEnrollmentUpdateInput,
        TimeEntryUpdateInput,
        TimeCorrectionRequestUpdateInput,
    ] = Field(
        ...,
        description="Fields to update on the record. The structure depends on the table type.",
        examples=[{"status": "pending", "qle_type": "Birth"}],
    )

    @model_validator(mode='before')
    @classmethod
    def validate_item_and_filter_based_on_table(cls, data: Any) -> Any:
        """Validate item and filter types based on table value."""
        if isinstance(data, dict):
            table = data.get("table")
            item = data.get("item", {})
            filter_data = data.get("filter")

            if isinstance(table, str):
                table_enum = TableName(table) if table in [e.value for e in TableName] else None
            else:
                table_enum = table

            # Filter out None values from item - None means "don't update this field"
            if isinstance(item, dict):
                item = {k: v for k, v in item.items() if v is not None}
                # Update data with filtered item
                data["item"] = item

            # Validate item based on table (only if there are fields to validate)
            if table_enum == TableName.employee:
                try:
                    EmployeeUpdateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid EmployeeUpdateInput: {e}")
                if filter_data:
                    try:
                        EmployeeFilter(**filter_data)
                    except Exception as e:
                        raise ValueError(f"Invalid EmployeeFilter: {e}")
            elif table_enum == TableName.employment_details:
                try:
                    EmploymentDetailsUpdateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid EmploymentDetailsUpdateInput: {e}")
                if filter_data:
                    try:
                        EmploymentDetailsFilter(**filter_data)
                    except Exception as e:
                        raise ValueError(f"Invalid EmploymentDetailsFilter: {e}")
            elif table_enum == TableName.compensation:
                try:
                    CompensationUpdateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid CompensationUpdateInput: {e}")
                if filter_data:
                    try:
                        CompensationFilter(**filter_data)
                    except Exception as e:
                        raise ValueError(f"Invalid CompensationFilter: {e}")
            elif table_enum == TableName.emergency_contacts:
                try:
                    EmergencyContactsUpdateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid EmergencyContactsUpdateInput: {e}")
                if filter_data:
                    try:
                        EmergencyContactsFilter(**filter_data)
                    except Exception as e:
                        raise ValueError(f"Invalid EmergencyContactsFilter: {e}")
            elif table_enum == TableName.team_directory:
                try:
                    TeamDirectoryUpdateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid TeamDirectoryUpdateInput: {e}")
                if filter_data:
                    try:
                        TeamDirectoryFilter(**filter_data)
                    except Exception as e:
                        raise ValueError(f"Invalid TeamDirectoryFilter: {e}")
            elif table_enum == TableName.employee_documents:
                try:
                    EmployeeDocumentsUpdateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid EmployeeDocumentsUpdateInput: {e}")
                if filter_data:
                    try:
                        EmployeeDocumentsFilter(**filter_data)
                    except Exception as e:
                        raise ValueError(f"Invalid EmployeeDocumentsFilter: {e}")
            elif table_enum == TableName.time_off_balances:
                try:
                    TimeOffBalancesUpdateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid TimeOffBalancesUpdateInput: {e}")
                if filter_data:
                    try:
                        TimeOffBalancesFilter(**filter_data)
                    except Exception as e:
                        raise ValueError(f"Invalid TimeOffBalancesFilter: {e}")
            elif table_enum == TableName.holiday_calendar:
                try:
                    HolidayCalendarUpdateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid HolidayCalendarUpdateInput: {e}")
                if filter_data:
                    try:
                        HolidayCalendarFilter(**filter_data)
                    except Exception as e:
                        raise ValueError(f"Invalid HolidayCalendarFilter: {e}")
            elif table_enum == TableName.team_pto_calendar:
                try:
                    TeamPtoCalendarUpdateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid TeamPtoCalendarUpdateInput: {e}")
                if filter_data:
                    try:
                        TeamPtoCalendarFilter(**filter_data)
                    except Exception as e:
                        raise ValueError(f"Invalid TeamPtoCalendarFilter: {e}")
            elif table_enum == TableName.org_chart:
                try:
                    OrgChartUpdateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid OrgChartUpdateInput: {e}")
                if filter_data:
                    try:
                        OrgChartFilter(**filter_data)
                    except Exception as e:
                        raise ValueError(f"Invalid OrgChartFilter: {e}")
            elif table_enum == TableName.training_assignments:
                try:
                    TrainingAssignmentsUpdateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid TrainingAssignmentsUpdateInput: {e}")
                if filter_data:
                    try:
                        TrainingAssignmentsFilter(**filter_data)
                    except Exception as e:
                        raise ValueError(f"Invalid TrainingAssignmentsFilter: {e}")
            elif table_enum == TableName.department:
                try:
                    DepartmentUpdateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid DepartmentUpdateInput: {e}")
                if filter_data:
                    try:
                        DepartmentFilter(**filter_data)
                    except Exception as e:
                        raise ValueError(f"Invalid DepartmentFilter: {e}")
            elif table_enum == TableName.time_off_request:
                try:
                    TimeOffRequestUpdateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid TimeOffRequestUpdateInput: {e}")
                if filter_data:
                    try:
                        TimeOffRequestFilter(**filter_data)
                    except Exception as e:
                        raise ValueError(f"Invalid TimeOffRequestFilter: {e}")
            elif table_enum == TableName.benefits_enrollment:
                try:
                    BenefitsEnrollmentUpdateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid BenefitsEnrollmentUpdateInput: {e}")
                if filter_data:
                    try:
                        BenefitsEnrollmentFilter(**filter_data)
                    except Exception as e:
                        raise ValueError(f"Invalid BenefitsEnrollmentFilter: {e}")
            elif table_enum == TableName.time_entry:
                try:
                    TimeEntryUpdateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid TimeEntryUpdateInput: {e}")
                if filter_data:
                    try:
                        TimeEntryFilter(**filter_data)
                    except Exception as e:
                        raise ValueError(f"Invalid TimeEntryFilter: {e}")
            elif table_enum == TableName.time_correction_request:
                try:
                    TimeCorrectionRequestUpdateInput(**item)
                except Exception as e:
                    raise ValueError(f"Invalid TimeCorrectionRequestUpdateInput: {e}")
                if filter_data:
                    try:
                        TimeCorrectionRequestFilter(**filter_data)
                    except Exception as e:
                        raise ValueError(f"Invalid TimeCorrectionRequestFilter: {e}")

        return data


class UpdateItemResponse(BaseModel):
    """Empty response model for update_item (spec requires empty list)."""
    result: List[Any] = Field(
        default_factory=list,
        description="Always empty list to align with spec."
    )


def normalize_stem(stem: str) -> str:
    part = stem.split(".")[-1]
    if "workday_" in part:
        part = part.split("workday_")[1]
    return part.replace("_", "").rstrip("s").lower()


class UpdateItemTool(Tool):
    @property
    def name(self) -> str:
        return "update_item"

    @property
    def description(self) -> str:
        return "Updates an existing Workday record."

    @property
    def request_model(self):
        return UpdateItemRequest

    @property
    def output_model(self):
        return UpdateItemResponse

    async def run(self, db: InMemoryDatabase, request: UpdateItemRequest) -> UpdateItemResponse:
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

        # Determine target ID from either id field or filter
        id_field = next(
            (f for f in model_cls.model_fields if f.endswith("_id") or f == "id"),
            None
        )

        target_id = None
        if request.id:
            target_id = request.id
        elif request.filter:
            # Convert filter model to dict
            if isinstance(request.filter, dict):
                filter_dict = request.filter
            else:
                filter_dict = request.filter.model_dump(exclude_unset=True)
            # Try to find ID field in filter
            if id_field and id_field in filter_dict:
                target_id = filter_dict[id_field]
            # For composite keys, try to construct ID from filter fields
            elif request.table == TableName.time_off_request:
                if (
                    "employee_id" in filter_dict
                    and "start_date" in filter_dict
                    and "type" in filter_dict
                ):
                    target_id = (
                        f"{filter_dict['employee_id']}_"
                        f"{filter_dict['start_date']}_{filter_dict['type']}"
                    )
            elif request.table == TableName.benefits_enrollment:
                if "employee_id" in filter_dict and "status" in filter_dict:
                    target_id = (
                        f"{filter_dict['employee_id']}_{filter_dict['status']}"
                    )
            elif request.table == TableName.time_correction_request:
                if "employee_id" in filter_dict and "time_entry_id" in filter_dict:
                    target_id = f"{filter_dict['employee_id']}_{filter_dict['time_entry_id']}"
            elif request.table == TableName.department:
                if "department_id" in filter_dict:
                    target_id = filter_dict["department_id"]
            elif request.table == TableName.holiday_calendar:
                if (
                    "location_code" in filter_dict
                    and "holiday_date" in filter_dict
                ):
                    target_id = (
                        f"{filter_dict['location_code']}_"
                        f"{filter_dict['holiday_date']}"
                    )
            elif request.table == TableName.team_pto_calendar:
                if (
                    "employee_id" in filter_dict
                    and "date_from" in filter_dict
                    and "date_to" in filter_dict
                ):
                    target_id = (
                        f"{filter_dict['employee_id']}_"
                        f"{filter_dict['date_from']}_{filter_dict['date_to']}"
                    )
            elif request.table == TableName.training_assignments:
                if "employee_id" in filter_dict and "training_id" in filter_dict:
                    target_id = f"{filter_dict['employee_id']}_{filter_dict['training_id']}"
            elif request.table == TableName.emergency_contacts:
                if "employee_id" in filter_dict and "name" in filter_dict:
                    target_id = f"{filter_dict['employee_id']}_{filter_dict['name']}"

        if not target_id:
            raise Tool.ExecutionError("Either 'id' or 'filter' with the ID field must be provided")

        items = db.get_all(model_cls)

        def matches(item):
            if hasattr(item, "get_id") and item.get_id() == target_id:
                return True
            if id_field and hasattr(item, id_field):
                return getattr(item, id_field) == target_id
            return False

        existing_item = next((i for i in items if matches(i)), None)

        if not existing_item:
            raise Tool.ExecutionError(
                f"Item with ID '{target_id}' not found in {request.table.value}"
            )

        # Merge existing item with update fields
        # Filter out None values - None means "don't update this field"
        if isinstance(request.item, dict):
            update_data = {k: v for k, v in request.item.items() if v is not None}
        else:
            update_data = {k: v for k, v in request.item.model_dump(exclude_unset=True).items() if v is not None}

        # If no fields to update after filtering None values, return success
        if not update_data:
            return UpdateItemResponse()

        merged = {**existing_item.model_dump(), **update_data}

        try:
            validated_obj = model_cls(**merged)
        except (ValidationError, ValueError) as e:
            raise Tool.ExecutionError(f"Validation failed: {e}")

        db.update(validated_obj)

        return UpdateItemResponse()
