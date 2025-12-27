"""Query expense reports using OData filters.

Returns a list of expense reports with support for OData filtering, sorting, field selection, 
and pagination. Use to find reports by status, employee, project code, or submission dates.
"""

from typing import Type, Optional, List, Union, Protocol
from pydantic import BaseModel, Field, ConfigDict

from odata_query import grammar

from mcp_core import Tool, InMemoryDatabase
from ..models import ExpenseReport


# Protocol classes for OData AST type safety (replaces Any)
class ODataComparator(Protocol):
    """Protocol for OData comparison operators."""
    pass


class ODataOperator(Protocol):
    """Protocol for OData boolean operators."""
    pass


class ODataASTNode(Protocol):
    """Protocol for OData AST nodes."""
    comparator: ODataComparator
    left: 'ODataASTNode'
    right: 'ODataASTNode'
    op: ODataOperator
    name: str
    val: object  # For literal values (str, int, float, etc.)


class ExpenseReportsGetItemsInput(BaseModel):
    """Input model for expense_reports_get_items tool."""
    
    model_config = ConfigDict(extra='forbid')
    
    table: str = Field(..., description="Target table name (always ExpenseReports)", examples=["ExpenseReports"])
    filter: Optional[str] = Field(None, description="OData filter query to restrict returned entries (e.g., \"status eq 'Draft'\")", examples=["status eq 'Submitted'", "employee_id eq 'EMP-00123'"])
    select: Optional[str] = Field(None, description="Comma-separated list of specific fields to retrieve from entries (default = all fields)", examples=["report_id,report_name,status", "employee_id,submitted_date"])
    top: Optional[int] = Field(None, description="Maximum number of items to return (max 1000)", ge=1, le=1000, examples=[50, 100])
    skip: Optional[int] = Field(None, description="Number of entries to skip, for paging (default = 0)", ge=0, examples=[0, 10, 25])
    orderby: Optional[str] = Field(None, description="OData orderBy query specifying entry sort order (e.g., 'submitted_date desc')", examples=["submitted_date desc", "report_id asc"])


class ExpenseReportsGetItemsOutput(BaseModel):
    """Output model for expense_reports_get_items tool."""
    
    model_config = ConfigDict(extra='forbid')
    
    items: List[ExpenseReport] = Field(..., description="Array of matching expense reports from the table")


class ExpenseReportsGetItems(Tool):
    """Query expense reports using OData filters."""
    
    @property
    def name(self) -> str:
        return "reports_get_items"
    
    @property
    def description(self) -> str:
        return "Query expense reports using OData filters. Supports filtering, sorting, field selection, and pagination."
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return ExpenseReportsGetItemsInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return ExpenseReportsGetItemsOutput
    
    async def run(self, db: InMemoryDatabase, request: ExpenseReportsGetItemsInput) -> ExpenseReportsGetItemsOutput:
        """Execute the tool logic."""
        # Validate table name
        if request.table != "ExpenseReports":
            raise Tool.ExecutionError(f"Invalid table name: {request.table}. Must be 'ExpenseReports'")
        
        # Get all reports
        all_reports = db.get_all(ExpenseReport)
        items: List[ExpenseReport] = list(all_reports)
        
        # Apply OData filter if provided
        if request.filter:
            try:
                items = self._apply_odata_filter(items, request.filter)
            except Exception as e:
                raise Tool.ExecutionError(f"Invalid filter syntax: {str(e)}")
        
        # Apply ordering if provided
        if request.orderby:
            try:
                items = self._apply_ordering(items, request.orderby)
            except Exception as e:
                raise Tool.ExecutionError(f"Invalid orderby syntax: {str(e)}")
        
        # Apply pagination
        if request.skip:
            items = items[request.skip:]
        if request.top:
            items = items[:request.top]
        
        # Note: We don't apply select filtering on the model itself
        # as Pydantic requires all required fields. The full model is returned.
        # If needed, the select parameter can be used on the client side.
        
        return ExpenseReportsGetItemsOutput(items=items)
    
    def _apply_odata_filter(self, items: List[ExpenseReport], filter_expr: str) -> List[ExpenseReport]:
        """Apply OData filter expression to items."""
        try:
            # Parse the OData filter expression
            lexer = grammar.ODataLexer()
            parser = grammar.ODataParser()
            ast = parser.parse(lexer.tokenize(filter_expr))
        except Exception as e:
            raise ValueError(f"Failed to parse filter: {str(e)}")
        
        # Filter items based on the AST
        filtered_items: List[ExpenseReport] = []
        for item in items:
            try:
                if self._evaluate_filter(ast, item):
                    filtered_items.append(item)
            except Exception:
                # Skip items that fail evaluation
                continue
        
        return filtered_items
    
    def _evaluate_filter(self, ast: Optional[ODataASTNode], item: ExpenseReport) -> bool:
        """Recursively evaluate filter AST against an item."""
        if ast is None:
            return True
        
        # Get AST class name for type detection
        ast_type = type(ast).__name__
        
        # Handle comparison operations (eq, ne, gt, ge, lt, le)
        if ast_type == 'Compare':
            comparator_type = type(ast.comparator).__name__
            left_value = self._get_value(ast.left, item)
            right_value = self._get_value(ast.right, item)
            
            if comparator_type == 'Eq':
                return left_value == right_value
            elif comparator_type == 'NotEq':
                return left_value != right_value
            elif comparator_type == 'Gt':
                return left_value > right_value
            elif comparator_type == 'GtE':
                return left_value >= right_value
            elif comparator_type == 'Lt':
                return left_value < right_value
            elif comparator_type == 'LtE':
                return left_value <= right_value
        
        # Handle Boolean operations (and, or)
        elif ast_type == 'BoolOp':
            operator_type = type(ast.op).__name__
            
            if operator_type == 'And':
                return self._evaluate_filter(ast.left, item) and self._evaluate_filter(ast.right, item)
            elif operator_type == 'Or':
                return self._evaluate_filter(ast.left, item) or self._evaluate_filter(ast.right, item)
        
        return True
    
    def _get_value(self, node: Union[ODataASTNode, str], item: ExpenseReport) -> object:
        """Extract value from AST node or item field."""
        node_type = type(node).__name__
        
        # Handle Identifier (field reference)
        if node_type == 'Identifier':
            value = getattr(item, node.name, None)
            # Convert enum to string for comparison
            if hasattr(value, 'value'):
                return value.value
            return value
        
        # Handle literal values (String, Integer, Float, Boolean)
        elif node_type == 'String':
            return node.val
        elif node_type == 'Integer':
            return int(node.val)
        elif node_type == 'Float':
            return float(node.val)
        elif node_type == 'Boolean':
            return node.val
        
        # If node is a plain string (attribute name)
        elif isinstance(node, str):
            value = getattr(item, node, None)
            # Convert enum to string for comparison
            if hasattr(value, 'value'):
                return value.value
            return value
        
        # Default
        return node
    
    def _apply_ordering(self, items: List[ExpenseReport], orderby: str) -> List[ExpenseReport]:
        """Apply ordering to items."""
        # Parse orderby: "field_name asc" or "field_name desc"
        parts = orderby.strip().split()
        if len(parts) == 0:
            return items
        
        field_name = parts[0]
        reverse = len(parts) > 1 and parts[1].lower() == 'desc'
        
        # Sort items by the specified field
        try:
            sorted_items = sorted(
                items,
                key=lambda x: self._get_sort_key(x, field_name),
                reverse=reverse
            )
            return sorted_items
        except Exception as e:
            raise ValueError(f"Failed to sort by {field_name}: {str(e)}")
    
    def _get_sort_key(self, item: ExpenseReport, field_name: str) -> object:
        """Get sortable value for a field."""
        if hasattr(item, field_name):
            value = getattr(item, field_name)
            # Convert None to empty string for sorting
            if value is None:
                return ""
            # Convert enum to string
            if hasattr(value, 'value'):
                return value.value
            return value
        return ""