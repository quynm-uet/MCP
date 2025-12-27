from typing import List
from pydantic import BaseModel, Field
from mcp_core.db.database import InMemoryDatabase
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.outlook.models import Calendar


class GetCalendarsV2Request(BaseModel):
    """Request model for get_calendars_v2 tool."""
    pass


class GetCalendarsV2Response(BaseModel):
    """Response model for get_calendars_v2 tool."""
    value: List[dict] = Field(..., description="Array of calendar objects. Each item represents a calendar.")


class GetCalendarsV2Tool(Tool):
    """List available calendars for the authenticated user."""

    @property
    def name(self) -> str:
        return "get_calendars_v2"

    @property
    def description(self) -> str:
        return (
            "Retrieves a list of all calendars accessible to the current user in Office 365 Outlook. Each calendar object "
            "includes its unique identifier, display name, and owner information. This method helps users enumerate their "
            "calendars, including shared and personal ones, and obtain IDs for use in other calendar operations such as event management."
        )

    @property
    def request_model(self):
        return GetCalendarsV2Request

    @property
    def output_model(self):
        return GetCalendarsV2Response

    async def run(self, db: InMemoryDatabase, request: GetCalendarsV2Request) -> GetCalendarsV2Response:
        """Retrieve all calendars."""
        calendars = db.get_all(Calendar)
        
        result = []
        for cal in calendars:
            cal_dict = {
                "id": cal.id,
                "name": cal.name,
            }
            if cal.owner:
                cal_dict["owner"] = {
                    "name": cal.owner.name,
                    "address": cal.owner.address,
                }
            result.append(cal_dict)
        
        return GetCalendarsV2Response(value=result)


