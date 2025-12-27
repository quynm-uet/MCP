"""Tool for querying Azure AD records with OData filters."""

from typing import Type, List, Union, Optional, Protocol
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool, InMemoryDatabase
from ..models import User, Device, GroupMembership

try:
    from odata_query import grammar
except ImportError:
    grammar = None  # type: ignore


# Protocol classes for OData AST nodes (no Any types!)
class ODataComparator(Protocol):
    """Protocol for OData comparison operators."""
    left: 'ODataASTNode'
    right: 'ODataASTNode'


class ODataOperator(Protocol):
    """Protocol for OData logical operators."""
    left: 'ODataASTNode'
    right: 'ODataASTNode'


class ODataASTNode(Protocol):
    """Protocol for any OData AST node."""
    pass


class AzureadGetItemsInput(BaseModel):
    """Input schema for azuread_get_items with OData support."""
    
    model_config = ConfigDict(extra='forbid')
    
    table: str = Field(
        ..., 
        description="Target table name: Users, Devices, or GroupMemberships",
        examples=["Users"]
    )
    filter: Optional[str] = Field(
        None,
        description="OData $filter expression (e.g., \"accountEnabled eq true and mfaStatus eq 'Not Registered'\")",
        examples=["accountEnabled eq true"]
    )
    select: Optional[str] = Field(
        None,
        description="Comma-separated list of fields to return",
        examples=["user_id,email,mfa_status"]
    )
    orderby: Optional[str] = Field(
        None,
        description="Field to sort by with direction: 'field asc' or 'field desc'",
        examples=["email asc"]
    )
    top: Optional[int] = Field(
        100,
        description="Maximum number of items to return (default: 100)",
        examples=[50]
    )
    skip: Optional[int] = Field(
        0,
        description="Number of items to skip for pagination (default: 0)",
        examples=[0]
    )


class AzureadGetItemsOutput(BaseModel):
    """Output schema for azuread_get_items."""
    
    model_config = ConfigDict(extra='forbid')
    
    items: List[Union[User, Device, GroupMembership]] = Field(
        ..., 
        description="Array of matching items"
    )


# Mapping of table names to model classes
TABLE_MODELS = {
    "Users": User,
    "Devices": Device,
    "GroupMemberships": GroupMembership,
}

# Mapping of camelCase OData field names to snake_case Python field names
FIELD_NAME_MAPPING = {
    "accountEnabled": "account_enabled",
    "accountStatus": "account_status",
    "mfaStatus": "mfa_status",
    "lastSignin": "last_signin",
    "powerbiLicense": "powerbi_license",
    "licenseStatus": "license_status",
    "usbAccessEnabled": "usb_access_enabled",
    "userId": "user_id",
    "deviceId": "device_id",
    "wipeCommand": "wipe_command",
    "disabledReason": "disabled_reason",
    "groupId": "group_id",
    "groupName": "group_name",
    "addedAt": "added_at",
    "addedBy": "added_by",
    "expirationDate": "expiration_date",
}


class AzureadGetItems(Tool):
    """Query records from a table using OData filters."""
    
    @property
    def name(self) -> str:
        return "get_items"
    
    @property
    def description(self) -> str:
        return "Query records from Azure AD table using Microsoft Graph OData syntax"
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return AzureadGetItemsInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return AzureadGetItemsOutput
    
    def _apply_odata_filter(self, items: List[Union[User, Device, GroupMembership]], filter_expr: str) -> List[Union[User, Device, GroupMembership]]:
        """Apply OData filter expression to items."""
        if not grammar:
            raise Tool.ExecutionError("odata-query library not available for filtering")
        
        try:
            # Parse OData filter expression
            lexer = grammar.ODataLexer()
            parser = grammar.ODataParser()
            ast = parser.parse(lexer.tokenize(filter_expr))
            
            # Filter items based on AST
            filtered = [item for item in items if self._evaluate_filter(ast, item)]
            return filtered
        except Exception as e:
            raise Tool.ExecutionError(f"Invalid OData filter expression: {str(e)}")
    
    def _evaluate_filter(self, node: ODataASTNode, item: Union[User, Device, GroupMembership]) -> bool:
        """Recursively evaluate OData AST node against an item."""
        node_type = type(node).__name__
        
        if node_type == 'Compare':
            comparator = node  # type: ODataComparator
            left_val = self._get_value(comparator.left, item)
            right_val = self._get_value(comparator.right, item)
            
            # Get operator from node
            op = getattr(node, 'comparator', None)
            if op is None:
                # Try alternative attribute names
                for attr in ['op', 'operator', 'comparator']:
                    if hasattr(node, attr):
                        op = getattr(node, attr)
                        break
            
            # Convert operator object to string
            op_str = str(type(op).__name__).lower() if op else None
            
            if op_str == 'eq':
                return left_val == right_val
            elif op_str == 'ne' or op_str == 'noteq':
                return left_val != right_val
            elif op_str == 'gt':
                return left_val > right_val if left_val is not None and right_val is not None else False
            elif op_str == 'ge':
                return left_val >= right_val if left_val is not None and right_val is not None else False
            elif op_str == 'lt':
                return left_val < right_val if left_val is not None and right_val is not None else False
            elif op_str == 'le':
                return left_val <= right_val if left_val is not None and right_val is not None else False
            else:
                raise Tool.ExecutionError(f"Unsupported operator: {op_str}")
        
        elif node_type == 'BoolOp':
            operator = node  # type: ODataOperator
            left_result = self._evaluate_filter(operator.left, item)
            right_result = self._evaluate_filter(operator.right, item)
            
            # Get boolean operator
            op = getattr(node, 'operator', None)
            if op is None:
                for attr in ['op', 'bool_op', 'operator']:
                    if hasattr(node, attr):
                        op = getattr(node, attr)
                        break
            
            # Convert operator object to string
            op_str = str(type(op).__name__).lower() if op else None
            
            if op_str == 'and':
                return left_result and right_result
            elif op_str == 'or':
                return left_result or right_result
            else:
                raise Tool.ExecutionError(f"Unsupported boolean operator: {op_str}")
        
        else:
            raise Tool.ExecutionError(f"Unsupported AST node type: {node_type}")
    
    def _get_value(self, node: ODataASTNode, item: Union[User, Device, GroupMembership]) -> Union[str, int, float, bool, None]:
        """Extract value from AST node or item attribute."""
        node_type = type(node).__name__
        
        if node_type == 'Identifier':
            # Get field name and convert from camelCase to snake_case
            field_name = str(getattr(node, 'name', ''))
            python_field = FIELD_NAME_MAPPING.get(field_name, field_name)
            value = getattr(item, python_field, None)
            
            # Handle enum values
            if hasattr(value, 'value'):
                return value.value
            return value
        
        elif node_type == 'String':
            return str(getattr(node, 'val', ''))
        
        elif node_type == 'Integer':
            return int(getattr(node, 'val', 0))
        
        elif node_type == 'Float':
            return float(getattr(node, 'val', 0.0))
        
        elif node_type == 'Boolean':
            val = getattr(node, 'val', False)
            if isinstance(val, str):
                return val.lower() == 'true'
            return bool(val)
        
        else:
            raise Tool.ExecutionError(f"Unsupported value node type: {node_type}")
    
    def _apply_ordering(self, items: List[Union[User, Device, GroupMembership]], orderby: str) -> List[Union[User, Device, GroupMembership]]:
        """Sort items by specified field and direction."""
        parts = orderby.strip().split()
        if len(parts) == 0:
            return items
        
        field = parts[0]
        direction = parts[1].lower() if len(parts) > 1 else 'asc'
        
        if direction not in ['asc', 'desc']:
            raise Tool.ExecutionError(f"Invalid sort direction: {direction}. Use 'asc' or 'desc'")
        
        # Convert camelCase to snake_case if needed
        python_field = FIELD_NAME_MAPPING.get(field, field)
        
        try:
            sorted_items = sorted(
                items,
                key=lambda x: self._get_sort_key(x, python_field),
                reverse=(direction == 'desc')
            )
            return sorted_items
        except Exception as e:
            raise Tool.ExecutionError(f"Failed to sort by field '{field}': {str(e)}")
    
    def _get_sort_key(self, item: Union[User, Device, GroupMembership], field: str) -> Union[str, int, float, bool]:
        """Get sortable value for a field."""
        value = getattr(item, field, None)
        
        # Handle enum values
        if hasattr(value, 'value'):
            return value.value
        
        # Handle None values (sort them last)
        if value is None:
            return ''  # Empty string sorts after other strings
        
        return value
    
    async def run(self, db: InMemoryDatabase, request: AzureadGetItemsInput) -> AzureadGetItemsOutput:
        """Execute the tool to get items with OData query support."""
        # Validate table name
        if request.table not in TABLE_MODELS:
            raise Tool.ExecutionError(
                f"Invalid table name: {request.table}. "
                f"Must be one of: {', '.join(TABLE_MODELS.keys())}"
            )
        
        # Get model class for the table
        model_class = TABLE_MODELS[request.table]
        
        # Get all items of this type
        items = db.get_all(model_class)
        
        # Apply OData filter if provided
        if request.filter:
            items = self._apply_odata_filter(items, request.filter)
        
        # Apply ordering if provided
        if request.orderby:
            items = self._apply_ordering(items, request.orderby)
        
        # Apply pagination (skip and top)
        skip = request.skip if request.skip is not None else 0
        top = request.top if request.top is not None else 100
        
        items = items[skip:skip + top]
        
        # Apply field selection if provided
        if request.select:
            selected_fields = [f.strip() for f in request.select.split(',')]
            # Convert to dicts and filter fields
            filtered_items = []
            for item in items:
                item_dict = item.model_dump()
                filtered_dict = {k: v for k, v in item_dict.items() if k in selected_fields}
                # Reconstruct the model with only selected fields
                filtered_items.append(model_class(**{**item.model_dump(), **filtered_dict}))
            items = filtered_items
        
        return AzureadGetItemsOutput(items=items)
