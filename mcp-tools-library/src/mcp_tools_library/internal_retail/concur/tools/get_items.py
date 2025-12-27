"""Tool for querying items from a Concur table using OData filters."""

from typing import Any, Dict, List, Optional, Type

from mcp_core import InMemoryDatabase, Tool
from pydantic import BaseModel, ConfigDict, Field
from odata_query.grammar import ODataLexer, ODataParser

from ..models import (
    TableName,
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
)


class GetItemsInput(BaseModel):
    """Input model for GetItems tool."""

    model_config = ConfigDict(extra="forbid")

    table: TableName = Field(
        ...,
        description="Target table name.",
        examples=[TableName.USERS]
    )
    filter: Optional[str] = Field(
        default=None,
        description="OData filter query to restrict returned entries (e.g., \"email eq 'user@example.com'\").",
        examples=["email eq 'user@example.com'", "status eq 'pending'"]
    )
    select: Optional[str] = Field(
        default=None,
        description="Comma-separated list of specific fields to retrieve from entries (default = all fields).",
        examples=["user_id,email", "report_id,total_amount"]
    )
    top: Optional[int] = Field(
        default=None,
        description="Maximum number of items to return.",
        ge=1,
        le=1000,
        examples=[50, 100]
    )
    skip: Optional[int] = Field(
        default=None,
        description="Number of entries to skip, for paging (default = 0).",
        ge=0,
        examples=[0, 10, 25]
    )
    orderby: Optional[str] = Field(
        default=None,
        description="OData orderBy query specifying entry sort order (e.g., 'post_date desc').",
        examples=["post_date desc", "created_date asc"]
    )


class GetItemsOutput(BaseModel):
    """Output model for GetItems tool."""

    model_config = ConfigDict(extra="forbid")

    items: List[Dict[str, Any]] = Field(
        ...,
        description="Array of matching items. Fields are dynamic per table."
    )


class GetItems(Tool):
    """Tool for querying items from a Concur table using filters."""

    # Table name to model class mapping
    TABLE_MODELS = {
        "Users": User,
        "TravelRequests": TravelRequest,
        "CorporateCardTransactions": CorporateCardTransaction,
        "CardTransactionDisputes": CardTransactionDispute,
        "ExpenseItems": ExpenseItem,
        "ExpenseReports": ExpenseReport,
        "ExpenseLines": ExpenseLine,
        "Receipts": Receipt,
        "CostCenters": CostCenter,
        "Projects": Project,
        "ReportExports": ReportExport,
    }

    # Table name to primary key field mapping
    TABLE_PRIMARY_KEYS = {
        "Users": "user_id",
        "TravelRequests": "request_id",
        "CorporateCardTransactions": "txn_id",
        "CardTransactionDisputes": "txn_id",
        "ExpenseItems": "id",
        "ExpenseReports": "report_id",
        "ExpenseLines": "line_id",
        "Receipts": "receipt_id",
        "CostCenters": "cost_center_code",
        "Projects": "project_code",
        "ReportExports": "export_id",
    }

    @property
    def name(self) -> str:
        return "get_items"

    @property
    def description(self) -> str:
        return (
            "Returns a list of items from a specified Concur table, supporting advanced querying via OData filters, "
            "sorting, paging, and field selection. The output is dynamic and matches the fields of the selected table, "
            "returning only the items matching provided criteria."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetItemsInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetItemsOutput

    async def run(self, db: InMemoryDatabase, request: GetItemsInput) -> GetItemsOutput:
        """Execute the tool to query items from a table."""
        try:
            # Get table name value from enum
            table_name = request.table.value

            # Validate table name
            if table_name not in self.TABLE_MODELS:
                raise Tool.ExecutionError(
                    f"Table '{table_name}' does not exist. "
                    f"Available tables: {', '.join(self.TABLE_MODELS.keys())}"
                )

            # Get model class
            model_class = self.TABLE_MODELS[table_name]

            # Get all records for this table
            collection = db.get_all(model_class)

            # Apply OData filter
            filtered_items = collection
            if request.filter:
                filtered_items = self._apply_odata_filter(collection, request.filter)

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
                result_items = self._apply_select(result_items, request.select, table_name)

            return GetItemsOutput(items=result_items)

        except Tool.ExecutionError:
            raise
        except Exception as e:
            raise Tool.ExecutionError(f"Failed to query items: {str(e)}")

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
            # If parsing fails, raise an error instead of silently returning all items
            raise Tool.ExecutionError(f"Failed to parse OData filter: {str(e)}")

    def _evaluate_filter(self, ast: Any, item: Any) -> bool:
        """Evaluate a parsed OData filter AST against an item."""
        if ast is None:
            return True

        # Get AST class name for type detection
        ast_type = type(ast).__name__

        # Handle Compare operations (eq, ne, gt, ge, lt, le)
        if ast_type == 'Compare':
            comparator_type = type(ast.comparator).__name__
            left = self._get_value(ast.left, item)
            right = self._get_value(ast.right, item)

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

        # Handle Boolean operations (and, or)
        elif ast_type == 'BoolOp':
            operator_type = type(ast.op).__name__

            if operator_type == 'And':
                # For 'and' operations, evaluate left and right
                return self._evaluate_filter(ast.left, item) and self._evaluate_filter(ast.right, item)
            elif operator_type == 'Or':
                # For 'or' operations, evaluate left and right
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
                return value.value  # type: ignore
            return value

        # Default
        return node

    def _apply_ordering(self, items: List[Any], orderby: str) -> List[Any]:
        """Apply ordering to items."""
        # Parse orderby expression (e.g., "post_date desc" or "created_date asc")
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
        table: str
    ) -> List[Dict[str, Any]]:
        """Apply field selection to items."""
        # Parse comma-separated fields
        fields = [f.strip() for f in select_expr.split(',')]

        # Determine primary key to always include
        primary_key = self.TABLE_PRIMARY_KEYS[table]

        # Combine select fields with primary key
        all_fields = set(fields + [primary_key])

        # Filter each item to only include selected fields
        selected_items = []
        for item in items:
            selected_item = {}
            for field in all_fields:
                if "." in field:
                    # Handle nested fields like "dates.start"
                    parts = field.split(".")
                    current = item
                    try:
                        for part in parts[:-1]:
                            current = current.get(part, {})
                        if isinstance(current, dict) and parts[-1] in current:
                            # Create nested structure
                            if parts[0] not in selected_item:
                                selected_item[parts[0]] = {}
                            selected_item[parts[0]][parts[-1]] = current[parts[-1]]
                    except (KeyError, TypeError):
                        pass
                else:
                    if field in item:
                        selected_item[field] = item[field]
            selected_items.append(selected_item)

        return selected_items
