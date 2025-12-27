"""Get events tool for Outlook."""

from typing import List, Optional, Type
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool, InMemoryDatabase
from ..models import CalendarEvent, Calendar


class GetEventsInput(BaseModel):
    """Input model for get_events tool."""
    
    calendar_id: str = Field(
        ...,
        description="Unique identifier of the calendar to query events from.",
        examples=["AAMkAGI2..."]
    )
    filter: Optional[str] = Field(
        None,
        description="OData filter to restrict returned events (e.g., by date, subject).",
        examples=["start ge '2024-05-01T00:00:00'"]
    )
    orderby: Optional[str] = Field(
        None,
        description="OData ordering of returned events (e.g., 'start asc', 'start desc').",
        examples=["start asc"]
    )
    top: Optional[int] = Field(
        None,
        description="Maximum number of events to retrieve.",
        examples=[50]
    )
    skip: Optional[int] = Field(
        None,
        description="Number of entries to skip (for pagination).",
        examples=[0]
    )


class GetEventsOutput(BaseModel):
    """Output model for get_events tool."""
    
    model_config = ConfigDict(extra='forbid')
    
    value: List[dict] = Field(
        ...,
        description="Array of event objects from the specified calendar."
    )


class GetEvents(Tool):
    """List events from a specified Outlook calendar."""

    @property
    def name(self) -> str:
        return "get_events"

    @property
    def description(self) -> str:
        return (
            "Retrieves all events from the specified Outlook calendar using the Graph API. "
            "Results support optional OData filtering, ordering, and pagination for large event lists. "
            "Each event includes details such as subject, start/end time, recurrence, location, organizer, "
            "attendees, status, and importance. This method is typically used for calendar views, "
            "scheduling checks, and batch processing."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetEventsInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetEventsOutput

    async def run(
        self, db: InMemoryDatabase, request: GetEventsInput
    ) -> GetEventsOutput:
        """Retrieve events from a calendar."""
        # Verify calendar exists
        calendars = db.get_all(Calendar)
        calendar = None
        for cal in calendars:
            if cal.calendar_id == request.calendar_id:
                calendar = cal
                break

        if not calendar:
            raise Tool.ExecutionError(
                f"Calendar with id '{request.calendar_id}' not found"
            )

        # Get all events for this calendar
        events = db.get_all(CalendarEvent)
        filtered_events = [
            evt for evt in events if evt.calendar_id == request.calendar_id
        ]

        # Apply OData filter (simplified - basic date filtering)
        if request.filter:
            # Simple filter parsing for "start ge 'date'"
            if "start ge" in request.filter:
                try:
                    date_str = request.filter.split("'")[1]
                    from datetime import datetime

                    filter_date = datetime.fromisoformat(
                        date_str.replace("Z", "+00:00")
                    )
                    filtered_events = [
                        evt
                        for evt in filtered_events
                        if evt.start
                        and datetime.fromisoformat(evt.start.replace("Z", "+00:00"))
                        >= filter_date
                    ]
                except Exception:
                    pass  # Ignore filter parsing errors

        # Apply ordering
        if request.orderby:
            parts = request.orderby.split()
            field = parts[0]
            reverse = len(parts) > 1 and parts[1].lower() == "desc"
            try:
                filtered_events.sort(
                    key=lambda x: getattr(x, field, ""), reverse=reverse
                )
            except Exception:
                pass  # Ignore sorting errors

        # Apply skip
        if request.skip:
            filtered_events = filtered_events[request.skip :]

        # Apply top
        if request.top:
            filtered_events = filtered_events[: request.top]

        # Convert to response format
        result = []
        for event in filtered_events:
            event_dict = {
                "event_id": event.event_id,
                "calendar_id": event.calendar_id,
                "subject": event.subject,
                "start": event.start,
                "end": event.end,
            }
            if event.timeZone:
                event_dict["timeZone"] = event.timeZone
            if event.location:
                event_dict["location"] = event.location
            if event.body:
                event_dict["body"] = event.body
            if event.organizer:
                event_dict["organizer"] = event.organizer
            if event.requiredAttendees:
                event_dict["requiredAttendees"] = event.requiredAttendees
            if event.optionalAttendees:
                event_dict["optionalAttendees"] = event.optionalAttendees
            if event.showAs:
                event_dict["showAs"] = event.showAs.value
            if event.importance:
                event_dict["importance"] = event.importance.value
            if event.isAllDay is not None:
                event_dict["isAllDay"] = event.isAllDay
            if event.recurrence:
                event_dict["recurrence"] = event.recurrence.value
            if event.isReminderOn is not None:
                event_dict["isReminderOn"] = event.isReminderOn
            if event.reminderMinutesBeforeStart is not None:
                event_dict["reminderMinutesBeforeStart"] = (
                    event.reminderMinutesBeforeStart
                )

            result.append(event_dict)

        return GetEventsOutput(value=result)
