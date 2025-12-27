from pydantic import BaseModel, Field
from mcp_core.db.database import InMemoryDatabase
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.outlook.models import GraphCalendarEventClientReceive, Calendar


class DeleteEventV2Request(BaseModel):
    """Request model for delete_event_v2 tool."""
    calendar: str = Field(..., description="The unique identifier of the calendar containing the event.", examples=["AAMkAGI2..."])
    event: str = Field(..., alias="event", description="Unique identifier of the event to be deleted.", examples=["AQMkAGI2..."])

    class Config:
        populate_by_name = True


class DeleteEventV2Response(BaseModel):
    """Response model for delete_event_v2 tool."""
    pass


class DeleteEventV2Tool(Tool):
    """Delete a calendar event by its identifier."""

    @property
    def name(self) -> str:
        return "delete_event_v2"

    @property
    def description(self) -> str:
        return (
            "Deletes a specific event from a calendar using its unique identifier. The operation is irreversible and removes "
            "the event for all participants. It requires specifying both the target calendar and the event ID. This is typically "
            "used for managing or cleaning up calendar data programmatically."
        )

    @property
    def request_model(self):
        return DeleteEventV2Request

    @property
    def output_model(self):
        return DeleteEventV2Response

    async def run(self, db: InMemoryDatabase, request: DeleteEventV2Request) -> DeleteEventV2Response:
        """Delete a calendar event."""
        # Verify calendar exists
        calendars = db.get_all(Calendar)
        calendar = None
        for cal in calendars:
            if cal.id == request.calendar:
                calendar = cal
                break
        
        if not calendar:
            raise Tool.ExecutionError(f"Calendar with id '{request.calendar}' not found")
        
        # Find and delete event
        events = db.get_all(GraphCalendarEventClientReceive)
        event = None
        for evt in events:
            if evt.id == request.event and evt.calendar_id == request.calendar:
                event = evt
                break
        
        if not event:
            raise Tool.ExecutionError(f"Event with id '{request.event}' not found in calendar '{request.calendar}'")
        
        db.delete(event)
        return DeleteEventV2Response()

