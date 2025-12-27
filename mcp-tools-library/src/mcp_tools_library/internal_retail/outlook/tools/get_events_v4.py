from typing import Optional, List
from pydantic import BaseModel, Field
from mcp_core.db.database import InMemoryDatabase
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.outlook.models import GraphCalendarEventClientReceive, Calendar


class GetEventsV4Request(BaseModel):
    """Request model for get_events_v4 tool."""
    table: str = Field(..., description="Unique identifier of the calendar to query.", examples=["AAMkAGI2..."])
    filter: Optional[str] = Field(None, alias="$filter", description="OData filter to restrict returned events (e.g., by date, category).", examples=["start ge '2024-05-01T00:00:00'"])
    orderby: Optional[str] = Field(None, alias="$orderby", description="OData ordering of returned events.", examples=["start asc"])
    top: Optional[int] = Field(None, alias="$top", description="Maximum number of events to retrieve.", examples=[50])
    skip: Optional[int] = Field(None, alias="$skip", description="Number of entries to skip (for pagination).", examples=[0])

    class Config:
        populate_by_name = True


class GetEventsV4Response(BaseModel):
    """Response model for get_events_v4 tool."""
    value: List[dict] = Field(..., description="Array of event objects as per GraphCalendarEventClientReceive model.")


class GetEventsV4Tool(Tool):
    """List events from a calendar using Graph API."""

    @property
    def name(self) -> str:
        return "get_events_v4"

    @property
    def description(self) -> str:
        return (
            "Retrieves all events from the specified Outlook calendar using the Graph API. Results support optional OData filtering, "
            "ordering, and pagination for large event lists. Each event includes details such as subject, time, recurrence, location, "
            "organizer, status, and sensitivity. This method is typically used for calendar views, batch processing, and integrations."
        )

    @property
    def request_model(self):
        return GetEventsV4Request

    @property
    def output_model(self):
        return GetEventsV4Response

    async def run(self, db: InMemoryDatabase, request: GetEventsV4Request) -> GetEventsV4Response:
        """Retrieve events from a calendar."""
        # Verify calendar exists
        calendars = db.get_all(Calendar)
        calendar = None
        for cal in calendars:
            if cal.id == request.table:
                calendar = cal
                break
        
        if not calendar:
            raise Tool.ExecutionError(f"Calendar with id '{request.table}' not found")
        
        # Get all events for this calendar
        events = db.get_all(GraphCalendarEventClientReceive)
        filtered_events = [evt for evt in events if evt.calendar_id == request.table]
        
        # Apply OData filter (simplified - basic date filtering)
        if request.filter:
            # Simple filter parsing for "start ge 'date'"
            if "start ge" in request.filter:
                try:
                    date_str = request.filter.split("'")[1]
                    from datetime import datetime
                    filter_date = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
                    filtered_events = [
                        evt for evt in filtered_events
                        if evt.start and datetime.fromisoformat(evt.start.replace("Z", "+00:00")) >= filter_date
                    ]
                except Exception:
                    pass  # Ignore filter parsing errors
        
        # Apply ordering
        if request.orderby:
            parts = request.orderby.split()
            field = parts[0]
            reverse = len(parts) > 1 and parts[1].lower() == "desc"
            try:
                filtered_events.sort(key=lambda x: getattr(x, field, ""), reverse=reverse)
            except Exception:
                pass  # Ignore sorting errors
        
        # Apply skip
        if request.skip:
            filtered_events = filtered_events[request.skip:]
        
        # Apply top
        if request.top:
            filtered_events = filtered_events[:request.top]
        
        # Convert to response format
        result = []
        for event in filtered_events:
            event_dict = {
                "subject": event.subject,
                "start": event.start,
                "end": event.end,
                "id": event.id,
            }
            if event.start_with_time_zone:
                event_dict["startWithTimeZone"] = event.start_with_time_zone
            if event.end_with_time_zone:
                event_dict["endWithTimeZone"] = event.end_with_time_zone
            if event.body:
                event_dict["body"] = event.body
            if event.is_html is not None:
                event_dict["isHtml"] = event.is_html
            if event.response_type:
                event_dict["responseType"] = event.response_type.value
            if event.response_time:
                event_dict["responseTime"] = event.response_time
            if event.created_date_time:
                event_dict["createdDateTime"] = event.created_date_time
            if event.last_modified_date_time:
                event_dict["lastModifiedDateTime"] = event.last_modified_date_time
            if event.organizer:
                event_dict["organizer"] = event.organizer
            if event.time_zone:
                event_dict["timeZone"] = event.time_zone
            if event.series_master_id:
                event_dict["seriesMasterId"] = event.series_master_id
            if event.i_cal_uid:
                event_dict["iCalUId"] = event.i_cal_uid
            if event.categories:
                event_dict["categories"] = event.categories
            if event.web_link:
                event_dict["webLink"] = event.web_link
            if event.required_attendees:
                event_dict["requiredAttendees"] = event.required_attendees
            if event.optional_attendees:
                event_dict["optionalAttendees"] = event.optional_attendees
            if event.resource_attendees:
                event_dict["resourceAttendees"] = event.resource_attendees
            if event.location:
                event_dict["location"] = event.location
            if event.importance:
                event_dict["importance"] = event.importance.value
            if event.is_all_day is not None:
                event_dict["isAllDay"] = event.is_all_day
            if event.recurrence:
                event_dict["recurrence"] = event.recurrence.value
            if event.recurrence_end:
                event_dict["recurrenceEnd"] = event.recurrence_end
            if event.number_of_occurrences is not None:
                event_dict["numberOfOccurences"] = event.number_of_occurrences
            if event.reminder_minutes_before_start is not None:
                event_dict["reminderMinutesBeforeStart"] = event.reminder_minutes_before_start
            if event.is_reminder_on is not None:
                event_dict["isReminderOn"] = event.is_reminder_on
            if event.show_as:
                event_dict["showAs"] = event.show_as.value
            if event.response_requested is not None:
                event_dict["responseRequested"] = event.response_requested
            if event.sensitivity:
                event_dict["sensitivity"] = event.sensitivity.value
            
            result.append(event_dict)
        
        return GetEventsV4Response(value=result)


