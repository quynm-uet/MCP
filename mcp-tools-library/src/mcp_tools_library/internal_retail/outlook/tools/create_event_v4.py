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
import uuid


class CreateEventV4Request(BaseModel):
    """Request model for create_event_v4 tool."""
    table: str = Field(..., description="The unique identifier of the calendar where the event will be created.", examples=["AAMkAGI2..."])
    subject: str = Field(..., description="Subject or title of the event.", examples=["Team Meeting"])
    start: str = Field(..., description="Start time of the event (e.g., '2017-08-29T04:00:00'). No time zone offset.", examples=["2024-05-07T10:00:00"])
    end: str = Field(..., description="End time of the event (e.g., '2017-08-29T05:00:00'). No time zone offset.", examples=["2024-05-07T11:00:00"])
    time_zone: str = Field(..., alias="timeZone", description="Time zone for the event (e.g., 'Pacific Standard Time').", examples=["Pacific Standard Time"])
    required_attendees: Optional[str] = Field(None, alias="requiredAttendees", description="Required attendees' email addresses separated by semicolons.", examples=["alice@contoso.com;bob@contoso.com"])
    optional_attendees: Optional[str] = Field(None, alias="optionalAttendees", description="Optional attendees' email addresses separated by semicolons.", examples=["carol@contoso.com"])
    resource_attendees: Optional[str] = Field(None, alias="resourceAttendees", description="Resource attendees for the event separated by semicolons.", examples=["conference@contoso.com"])
    body: Optional[str] = Field(None, description="Body of the event. Supports HTML.", examples=["<p>Please join the meeting online.</p>"])
    categories: Optional[List[str]] = Field(None, description="Categories associated with the event.", examples=[["Blue Category", "Important"]])
    location: Optional[str] = Field(None, description="Location of the event.", examples=["Conf Room 2"])
    importance: Optional[ImportanceEnum] = Field(None, description="Importance of the event. Allowed values: low, normal, or high.", examples=["normal"])
    is_all_day: Optional[bool] = Field(None, alias="isAllDay", description="Set to true if the event lasts all day.", examples=[False])
    recurrence: Optional[RecurrenceEnum] = Field(None, description="Recurrence pattern: none, daily, weekly, monthly, or yearly.", examples=["weekly"])
    selected_days_of_week: Optional[List[str]] = Field(None, alias="selectedDaysOfWeek", description="Days of week for weekly recurrence.", examples=[["Monday", "Wednesday"]])
    recurrence_end: Optional[str] = Field(None, alias="recurrenceEnd", description="End date of the recurrence.", examples=["2024-06-07"])
    number_of_occurrences: Optional[int] = Field(None, alias="numberOfOccurences", description="How many times to repeat the event.", examples=[8])
    reminder_minutes_before_start: Optional[int] = Field(None, alias="reminderMinutesBeforeStart", description="Number of minutes before the event to trigger a reminder.", examples=[15])
    is_reminder_on: Optional[bool] = Field(None, alias="isReminderOn", description="Set to true if an alert is set to remind the user of the event.", examples=[True])
    show_as: Optional[ShowAsEnum] = Field(None, alias="showAs", description="Status to show during the event: free, tentative, busy, oof, workingElsewhere, or unknown.", examples=["busy"])
    response_requested: Optional[bool] = Field(None, alias="responseRequested", description="Set to true if the sender would like a response when the event is accepted or declined.", examples=[True])
    sensitivity: Optional[SensitivityEnum] = Field(None, description="Sensitivity level: normal, personal, private, confidential.", examples=["private"])

    class Config:
        populate_by_name = True


class CreateEventV4Response(BaseModel):
    """Response model for create_event_v4 tool."""
    subject: str = Field(..., description="Event subject.")
    start: str = Field(..., description="Start time of the event.")
    end: str = Field(..., description="End time of the event.")
    start_with_time_zone: Optional[str] = Field(None, alias="startWithTimeZone", description="Start time with time zone offset.")
    end_with_time_zone: Optional[str] = Field(None, alias="endWithTimeZone", description="End time with time zone offset.")
    body: Optional[str] = Field(None, description="Body of the event.")
    is_html: Optional[bool] = Field(None, alias="isHtml", description="True if the body is HTML.")
    response_type: Optional[ResponseTypeEnum] = Field(None, alias="responseType", description="Response type (none, organizer, tentativelyAccepted, accepted, declined, notResponded).")
    response_time: Optional[str] = Field(None, alias="responseTime", description="Response time of the event.")
    id: str = Field(..., description="The event's unique identifier.")
    created_date_time: Optional[str] = Field(None, alias="createdDateTime", description="Date and time the event was created.")
    last_modified_date_time: Optional[str] = Field(None, alias="lastModifiedDateTime", description="Date and time the event was last modified.")
    organizer: Optional[str] = Field(None, description="Email address of the event organizer.")
    time_zone: Optional[str] = Field(None, alias="timeZone", description="Time zone of the event.")
    series_master_id: Optional[str] = Field(None, alias="seriesMasterId", description="Identifier for Series Master event type.")
    i_cal_uid: Optional[str] = Field(None, alias="iCalUId", description="A unique identifier for an event across calendars.")
    categories: Optional[List[str]] = Field(None, description="Categories associated with the event.")
    web_link: Optional[str] = Field(None, alias="webLink", description="URL to open the event in Outlook Web App.")
    required_attendees: Optional[str] = Field(None, alias="requiredAttendees", description="Required attendees' email addresses separated by semicolons.")
    optional_attendees: Optional[str] = Field(None, alias="optionalAttendees", description="Optional attendees' email addresses separated by semicolons.")
    resource_attendees: Optional[str] = Field(None, alias="resourceAttendees", description="Resource attendees for the event separated by semicolons.")
    location: Optional[str] = Field(None, description="Location of the event.")
    importance: Optional[ImportanceEnum] = Field(None, description="Importance of the event (low, normal, high).")
    is_all_day: Optional[bool] = Field(None, alias="isAllDay", description="True if the event lasts all day.")
    recurrence: Optional[RecurrenceEnum] = Field(None, description="Recurrence pattern (none, daily, weekly, monthly, yearly).")
    recurrence_end: Optional[str] = Field(None, alias="recurrenceEnd", description="End date of the recurrence.")
    number_of_occurrences: Optional[int] = Field(None, alias="numberOfOccurences", description="How many times to repeat the event.")
    reminder_minutes_before_start: Optional[int] = Field(None, alias="reminderMinutesBeforeStart", description="Minutes before event start for reminder.")
    is_reminder_on: Optional[bool] = Field(None, alias="isReminderOn", description="True if an alert is set to remind the user.")
    show_as: Optional[ShowAsEnum] = Field(None, alias="showAs", description="Status to show during the event: free, tentative, busy, oof, workingElsewhere, or unknown.")
    response_requested: Optional[bool] = Field(None, alias="responseRequested", description="True if the sender requests a response.")
    sensitivity: Optional[SensitivityEnum] = Field(None, description="Sensitivity of the event (normal, personal, private, confidential).")

    class Config:
        populate_by_name = True


class CreateEventV4Tool(Tool):
    """Create a new event in an Outlook calendar using Graph API."""

    @property
    def name(self) -> str:
        return "create_event_v4"

    @property
    def description(self) -> str:
        return (
            "Creates a new calendar event in a specified Outlook calendar using the Microsoft Graph API. This function supports "
            "recurring events, time zones, attendees, reminders, and allows setting event sensitivity and visibility. "
            "Important: If recurrence is set (e.g., weekly), the 'selectedDaysOfWeek' parameter should be filled to avoid incomplete recurrence patterns. "
            "The created event is accessible in the user's or shared calendar."
        )

    @property
    def request_model(self):
        return CreateEventV4Request

    @property
    def output_model(self):
        return CreateEventV4Response

    async def run(self, db: InMemoryDatabase, request: CreateEventV4Request) -> CreateEventV4Response:
        """Create a new calendar event."""
        # Verify calendar exists
        calendars = db.get_all(Calendar)
        calendar = None
        for cal in calendars:
            if cal.id == request.table:
                calendar = cal
                break
        
        if not calendar:
            raise Tool.ExecutionError(f"Calendar with id '{request.table}' not found")
        
        # Generate event ID
        event_id = f"AQMkAGI2{str(uuid.uuid4()).replace('-', '')[:32]}"
        i_cal_uid = f"040000008200E000{str(uuid.uuid4()).replace('-', '')[:24]}"
        now = datetime.now()
        
        # Use enums directly (Pydantic validates them)
        importance = request.importance
        recurrence = request.recurrence
        show_as = request.show_as
        sensitivity = request.sensitivity
        
        # Format start/end with timezone
        start_with_tz = f"{request.start}.0000000+00:00" if not request.start.endswith("Z") else request.start
        end_with_tz = f"{request.end}.0000000+00:00" if not request.end.endswith("Z") else request.end
        
        # Create event
        event = GraphCalendarEventClientReceive(
            id=event_id,
            subject=request.subject,
            start=request.start,
            end=request.end,
            start_with_time_zone=start_with_tz,
            end_with_time_zone=end_with_tz,
            body=request.body,
            is_html=bool(request.body and "<" in request.body),
            response_type=None,
            response_time=None,
            created_date_time=now.isoformat(),
            last_modified_date_time=now.isoformat(),
            organizer=calendar.owner.address if calendar.owner else None,
            time_zone=request.time_zone,
            series_master_id=None,
            i_cal_uid=i_cal_uid,
            categories=request.categories,
            web_link=f"https://outlook.office365.com/calendar/{event_id}",
            required_attendees=request.required_attendees,
            optional_attendees=request.optional_attendees,
            resource_attendees=request.resource_attendees,
            location=request.location,
            importance=importance,
            is_all_day=request.is_all_day or False,
            recurrence=recurrence,
            recurrence_end=request.recurrence_end,
            number_of_occurrences=request.number_of_occurrences,
            reminder_minutes_before_start=request.reminder_minutes_before_start,
            is_reminder_on=request.is_reminder_on or False,
            show_as=show_as,
            response_requested=request.response_requested or False,
            sensitivity=sensitivity,
            calendar_id=request.table,
        )
        
        db.create(event)
        
        return CreateEventV4Response(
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

