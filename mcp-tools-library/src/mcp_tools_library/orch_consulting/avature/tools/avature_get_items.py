"""Query records from Avature ATS table using OData filters.

Returns a list of records from the specified Avature table. Supports OData query syntax
for filtering, sorting, and pagination. Use to find candidates by stage, recruiter,
escalation status, or to query job requisitions by status, department, or hiring manager.
"""

from typing import List, Union, Optional, Type, Protocol, runtime_checkable
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool, InMemoryDatabase
from ..models import Candidate, CandidatePersonalInfo, JobRequisition

# OData parsing imports
from odata_query import grammar


# Protocol classes for type safety (avoiding Any type)
@runtime_checkable
class ODataComparator(Protocol):
    """Protocol for OData comparison operators."""
    left: "ODataASTNode"
    right: "ODataASTNode"


@runtime_checkable
class ODataOperator(Protocol):
    """Protocol for OData logical operators."""
    left: "ODataASTNode"
    right: "ODataASTNode"


# Type alias for OData AST nodes
ODataASTNode = Union[ODataComparator, ODataOperator, str, int, float, bool, None]


class AvatureGetItemsInput(BaseModel):
    """Input model for avature_get_items tool."""
    
    table: str = Field(..., description="Target table name: Candidates, CandidatePersonalInfo, or JobRequisitions", examples=["Candidates"])
    filter: Optional[str] = Field(None, description="OData filter expression. Supports operators: eq, ne, gt, ge, lt, le, and, or. Field names use camelCase.", examples=["currentStage eq 'Offer Extended' and escalationFlag eq true"])
    select: Optional[str] = Field(None, description="Comma-separated list of fields to return. If omitted, all fields are returned.", examples=["candidateId,firstName,lastName,currentStage"])
    orderby: Optional[str] = Field(None, description="Field name to sort by, optionally followed by 'asc' or 'desc'. Default is ascending.", examples=["stageUpdatedAt desc"])
    top: Optional[int] = Field(100, description="Maximum number of items to return (default: 100)", examples=[50])
    skip: Optional[int] = Field(0, description="Number of items to skip for pagination (default: 0)", examples=[0])


class AvatureGetItemsOutput(BaseModel):
    """Output model for avature_get_items tool."""
    
    model_config = ConfigDict(extra='forbid')
    
    items: List[Union[Candidate, CandidatePersonalInfo, JobRequisition]] = Field(..., description="Array of matching items from specified table")


class AvatureGetItems(Tool):
    """Query records from Avature ATS table using OData filters."""
    
    # Mapping of table names to model classes
    TABLE_MODELS = {
        "Candidates": Candidate,
        "CandidatePersonalInfo": CandidatePersonalInfo,
        "JobRequisitions": JobRequisition,
    }
    
    # OData field name mapping: camelCase (OData) -> snake_case (Python)
    FIELD_NAME_MAPPING = {
        # Candidate fields
        "candidateId": "candidate_id",
        "firstName": "first_name",
        "lastName": "last_name",
        "requisitionId": "requisition_id",
        "currentStage": "current_stage",
        "assignedRecruiterEmployeeId": "assigned_recruiter_employee_id",
        "hiringManagerEmployeeId": "hiring_manager_employee_id",
        "offerExtendedDate": "offer_extended_date",
        "confirmedStartDate": "confirmed_start_date",
        "stageUpdatedAt": "stage_updated_at",
        "daysInCurrentStage": "days_in_current_stage",
        "escalationFlag": "escalation_flag",
        "escalationReason": "escalation_reason",
        "daysOverdue": "days_overdue",
        "referrerEmployeeId": "referrer_employee_id",
        # CandidatePersonalInfo fields
        "email": "email",
        "phone": "phone",
        "currentAddress": "current_address",
        "addressCity": "address_city",
        "addressState": "address_state",
        "addressZip": "address_zip",
        "addressUpdatedAt": "address_updated_at",
        # JobRequisition fields
        "jobTitle": "job_title",
        "departmentId": "department_id",
        "status": "status",
        "officeLocation": "office_location",
        "remoteEligible": "remote_eligible",
        "baseSalary": "base_salary",
        "targetBonus": "target_bonus",
        "benefitsPackage": "benefits_package",
        "targetStartDate": "target_start_date",
        "businessJustification": "business_justification",
        "employmentType": "employment_type",
    }
    
    @property
    def name(self) -> str:
        return "get_items"
    
    @property
    def description(self) -> str:
        return "Query records from Avature ATS table using OData filters"
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return AvatureGetItemsInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return AvatureGetItemsOutput
    
    def _map_field_name(self, camel_case_name: str) -> str:
        """Convert camelCase field name to snake_case."""
        return self.FIELD_NAME_MAPPING.get(camel_case_name, camel_case_name)
    
    def _evaluate_filter(self, ast: ODataASTNode, item_dict: dict) -> bool:
        """Evaluate a parsed OData filter AST against an item."""
        if ast is None:
            return True
        
        # Get AST class name for type detection
        ast_type = type(ast).__name__
        
        # Handle Compare operations (eq, ne, gt, ge, lt, le)
        if ast_type == 'Compare':
            comparator_type = type(ast.comparator).__name__
            left = self._get_value(ast.left, item_dict)
            right = self._get_value(ast.right, item_dict)
            
            if comparator_type == 'Eq':
                return left == right
            elif comparator_type == 'NotEq':
                return left != right
            elif comparator_type == 'Gt':
                return left > right if (left is not None and right is not None) else False
            elif comparator_type == 'GtE':
                return left >= right if (left is not None and right is not None) else False
            elif comparator_type == 'Lt':
                return left < right if (left is not None and right is not None) else False
            elif comparator_type == 'LtE':
                return left <= right if (left is not None and right is not None) else False
        
        # Handle Boolean operations (and, or)
        elif ast_type == 'BoolOp':
            operator_type = type(ast.op).__name__
            
            if operator_type == 'And':
                return self._evaluate_filter(ast.left, item_dict) and self._evaluate_filter(ast.right, item_dict)
            elif operator_type == 'Or':
                return self._evaluate_filter(ast.left, item_dict) or self._evaluate_filter(ast.right, item_dict)
        
        return True
    
    def _get_value(self, node: ODataASTNode, item_dict: dict) -> Union[str, int, float, bool, None]:
        """Get value from AST node or item attribute."""
        node_type = type(node).__name__
        
        # Handle Identifier (field reference)
        if node_type == 'Identifier':
            # Map OData field name to Python field name
            field_name = str(node.name)
            python_field = self._map_field_name(field_name)
            value = item_dict.get(python_field)
            # Convert enum to string for comparison
            if hasattr(value, 'value'):
                return value.value
            return value
        
        # Handle literal values (String, Integer, Float, Boolean)
        elif node_type == 'String':
            return str(node.val)
        elif node_type == 'Integer':
            return int(node.val)
        elif node_type == 'Float':
            return float(node.val)
        elif node_type == 'Boolean':
            return bool(node.val)
        
        # Default
        return node
    
    def _apply_odata_filter(self, items: List, filter_expr: str) -> List:
        """Apply OData filter expression to items."""
        if not filter_expr:
            return items
        
        try:
            # Parse OData filter expression
            lexer = grammar.ODataLexer()
            parser = grammar.ODataParser()
            ast = parser.parse(lexer.tokenize(filter_expr))
            
            # Filter items based on parsed expression
            filtered_items = []
            for item in items:
                item_dict = item.model_dump()
                if self._evaluate_filter(ast, item_dict):
                    filtered_items.append(item)
            
            return filtered_items
        except Exception as e:
            raise Tool.ExecutionError(f"Invalid OData filter expression: {str(e)}")
    
    def _apply_ordering(self, items: List, orderby: Optional[str]) -> List:
        """Apply ordering to items."""
        if not orderby:
            return items
        
        # Parse orderby: "fieldName" or "fieldName asc" or "fieldName desc"
        parts = orderby.strip().split()
        if len(parts) == 0:
            return items
        
        field_name = parts[0]
        python_field = self._map_field_name(field_name)
        reverse = len(parts) > 1 and parts[1].lower() == 'desc'
        
        try:
            return sorted(items, key=lambda x: getattr(x, python_field) or "", reverse=reverse)
        except AttributeError:
            raise Tool.ExecutionError(f"Invalid orderby field: {field_name}")
    
    def _apply_select(self, items: List, select: Optional[str]) -> List:
        """Apply field selection to items."""
        if not select:
            return items
        
        # Parse select fields
        camel_fields = [f.strip() for f in select.split(',')]
        python_fields = [self._map_field_name(f) for f in camel_fields]
        
        # Create new items with only selected fields
        result_items = []
        model_class = type(items[0]) if items else None
        
        if not model_class:
            return items
        
        for item in items:
            item_dict = item.model_dump()
            selected_dict = {field: item_dict.get(field) for field in python_fields if field in item_dict}
            
            # Ensure required fields are included
            if hasattr(item, 'get_id'):
                id_val = item.get_id()
                # Add the ID field based on model type
                if hasattr(item, 'candidate_id'):
                    selected_dict['candidate_id'] = id_val
                elif hasattr(item, 'requisition_id'):
                    selected_dict['requisition_id'] = id_val
            
            # Add required fields from original model
            for field_name, field_info in model_class.model_fields.items():
                if field_info.is_required() and field_name not in selected_dict:
                    selected_dict[field_name] = item_dict.get(field_name)
            
            try:
                result_items.append(model_class.model_validate(selected_dict))
            except Exception:
                # If validation fails, include the original item
                result_items.append(item)
        
        return result_items
    
    async def run(self, db: InMemoryDatabase, request: AvatureGetItemsInput) -> AvatureGetItemsOutput:
        """Execute the tool logic."""
        # Validate table name
        if request.table not in self.TABLE_MODELS:
            raise Tool.ExecutionError(
                f"Invalid table name: {request.table}. "
                f"Valid tables are: {', '.join(self.TABLE_MODELS.keys())}"
            )
        
        # Get the model class for this table
        model_class = self.TABLE_MODELS[request.table]
        
        # Get all items from the table
        all_items = db.get_all(model_class)
        
        # Apply OData filter
        filtered_items = self._apply_odata_filter(all_items, request.filter)
        
        # Apply ordering
        ordered_items = self._apply_ordering(filtered_items, request.orderby)
        
        # Apply pagination (skip and top)
        skip = request.skip if request.skip is not None else 0
        top = request.top if request.top is not None else 100
        paginated_items = ordered_items[skip:skip + top]
        
        # Apply field selection
        result_items = self._apply_select(paginated_items, request.select)
        
        return AvatureGetItemsOutput(items=result_items)
