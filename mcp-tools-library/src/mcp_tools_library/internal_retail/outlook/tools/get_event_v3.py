from typing import Optional
from pydantic import BaseModel, Field
from mcp_core.db.database import InMemoryDatabase
from mcp_core.tool import Tool
from mcp_tools_library.internal_retail.outlook.models import (
    GraphCalendarEventClientReceive,
    Calendar,
    ImportanceEnum,
    RecurrenceEnum,
    ShowAsEnum,
    SensitivityEnum,
    ResponseTypeEnum,
)


class GetEventV3Request(BaseModel):
    """Request model for get_event_v3 tool."""
    table: str = Field(..., description="The unique identifier of the calendar containing the event.", examples=["AAMkAGI2..."])
    id: str = Field(..., description="Unique identifier of the event to retrieve.", examples=["AQMkAGI2..."])


class GetEventV3Response(BaseModel):
    """Response model for get_event_v3 tool."""
    subject: str = Field(..., description="Event subject.")
    start: str = Field(..., description="Start time of the event.")
    end: str = Field(..., description="End time of the event.")
    start_with_time_zone: Optional[str] = Field(None, alias="startWithTimeZone", description="Start time with time zone.")
    end_with_time_zone: Optional[str] = Field(None, alias="endWithTimeZone", description="End time with time zone.")
    body: Optional[str] = Field(None, description="Body of the event.")
    is_html: Optional[bool] = Field(None, alias="isHtml", description="True if the body is HTML.")
    response_type: Optional[ResponseTypeEnum] = Field(None, alias="responseType", description="The response type for the event (none, organizer, tentativelyAccepted, accepted, declined, notResponded).")
    response_time: Optional[str] = Field(None, alias="responseTime", description="The response time of the event.")
    id: str = Field(..., description="The event's unique identifier.")
    created_date_time: Optional[str] = Field(None, alias="createdDateTime", description="Date and time event was created.")
    last_modified_date_time: Optional[str] = Field(None, alias="lastModifiedDateTime", description="Date and time event was last modified.")
    organizer: Optional[str] = Field(None, description="Email address of the organizer.")
    time_zone: Optional[str] = Field(None, alias="timeZone", description="Time zone of the event.")
    series_master_id: Optional[str] = Field(None, alias="seriesMasterId", description="Identifier for Series Master event type.")
    i_cal_uid: Optional[str] = Field(None, alias="iCalUId", description="A unique identifier for an event across calendars.")
    categories: Optional[list] = Field(None, description="Categories assigned to the event.")
    web_link: Optional[str] = Field(None, alias="webLink", description="URL for viewing the event in Outlook Web App.")
    required_attendees: Optional[str] = Field(None, alias="requiredAttendees", description="Required attendees.")
    optional_attendees: Optional[str] = Field(None, alias="optionalAttendees", description="Optional attendees.")
    resource_attendees: Optional[str] = Field(None, alias="resourceAttendees", description="Resource attendees.")
    location: Optional[str] = Field(None, description="Location of the event.")
    importance: Optional[ImportanceEnum] = Field(None, description="Importance of the event.")
    is_all_day: Optional[bool] = Field(None, alias="isAllDay", description="True if the event is all day.")
    recurrence: Optional[RecurrenceEnum] = Field(None, description="Recurrence pattern for the event.")
    recurrence_end: Optional[str] = Field(None, alias="recurrenceEnd", description="End date of the recurrence.")
    number_of_occurrences: Optional[int] = Field(None, alias="numberOfOccurences", description="Number of occurrences for the recurrence.")
    reminder_minutes_before_start: Optional[int] = Field(None, alias="reminderMinutesBeforeStart", description="Minutes before event for reminder.")
    is_reminder_on: Optional[bool] = Field(None, alias="isReminderOn", description="Whether a reminder is set.")
    show_as: Optional[ShowAsEnum] = Field(None, alias="showAs", description="Show status during the event.")
    response_requested: Optional[bool] = Field(None, alias="responseRequested", description="Whether organizer requests a response.")
    sensitivity: Optional[SensitivityEnum] = Field(None, description="Event sensitivity (normal, personal, private, confidential).")

    class Config:
        populate_by_name = True


class GetEventV3Tool(Tool):
    """Retrieve the details of a specific calendar event using Graph API."""

    @property
    def name(self) -> str:
        return "get_event_v3"

    @property
    def description(self) -> str:
        return (
            "Fetches comprehensive details for a single event from a specified calendar. This method returns all event metadata, "
            "such as subject, time, recurrence, attendees, location, and organizer, as well as status and sensitivity. "
            "The function is used to obtain full information for display, editing, or downstream processing."
        )

    @property
    def request_model(self):
        return GetEventV3Request

    @property
    def output_model(self):
        return GetEventV3Response

    async def run(self, db: InMemoryDatabase, request: GetEventV3Request) -> GetEventV3Response:
        """Retrieve a calendar event."""
        # Verify calendar exists
        calendars = db.get_all(Calendar)
        calendar = None
        for cal in calendars:
            if cal.id == request.table:
                calendar = cal
                break
        
        if not calendar:
            raise Tool.ExecutionError(f"Calendar with id '{request.table}' not found")
        
        # Find event
        events = db.get_all(GraphCalendarEventClientReceive)
        event = None
        for evt in events:
            if evt.id == request.id and evt.calendar_id == request.table:
                event = evt
                break
        
        if not event:
            raise Tool.ExecutionError(f"Event with id '{request.id}' not found in calendar '{request.table}'")
        
        return GetEventV3Response(
            subject=event.subject,
            start=event.start,
            end=event.end,
            start_with_time_zone=event.start_with_time_zone,
            end_with_time_zone=event.end_with_time_zone,
            body=event.body,
            is_html=event.is_html,
            response_type=event.response_type,
            response_time=event.response_time,
            id=event.id,
            created_date_time=event.created_date_time,
            last_modified_date_time=event.last_modified_date_time,
            organizer=event.organizer,
            time_zone=event.time_zone,
            series_master_id=event.series_master_id,
            i_cal_uid=event.i_cal_uid,
            categories=event.categories,
            web_link=event.web_link,
            required_attendees=event.required_attendees,
            optional_attendees=event.optional_attendees,
            resource_attendees=event.resource_attendees,
            location=event.location,
            importance=event.importance,
            is_all_day=event.is_all_day,
            recurrence=event.recurrence,
            recurrence_end=event.recurrence_end,
            number_of_occurrences=event.number_of_occurrences,
            reminder_minutes_before_start=event.reminder_minutes_before_start,
            is_reminder_on=event.is_reminder_on,
            show_as=event.show_as,
            response_requested=event.response_requested,
            sensitivity=event.sensitivity,
        )

