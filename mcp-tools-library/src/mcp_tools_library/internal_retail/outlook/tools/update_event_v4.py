from datetime import datetime
from typing import Optional, List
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


class UpdateEventV4Request(BaseModel):
    """Request model for update_event_v4 tool."""
    table: str = Field(..., description="Unique identifier of the calendar containing the event.", examples=["AAMkAGI2..."])
    id: str = Field(..., description="Unique identifier of the event to update.", examples=["AQMkAGI2..."])
    subject: str = Field(..., description="Event subject.", examples=["Updated Project Meeting"])
    start: str = Field(..., description="Start time (e.g., '2017-08-29T04:00:00').", examples=["2024-05-09T09:00:00"])
    end: str = Field(..., description="End time (e.g., '2017-08-29T05:00:00').", examples=["2024-05-09T10:00:00"])
    time_zone: str = Field(..., alias="timeZone", description="Time zone for the event.", examples=["Pacific Standard Time"])
    required_attendees: Optional[str] = Field(None, alias="requiredAttendees", description="Required attendees' email addresses, separated by semicolons.", examples=["alice@contoso.com;bob@contoso.com"])
    optional_attendees: Optional[str] = Field(None, alias="optionalAttendees", description="Optional attendees' email addresses, separated by semicolons.", examples=["carol@contoso.com"])
    resource_attendees: Optional[str] = Field(None, alias="resourceAttendees", description="Resource attendees' email addresses, separated by semicolons.", examples=["conference@contoso.com"])
    body: Optional[str] = Field(None, description="HTML body of the event.", examples=["<p>Updated agenda.</p>"])
    categories: Optional[List[str]] = Field(None, description="Event categories.", examples=[["Red Category"]])
    location: Optional[str] = Field(None, description="Event location.", examples=["Room 201"])
    importance: Optional[ImportanceEnum] = Field(None, description="Importance: low, normal, or high.", examples=["high"])
    is_all_day: Optional[bool] = Field(None, alias="isAllDay", description="True if the event is all day.", examples=[False])
    recurrence: Optional[RecurrenceEnum] = Field(None, description="Recurrence pattern: none, daily, weekly, monthly, yearly.", examples=["weekly"])
    selected_days_of_week: Optional[List[str]] = Field(None, alias="selectedDaysOfWeek", description="Days of week for weekly recurrence.", examples=[["Thursday", "Friday"]])
    recurrence_end: Optional[str] = Field(None, alias="recurrenceEnd", description="End date of the recurrence.", examples=["2024-09-09"])
    number_of_occurrences: Optional[int] = Field(None, alias="numberOfOccurences", description="Number of times the event repeats.", examples=[10])
    reminder_minutes_before_start: Optional[int] = Field(None, alias="reminderMinutesBeforeStart", description="Minutes before event for reminder.", examples=[10])
    is_reminder_on: Optional[bool] = Field(None, alias="isReminderOn", description="True if a reminder is set.", examples=[True])
    show_as: Optional[ShowAsEnum] = Field(None, alias="showAs", description="Show status: free, tentative, busy, oof, workingElsewhere, unknown.", examples=["busy"])
    response_requested: Optional[bool] = Field(None, alias="responseRequested", description="True if the sender would like a response.", examples=[True])
    sensitivity: Optional[SensitivityEnum] = Field(None, description="Event sensitivity: normal, personal, private, confidential.", examples=["personal"])

    class Config:
        populate_by_name = True


class UpdateEventV4Response(BaseModel):
    """Response model for update_event_v4 tool."""
    subject: str = Field(..., description="Event subject.")
    start: str = Field(..., description="Start time.")
    end: str = Field(..., description="End time.")
    start_with_time_zone: Optional[str] = Field(None, alias="startWithTimeZone", description="Start time with time zone.")
    end_with_time_zone: Optional[str] = Field(None, alias="endWithTimeZone", description="End time with time zone.")
    body: Optional[str] = Field(None, description="HTML body of the event.")
    is_html: Optional[bool] = Field(None, alias="isHtml", description="True if body is HTML.")
    response_type: Optional[ResponseTypeEnum] = Field(None, alias="responseType", description="Response type.")
    response_time: Optional[str] = Field(None, alias="responseTime", description="Response time of the event.")
    id: str = Field(..., description="Unique identifier for the event.")
    created_date_time: Optional[str] = Field(None, alias="createdDateTime", description="Created date and time.")
    last_modified_date_time: Optional[str] = Field(None, alias="lastModifiedDateTime", description="Date and time event was last modified.")
    organizer: Optional[str] = Field(None, description="Organizer's email address.")
    time_zone: Optional[str] = Field(None, alias="timeZone", description="Event time zone.")
    series_master_id: Optional[str] = Field(None, alias="seriesMasterId", description="Series Master ID if applicable.")
    i_cal_uid: Optional[str] = Field(None, alias="iCalUId", description="A unique identifier for the event across calendars.")
    categories: Optional[List[str]] = Field(None, description="Categories assigned to the event.")
    web_link: Optional[str] = Field(None, alias="webLink", description="Outlook Web App URL for the event.")
    required_attendees: Optional[str] = Field(None, alias="requiredAttendees", description="Required attendees for the event.")
    optional_attendees: Optional[str] = Field(None, alias="optionalAttendees", description="Optional attendees.")
    resource_attendees: Optional[str] = Field(None, alias="resourceAttendees", description="Resource attendees.")
    location: Optional[str] = Field(None, description="Event location.")
    importance: Optional[ImportanceEnum] = Field(None, description="Importance level.")
    is_all_day: Optional[bool] = Field(None, alias="isAllDay", description="Whether event is all day.")
    recurrence: Optional[RecurrenceEnum] = Field(None, description="Recurrence pattern.")
    recurrence_end: Optional[str] = Field(None, alias="recurrenceEnd", description="End date for recurrence.")
    number_of_occurrences: Optional[int] = Field(None, alias="numberOfOccurences", description="Number of occurrences for the recurrence.")
    reminder_minutes_before_start: Optional[int] = Field(None, alias="reminderMinutesBeforeStart", description="Minutes before event for reminder.")
    is_reminder_on: Optional[bool] = Field(None, alias="isReminderOn", description="True if reminder is set.")
    show_as: Optional[ShowAsEnum] = Field(None, alias="showAs", description="Status shown during the event.")
    response_requested: Optional[bool] = Field(None, alias="responseRequested", description="True if the organizer wants a response.")
    sensitivity: Optional[SensitivityEnum] = Field(None, description="Sensitivity: normal, personal, private, confidential.")

    class Config:
        populate_by_name = True


class UpdateEventV4Tool(Tool):
    """Update an existing calendar event using Graph API."""

    @property
    def name(self) -> str:
        return "update_event_v4"

    @property
    def description(self) -> str:
        return (
            "Updates the details of an event in a specified calendar. All event fields must be provided, as omitted fields are reset "
            "to their default values. This operation is used for rescheduling, changing participants, updating recurrence, or modifying "
            "event details. If the event is part of a recurring series or involves multiple days of the week, ensure to specify "
            "'selectedDaysOfWeek' to avoid unintentional changes."
        )

    @property
    def request_model(self):
        return UpdateEventV4Request

    @property
    def output_model(self):
        return UpdateEventV4Response

    async def run(self, db: InMemoryDatabase, request: UpdateEventV4Request) -> UpdateEventV4Response:
        """Update a calendar event."""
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
        
        # Update fields
        now = datetime.now()
        event.subject = request.subject
        event.start = request.start
        event.end = request.end
        event.time_zone = request.time_zone
        
        # Format start/end with timezone
        start_with_tz = f"{request.start}.0000000+00:00" if not request.start.endswith("Z") else request.start
        end_with_tz = f"{request.end}.0000000+00:00" if not request.end.endswith("Z") else request.end
        event.start_with_time_zone = start_with_tz
        event.end_with_time_zone = end_with_tz
        
        event.body = request.body
        event.is_html = bool(request.body and "<" in request.body) if request.body else event.is_html
        event.required_attendees = request.required_attendees
        event.optional_attendees = request.optional_attendees
        event.resource_attendees = request.resource_attendees
        event.categories = request.categories
        event.location = request.location
        event.is_all_day = request.is_all_day if request.is_all_day is not None else event.is_all_day
        event.recurrence_end = request.recurrence_end
        event.number_of_occurrences = request.number_of_occurrences
        event.reminder_minutes_before_start = request.reminder_minutes_before_start
        event.is_reminder_on = request.is_reminder_on if request.is_reminder_on is not None else event.is_reminder_on
        event.response_requested = request.response_requested if request.response_requested is not None else event.response_requested
        event.last_modified_date_time = now.isoformat()
        
        # Use enums directly (Pydantic validates them)
        if request.importance is not None:
            event.importance = request.importance
        if request.recurrence is not None:
            event.recurrence = request.recurrence
        if request.show_as is not None:
            event.show_as = request.show_as
        if request.sensitivity is not None:
            event.sensitivity = request.sensitivity
        
        db.update(event)
        
        return UpdateEventV4Response(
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

