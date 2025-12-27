"""Query records from a table using filters.

Returns a list of records from the specified Jira table. Supports OData filtering,
sorting, field selection, and pagination. Use to find tickets by status, priority,
assignee, requester, or to query hardware assets by assignment or warranty status.
"""

from typing import Any, List, Optional, Protocol, Type, Union
from pydantic import BaseModel, Field, ConfigDict
from odata_query.grammar import ODataLexer, ODataParser

from mcp_core import Tool, InMemoryDatabase
from ..models import Ticket, HardwareAsset, TableName


# Protocol classes for OData AST nodes structure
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
    val: Any


class JiraGetItemsInput(BaseModel):
    """Input model for jira_get_items tool."""
    
    model_config = ConfigDict(extra="forbid")
    
    table: TableName = Field(
        ...,
        description="Target table name.",
        examples=[TableName.TICKETS]
    )
    filter: Optional[str] = Field(
        None,
        description="OData filter query to restrict returned entries (e.g., \"status eq 'Open'\").",
        examples=["status eq 'Open'", "priority eq 'High'", "assigned_to eq 'EMP-00123'"]
    )
    select: Optional[str] = Field(
        None,
        description="Comma-separated list of specific fields to retrieve from entries (default = all fields).",
        examples=["ticket_id,summary,status", "asset_id,model"]
    )
    top: Optional[int] = Field(
        None,
        description="Maximum number of items to return.",
        ge=1,
        le=1000,
        examples=[50, 100]
    )
    skip: Optional[int] = Field(
        None,
        description="Number of entries to skip, for paging (default = 0).",
        ge=0,
        examples=[0, 10, 25]
    )
    orderby: Optional[str] = Field(
        None,
        description="OData orderBy query specifying entry sort order (e.g., 'due_date desc').",
        examples=["due_date desc", "ticket_id asc"]
    )


class JiraGetItemsOutput(BaseModel):
    """Output model for jira_get_items tool."""
    
    model_config = ConfigDict(extra='forbid')
    
    items: List[Union[Ticket, HardwareAsset]] = Field(
        ...,
        description="Array of matching items from the specified table."
    )


class JiraGetItems(Tool):
    """Query records from a table using OData filters."""
    
    # Map table names to model classes
    TABLE_MODELS = {
        TableName.TICKETS: Ticket,
        TableName.HARDWARE_ASSETS: HardwareAsset,
    }
    
    @property
    def name(self) -> str:
        return "get_items"
    
    @property
    def description(self) -> str:
        return (
            "Query records from a Jira table using OData filters. "
            "Supports filtering, sorting, field selection, and pagination."
        )
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return JiraGetItemsInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return JiraGetItemsOutput
    
    async def run(self, db: InMemoryDatabase, request: JiraGetItemsInput) -> JiraGetItemsOutput:
        """Execute the tool to query items from a table."""
        try:
            # 1. Validate table and get model class
            model_class = self.TABLE_MODELS.get(request.table)
            if not model_class:
                raise Tool.ExecutionError(f"Unknown table: {request.table.value}. Valid tables: Tickets, HardwareAssets")
            
            # 2. Get all records
            collection = db.get_all(model_class)
            
            # 3. Apply OData filter
            filtered_items = collection
            if request.filter:
                filtered_items = self._apply_odata_filter(collection, request.filter)
            
            # 4. Apply ordering
            if request.orderby:
                filtered_items = self._apply_ordering(filtered_items, request.orderby)
            
            # 5. Apply paging
            skip = request.skip or 0
            top = request.top or 1000
            top = min(top, 1000)  # Max 1000
            
            paged_items = filtered_items[skip:skip + top]
            
            return JiraGetItemsOutput(items=paged_items)
            
        except Tool.ExecutionError:
            raise
        except Exception as e:
            raise Tool.ExecutionError(f"Failed to query items: {str(e)}")
    
    def _apply_odata_filter(self, items: List[Union[Ticket, HardwareAsset]], filter_expr: str) -> List[Union[Ticket, HardwareAsset]]:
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
    
    def _evaluate_filter(self, ast: Optional[ODataASTNode], item: Union[Ticket, HardwareAsset]) -> bool:
        """Evaluate a parsed OData filter AST against an item.
        
        CRITICAL: Use correct comparator class names from odata_query library:
        - 'NotEq' (not 'Ne') for != operator
        - 'GtE' (not 'Ge') for >= operator  
        - 'LtE' (not 'Le') for <= operator
        """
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
            elif comparator_type in ('Ne', 'NotEq', 'NotEqual'):  # Handle multiple variants
                return left != right
            elif comparator_type == 'Gt':
                return left > right
            elif comparator_type == 'GtE':  # CRITICAL: Use 'GtE', not 'Ge'
                return left >= right
            elif comparator_type == 'Lt':
                return left < right
            elif comparator_type == 'LtE':  # CRITICAL: Use 'LtE', not 'Le'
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
    
    def _get_value(self, node: Union[ODataASTNode, str], item: Union[Ticket, HardwareAsset]) -> Any:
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
    
    def _apply_ordering(self, items: List[Union[Ticket, HardwareAsset]], orderby: str) -> List[Union[Ticket, HardwareAsset]]:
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
    
    def _get_primary_keys(self, table: TableName) -> List[str]:
        """Get primary key field(s) for a table."""
        primary_keys_map = {
            TableName.TICKETS: ["ticket_id"],
            TableName.HARDWARE_ASSETS: ["asset_id"],
        }
        return primary_keys_map.get(table, [])
