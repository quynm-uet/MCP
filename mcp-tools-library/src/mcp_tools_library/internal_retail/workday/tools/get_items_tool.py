from typing import Any, Dict, List, Optional, Type
from pydantic import BaseModel, ConfigDict, Field
from odata_query.grammar import ODataLexer, ODataParser

from mcp_core.db.database import InMemoryDatabase
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.workday.models import (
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


class GetItemsRequest(BaseModel):
    """Request model for get_items tool."""

    model_config = ConfigDict(extra="forbid")

    table: TableName = Field(
        ...,
        description="Target table name (e.g., 'Employees').",
        examples=["Employees"],
    )
    filter: Optional[str] = Field(
        default=None,
        description="OData filter query to restrict returned entries (e.g., \"employment_status eq 'Active'\").",
        examples=["employment_status eq 'Active'", "manager_id eq 'EMP-00001'"],
    )
    select: Optional[str] = Field(
        default=None,
        description="Comma-separated list of specific fields to retrieve from entries (default = all fields).",
        examples=["employee_id,name,email", "employee_id,start_date,end_date,status"],
    )
    top: Optional[int] = Field(
        default=None,
        description="Maximum number of items to return.",
        ge=1,
        le=1000,
        examples=[50, 100],
    )
    skip: Optional[int] = Field(
        default=None,
        description="Number of entries to skip, for paging (default = 0).",
        ge=0,
        examples=[0, 10, 25],
    )
    orderby: Optional[str] = Field(
        default=None,
        description="OData orderBy query specifying entry sort order (e.g., 'start_date desc').",
        examples=["start_date desc", "employee_id asc"],
    )


class GetItemsResponse(BaseModel):
    """Response model for get_items tool."""

    model_config = ConfigDict(extra="forbid")

    items: List[Dict[str, Any]] = Field(
        ...,
        description="Array of matching items. Fields are dynamic per table.",
    )


class GetItemsTool(Tool):
    """Query items from a Workday table using OData filters."""

    @property
    def name(self) -> str:
        return "get_items"

    @property
    def description(self) -> str:
        return (
            "Returns a list of records from the specified Workday table. "
            "Supports OData filtering, sorting, field selection, and pagination."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetItemsRequest

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetItemsResponse

    async def run(self, db: InMemoryDatabase, request: GetItemsRequest) -> GetItemsResponse:
        """Retrieve a list of items from a specified table with optional filters and field selection."""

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

        # Get all items from database
        all_items = db.get_all(model_cls) or []

        # Apply OData filter
        filtered_items = all_items
        if request.filter:
            filtered_items = self._apply_odata_filter(all_items, request.filter)

        # Apply ordering
        if request.orderby:
            filtered_items = self._apply_ordering(filtered_items, request.orderby)

        # Apply paging
        skip = request.skip or 0
        top = request.top or 1000
        top = min(top, 1000)  # Max 1000

        paged_items = filtered_items[skip:skip + top]

        # Convert to dictionaries
        result_items = [item.model_dump() for item in paged_items]

        # Apply field selection
        if request.select:
            result_items = self._apply_select(result_items, request.select, request.table)

        return GetItemsResponse(items=result_items)

    def _apply_odata_filter(self, items: List[Any], filter_expr: str) -> List[Any]:
        """Apply OData filter expression to items."""
        if not filter_expr:
            return items

        try:
            # Parse the OData filter expression
            lexer = ODataLexer()
            parser = ODataParser()
            ast = parser.parse(lexer.tokenize(filter_expr))

            # Filter items based on the parsed expression
            filtered = []
            for item in items:
                if self._evaluate_filter(ast, item):
                    filtered.append(item)

            return filtered
        except Exception as e:
            raise Tool.ExecutionError(f"Failed to parse OData filter: {str(e)}")

    def _evaluate_filter(self, ast: Any, item: Any) -> bool:
        """Evaluate a parsed OData filter AST against an item."""
        if ast is None:
            return True

        ast_type = type(ast).__name__

        # Handle Compare operations (eq, ne, gt, ge, lt, le)
        if ast_type == 'Compare':
            comparator_type = type(ast.comparator).__name__
            left = self._get_value(ast.left, item)
            right = self._get_value(ast.right, item)

            if comparator_type == 'Eq':
                return left == right
            elif comparator_type in ('Ne', 'NotEq', 'NotEqual'):
                return left != right
            elif comparator_type == 'Gt':
                return left > right
            elif comparator_type == 'GtE':
                return left >= right
            elif comparator_type == 'Lt':
                return left < right
            elif comparator_type == 'LtE':
                return left <= right
            else:
                # Unknown comparator - raise error for debugging
                raise Tool.ExecutionError(f"Unknown comparator type: {comparator_type}")

        # Handle Boolean operations (and, or)
        elif ast_type == 'BoolOp':
            operator_type = type(ast.op).__name__

            if operator_type == 'And':
                return self._evaluate_filter(ast.left, item) and self._evaluate_filter(ast.right, item)
            elif operator_type == 'Or':
                return self._evaluate_filter(ast.left, item) or self._evaluate_filter(ast.right, item)

        return True

    def _get_value(self, node: Any, item: Any) -> Any:
        """Get value from AST node or item attribute."""
        node_type = type(node).__name__

        # Handle Identifier (field reference)
        if node_type == 'Identifier':
            value = getattr(item, node.name, None)
            # Convert enum to string for comparison
            if hasattr(value, 'value'):
                return value.value  # type: ignore
            return value

        # Handle literal values
        elif node_type == 'String':
            return node.val
        elif node_type == 'Integer':
            return int(node.val)
        elif node_type == 'Float':
            return float(node.val)
        elif node_type == 'Boolean':
            return node.val
        elif isinstance(node, str):
            value = getattr(item, node, None)
            if hasattr(value, 'value'):
                return value.value  # type: ignore
            return value

        return node

    def _apply_ordering(self, items: List[Any], orderby: str) -> List[Any]:
        """Apply ordering to items."""
        parts = orderby.split()
        if len(parts) >= 1:
            field = parts[0]
            descending = len(parts) > 1 and parts[1].lower() == 'desc'

            try:
                return sorted(items, key=lambda x: getattr(x, field, ''), reverse=descending)
            except Exception:
                pass

        return items

    def _apply_select(
        self,
        items: List[Dict[str, Any]],
        select_expr: str,
        table: TableName
    ) -> List[Dict[str, Any]]:
        """Apply field selection to items."""
        # Parse comma-separated fields
        fields = [f.strip() for f in select_expr.split(',')]

        # Determine primary key(s) to always include
        primary_keys = self._get_primary_keys(table)

        # Combine select fields with primary keys
        all_fields = set(fields + primary_keys)

        # Filter each item to only include selected fields
        selected_items = []
        for item in items:
            selected_item = {k: v for k, v in item.items() if k in all_fields}
            selected_items.append(selected_item)

        return selected_items

    def _get_primary_keys(self, table: TableName) -> List[str]:
        """Get primary key field(s) for a table."""
        primary_keys_map = {
            TableName.employee: ["employee_id"],
            TableName.employment_details: ["employee_id"],
            TableName.emergency_contacts: ["employee_id", "name"],
            TableName.compensation: ["employee_id"],
            TableName.team_directory: ["manager_id"],
            TableName.employee_documents: ["employee_id"],
            TableName.department: ["department_id"],
            TableName.time_off_request: ["employee_id", "start_date", "type"],
            TableName.time_off_balances: ["employee_id"],
            TableName.holiday_calendar: ["location_code", "holiday_date"],
            TableName.team_pto_calendar: ["employee_id", "date_from", "date_to"],
            TableName.benefits_enrollment: ["employee_id", "status"],
            TableName.org_chart: ["employee_id"],
            TableName.time_entry: ["id"],
            TableName.time_correction_request: ["employee_id", "time_entry_id"],
            TableName.training_assignments: ["employee_id", "training_id"],
        }
        return primary_keys_map.get(table, [])
