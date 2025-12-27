"""Get calendars tool for Outlook."""

from typing import List, Type
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool, InMemoryDatabase
from ..models import Calendar


class GetCalendarsInput(BaseModel):
    """Input model for get_calendars tool."""
    
    pass


class GetCalendarsOutput(BaseModel):
    """Output model for get_calendars tool."""
    
    model_config = ConfigDict(extra='forbid')
    
    value: List[dict] = Field(
        ...,
        description="Array of calendar objects. Each item represents a calendar."
    )


class GetCalendars(Tool):
    """Retrieve list of available calendars for the authenticated user."""

    @property
    def name(self) -> str:
        return "get_calendars"

    @property
    def description(self) -> str:
        return (
            "Retrieves a list of all calendars accessible to the current user in Office 365 Outlook. "
            "Each calendar object includes its unique identifier (calendar_id), display name, and owner information. "
            "This method helps users enumerate their calendars, including shared and personal ones, and obtain IDs "
            "for use in other calendar operations such as event management."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetCalendarsInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetCalendarsOutput

    async def run(
        self, db: InMemoryDatabase, request: GetCalendarsInput
    ) -> GetCalendarsOutput:
        """Retrieve all calendars."""
        calendars = db.get_all(Calendar)

        result = []
        for cal in calendars:
            cal_dict = {
                "calendar_id": cal.calendar_id,
                "name": cal.name,
                "owner_email": cal.owner_email,
            }
            if cal.owner_name:
                cal_dict["owner_name"] = cal.owner_name

            result.append(cal_dict)

        return GetCalendarsOutput(value=result)
