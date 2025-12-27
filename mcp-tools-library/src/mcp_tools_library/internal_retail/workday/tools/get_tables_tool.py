import inspect
from typing import List, Optional
from pydantic import BaseModel, Field
from mcp_core.db.database import InMemoryDatabase
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.workday import models as workday_models


class GetTablesRequest(BaseModel):
    """Request model for get_tables tool (no parameters)."""
    pass


class GetTablesResponse(BaseModel):
    tables: List[str] = Field(
        ...,
        description="List of all logical tables available in the Workday connector.",
        examples=[["Employee", "Department", "TimeOffRequest"]],
    )


class GetTablesTool(Tool):
    """Tool that lists all logical tables available in the Workday connector."""

    @property
    def name(self) -> str:
        return "get_tables"

    @property
    def description(self) -> str:
        return "Returns all available Workday logical tables."

    @property
    def output_model(self):
        return GetTablesResponse

    @property
    def request_model(self):
        return GetTablesRequest

    async def run(
        self, db: Optional[InMemoryDatabase] = None, request: Optional[BaseModel] = None
    ) -> GetTablesResponse:
        """Return list of all logical Workday tables."""

        if db and getattr(db, "_stem_to_model_cls", None):
            table_names = sorted(
                {cls.__name__ for cls in db._stem_to_model_cls.values()}
            )
        else:
            table_names = sorted(
                [
                    name
                    for name, obj in inspect.getmembers(workday_models)
                    if inspect.isclass(obj) and hasattr(obj, "model_fields")
                ]
            )

        return GetTablesResponse(tables=table_names)
