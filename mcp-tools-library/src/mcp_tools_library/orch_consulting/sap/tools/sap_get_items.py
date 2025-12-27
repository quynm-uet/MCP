from typing import Type, Optional, List, Dict, Union
from enum import Enum

from pydantic import BaseModel, Field, ConfigDict
from odata_query.grammar import ODataLexer, ODataParser

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

from ..models import ProjectCode, ClientContract


DynamicValue = Union[str, None, List[str]]
DynamicDict = Dict[str, DynamicValue]


def _raw(v: Union[str, None, List[str], Enum]) -> DynamicValue:
    if isinstance(v, Enum):
        return v.value
    return v


class SapGetItemsInput(BaseModel):
    """Input model with full OData support."""

    model_config = ConfigDict(extra="forbid")

    table: str = Field(
        ...,
        description="Target table name: ProjectCodes or ClientContracts",
        examples=["ProjectCodes"],
    )

    filter: Optional[str] = Field(
        None,
        description=(
            "OData filter expression. Example: "
            "\"project_status eq 'Active' and project_partner_id eq 'EMP-00555'\""
        ),
        examples=["project_status eq 'Active'"],
    )

    select: Optional[str] = Field(
        None,
        description="Comma-separated list of fields to include (default = all fields)",
        examples=["project_code,project_name,project_status"],
    )

    orderby: Optional[str] = Field(
        None,
        description="Sort entries using OData syntax (e.g., 'project_code desc')",
        examples=["project_code asc"],
    )

    top: Optional[int] = Field(
        None,
        description="Maximum number of entries to return (default: 1000, max: 1000)",
        ge=1,
        le=1000,
        examples=[50],
    )

    skip: Optional[int] = Field(
        None,
        description="Number of entries to skip (paging)",
        ge=0,
        examples=[10],
    )


class SapGetItemsOutput(BaseModel):

    model_config = ConfigDict(extra="forbid")

    items: List[DynamicDict] = Field(
        ...,
        description="Array of matching entries in strict (non-Any) dynamic object format.",
    )


class SapGetItemsTool(Tool):

    TABLES = {
        "ProjectCodes": ProjectCode,
        "ClientContracts": ClientContract,
    }

    PRIMARY_KEYS = {
        "ProjectCodes": ["project_code"],
        "ClientContracts": ["contract_id"],
    }

    @property
    def name(self) -> str:
        return "get_items"

    @property
    def description(self) -> str:
        return (
            "Returns a list of records from the specified SAP FI table. "
            "Supports flexible filtering on any field. "
            "Used for project validation, access control, and contract lookups."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return SapGetItemsInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return SapGetItemsOutput

    async def run(self, db: InMemoryDatabase, request: SapGetItemsInput):

        if request.table not in self.TABLES:
            raise self.ExecutionError(
                f"Table '{request.table}' is not supported. "
                f"Supported tables: ProjectCodes, ClientContracts."
            )

        Model = self.TABLES[request.table]
        rows = db.get_all(Model)

        if request.filter:
            rows = self._apply_odata_filter(rows, request.filter)

        if request.orderby:
            rows = self._apply_ordering(rows, request.orderby)

        skip = request.skip or 0
        top = min(request.top or 1000, 1000)
        rows = rows[skip: skip + top]

        dict_items = [self._row_to_dict(r) for r in rows]

        if request.select:
            dict_items = self._apply_select(dict_items, request.select, request.table)

        return SapGetItemsOutput(items=dict_items)

    def _row_to_dict(self, row) -> DynamicDict:
        d: DynamicDict = {}

        for field_name, value in row.model_dump().items():
            d[field_name] = _raw(value)

        return d

    def _apply_select(self, items: List[DynamicDict], select: str, table: str) -> List[DynamicDict]:
        fields = [f.strip() for f in select.split(",")]
        primary = self.PRIMARY_KEYS[table]

        allowed = set(fields) | set(primary)

        return [
            {k: v for k, v in item.items() if k in allowed}
            for item in items
        ]

    def _apply_ordering(self, rows: List[object], orderby: str) -> List[object]:
        parts = orderby.split()
        field = parts[0]
        descending = len(parts) > 1 and parts[1].lower() == "desc"

        try:
            return sorted(rows, key=lambda o: getattr(o, field, None), reverse=descending)
        except Exception:
            return rows

    def _apply_odata_filter(self, rows: List[object], expr: str) -> List[object]:
        lexer = ODataLexer()
        parser = ODataParser()

        try:
            ast = parser.parse(lexer.tokenize(expr))
        except Exception as e:
            raise self.ExecutionError(f"Failed to parse OData filter: {str(e)}")

        return [r for r in rows if self._eval(ast, r)]

    def _eval(self, ast, row) -> bool:
        node_type = type(ast).__name__

        if node_type == "Compare":
            left = self._value(ast.left, row)
            right = self._value(ast.right, row)

            cmp_type = type(ast.comparator).__name__

            if cmp_type == "Eq":
                return left == right
            if cmp_type == "NotEq":
                return left != right
            if cmp_type == "Gt":
                return (left or "") > (right or "")
            if cmp_type == "GtE":
                return (left or "") >= (right or "")
            if cmp_type == "Lt":
                return (left or "") < (right or "")
            if cmp_type == "LtE":
                return (left or "") <= (right or "")

        if node_type == "BoolOp":
            op = type(ast.op).__name__

            if op == "And":
                return self._eval(ast.left, row) and self._eval(ast.right, row)
            if op == "Or":
                return self._eval(ast.left, row) or self._eval(ast.right, row)

        return True

    def _value(self, node, row) -> DynamicValue:
        node_type = type(node).__name__

        if node_type == "Identifier":
            val = getattr(row, node.name, None)
            return _raw(val)

        if node_type == "String":
            return node.val

        if node_type == "Integer":
            return str(int(node.val))

        if node_type == "Float":
            return str(float(node.val))

        return None
