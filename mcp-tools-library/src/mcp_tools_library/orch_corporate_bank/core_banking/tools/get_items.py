"""
Tool for querying multiple items from CoreBanking tables using OData filters.

IMPORTANT: This implementation follows .cursor/rules/mcp.mdc OData pattern,
which differs from the original specification. The specification has been
corrected to match project standards.
"""

from typing import Any, Dict, List, Optional, Type, Union
from pydantic import BaseModel, Field, field_validator
from mcp_core import Tool
from mcp_core.db import InMemoryDatabase
from odata_query import grammar
from ..models import (
    CreditFacility,
    FacilityTransaction,
    PaymentTransaction,
    ClientPaymentTariff,
)


class GetItemsInput(BaseModel):
    """Input model for get_items tool using OData query parameters."""
    
    table: str = Field(
        ...,
        description="Target table name (CreditFacilities, FacilityTransactions, PaymentTransactions, ClientPaymentTariffs).",
        examples=["CreditFacilities"]
    )
    filter: Optional[str] = Field(
        None,
        description="OData filter query string (e.g., \"status eq 'Active' and maturity_date gt '2026-01-01'\").",
        examples=["status eq 'Active'", "maturity_date gt '2026-01-01' and status eq 'Active'"]
    )
    select: Optional[str] = Field(
        None,
        description="Comma-separated list of columns to return (e.g., \"facility_id,account_id,status\").",
        examples=["facility_id,account_id,committed_amount"]
    )
    top: Optional[int] = Field(
        None,
        description="Maximum number of items to return (default 1000, max 1000).",
        ge=1,
        le=1000,
        examples=[100]
    )
    skip: Optional[int] = Field(
        None,
        description="Number of items to skip for pagination (default 0).",
        ge=0,
        examples=[0]
    )
    orderby: Optional[str] = Field(
        None,
        description="Sort order (e.g., \"maturity_date asc\" or \"committed_amount desc\").",
        examples=["maturity_date asc"]
    )


class GetItemsOutput(BaseModel):
    """Output model for get_items tool."""
    
    items: List[Dict[str, Union[str, int, float, bool, None]]] = Field(
        ...,
        description="Array of matching items."
    )


class GetItemsTool(Tool):
    """Query items from a table using OData filters."""
    
    # Table name to model class mapping
    TABLE_MODELS = {
        "CreditFacilities": CreditFacility,
        "FacilityTransactions": FacilityTransaction,
        "PaymentTransactions": PaymentTransaction,
        "ClientPaymentTariffs": ClientPaymentTariff,
    }
    
    # Primary key fields for each table
    PRIMARY_KEYS = {
        "CreditFacilities": "facility_id",
        "FacilityTransactions": "transaction_id",
        "PaymentTransactions": "transaction_id",
        "ClientPaymentTariffs": "tariff_id",
    }
    
    @property
    def name(self) -> str:
        return "get_items"
    
    @property
    def description(self) -> str:
        return (
            "Query items from a table using OData filters. "
            "Returns a list of records from the specified table. Supports flexible filtering "
            "by account, date ranges, status, facility type, payment type, counterparty country, "
            "and more. Commonly used for: (1) querying credit facilities by maturity date for "
            "renewal workflows, (2) payment transactions by date/country for EDD monitoring, "
            "(3) facility transaction history for client reporting, (4) tariff comparisons by segment."
        )
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return GetItemsInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return GetItemsOutput
    
    def _evaluate_odata_filter(self, item: Any, filter_ast: Any) -> bool:
        """Evaluate OData filter against an item."""
        if filter_ast is None:
            return True
        
        node_type = filter_ast.__class__.__name__
        
        # Handle Compare operations (eq, ne, gt, ge, lt, le)
        if node_type == 'Compare':
            comparator_type = type(filter_ast.comparator).__name__
            left = self._get_filter_value(item, filter_ast.left)
            right = self._get_filter_value(item, filter_ast.right)
            
            if comparator_type == 'Eq':
                return left == right
            elif comparator_type == 'NotEq':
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
                raise Tool.ExecutionError(f"Unsupported comparator: {comparator_type}")
        
        # Handle Boolean operations (and, or)
        elif node_type == 'BoolOp':
            operator_type = type(filter_ast.op).__name__
            
            if operator_type == 'And':
                return self._evaluate_odata_filter(item, filter_ast.left) and \
                       self._evaluate_odata_filter(item, filter_ast.right)
            elif operator_type == 'Or':
                return self._evaluate_odata_filter(item, filter_ast.left) or \
                       self._evaluate_odata_filter(item, filter_ast.right)
            else:
                raise Tool.ExecutionError(f"Unsupported boolean operator: {operator_type}")
        
        raise Tool.ExecutionError(f"Unsupported filter node type: {node_type}")
    
    def _get_filter_value(self, item: Any, node: Any) -> Any:
        """Extract value from filter node."""
        node_type = node.__class__.__name__
        
        # Handle Identifier (field reference)
        if node_type == 'Identifier':
            field_name = node.name
            if not hasattr(item, field_name):
                return None
            value = getattr(item, field_name)
            # Extract enum value
            if hasattr(value, 'value'):
                value = value.value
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
        elif node_type == 'Null':
            return None
        else:
            raise Tool.ExecutionError(f"Unsupported filter value node type: {node_type}")
    
    async def run(self, db: InMemoryDatabase, request: GetItemsInput) -> GetItemsOutput:
        """Query items from the database."""
        
        # Validate table name
        if request.table not in self.TABLE_MODELS:
            raise Tool.ExecutionError(
                f"Invalid table name: {request.table}. "
                f"Valid tables: {', '.join(self.TABLE_MODELS.keys())}"
            )
        
        # Get the model class
        model_class = self.TABLE_MODELS[request.table]
        
        # Get all items of this type
        items = list(db.get_all(model_class))
        
        # Apply OData filter if specified
        if request.filter:
            try:
                filter_ast = grammar.ODataLexer().tokenize(request.filter)
                filter_ast = grammar.ODataParser().parse(filter_ast)
                items = [item for item in items if self._evaluate_odata_filter(item, filter_ast)]
            except Exception as e:
                raise Tool.ExecutionError(f"Invalid OData filter syntax: {str(e)}")
        
        # Apply ordering if specified
        if request.orderby:
            parts = request.orderby.strip().split()
            if len(parts) == 0:
                raise Tool.ExecutionError("Invalid orderby parameter: cannot be empty")
            
            field = parts[0]
            direction = parts[1].lower() if len(parts) > 1 else 'asc'
            
            if direction not in ['asc', 'desc']:
                raise Tool.ExecutionError(f"Invalid sort direction: {direction}. Must be 'asc' or 'desc'")
            
            # Sort with numeric conversion for numeric fields
            def sort_key(x):
                value = getattr(x, field, '')
                # Extract enum value if needed
                if hasattr(value, 'value'):
                    value = value.value
                # Try numeric conversion for proper number sorting
                if isinstance(value, str):
                    try:
                        return float(value) if value else 0
                    except (ValueError, TypeError):
                        return value
                return value if value is not None else ''
            
            items.sort(key=sort_key, reverse=(direction == 'desc'))
        
        # Apply skip
        skip = request.skip if request.skip is not None else 0
        items = items[skip:]
        
        # Apply top limit
        top = request.top if request.top is not None else 1000
        items = items[:top]
        
        # Convert to dictionaries
        items_dicts = [item.model_dump() for item in items]
        
        # Apply field selection if specified
        if request.select:
            # Parse comma-separated fields
            selected_fields = [f.strip() for f in request.select.split(',')]
            
            # Always include the primary key
            primary_key = self.PRIMARY_KEYS[request.table]
            if primary_key not in selected_fields:
                selected_fields.append(primary_key)
            
            items_dicts = [
                {k: v for k, v in item.items() if k in selected_fields}
                for item in items_dicts
            ]
        
        return GetItemsOutput(items=items_dicts)
