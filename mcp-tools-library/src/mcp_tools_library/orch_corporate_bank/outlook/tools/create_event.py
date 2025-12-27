"""Create event tool for Outlook."""

from typing import Optional, Type
from pydantic import BaseModel, Field, ConfigDict
import uuid

from mcp_core import Tool, InMemoryDatabase
from ..models import (
    CalendarEvent,
    Calendar,
    ImportanceEnum,
    RecurrenceEnum,
    ShowAsEnum,
)


class CreateEventInput(BaseModel):
    """Input model for create_event tool."""

    calendar_id: str = Field(
        ...,
        description="The unique identifier of the calendar where the event will be created.",
        examples=["AAMkAGI2..."],
    )
    subject: str = Field(..., description="Subject or title of the event.", examples=["Meeting"])
    start: str = Field(
        ...,
        description="Start time of the event (ISO-8601, e.g., '2025-01-15T14:00:00').",
        examples=["2025-01-15T14:00:00"],
    )
    end: str = Field(
        ...,
        description="End time of the event (ISO-8601, e.g., '2025-01-15T15:00:00').",
        examples=["2025-01-15T15:00:00"],
    )
    timeZone: Optional[str] = Field(
        None, description="Time zone for the event (e.g., 'Eastern Standard Time').", examples=["Eastern Standard Time"]
    )
    requiredAttendees: Optional[str] = Field(
        None,
        description="Required attendees' email addresses separated by semicolons.",
        examples=["1Yv8H@example.com; 2Bm2o@example.com"],
    )
    optionalAttendees: Optional[str] = Field(
        None,
        description="Optional attendees' email addresses separated by semicolons.",
        examples=["1Yv8H@example.com; 2Bm2o@example.com"],
    )
    body: Optional[str] = Field(
        None, description="Body of the event. Supports HTML.", examples=["<p>Event description</p>"]
    )
    location: Optional[str] = Field(None, description="Location of the event.", examples=["Room 123"])
    importance: Optional[ImportanceEnum] = Field(
        None, description="Importance of the event: low, normal, or high.", examples=["normal"]
    )
    isAllDay: Optional[bool] = Field(
        None, description="Set to true if the event lasts all day.", examples=[True]
    )
    recurrence: Optional[RecurrenceEnum] = Field(
        None, description="Recurrence pattern: none, daily, weekly, monthly, or yearly.", examples=["none"]
    )
    reminderMinutesBeforeStart: Optional[int] = Field(
        None, description="Number of minutes before the event to trigger a reminder.", examples=[15]
    )
    isReminderOn: Optional[bool] = Field(
        None, description="Set to true if an alert is set to remind the user.", examples=[True]
    )
    showAs: Optional[ShowAsEnum] = Field(
        None,
        description="Status to show during the event: free, tentative, busy, oof, workingElsewhere, or unknown.",
        examples=["free"],
    )


class CreateEventOutput(BaseModel):
    """Output model for create_event tool."""
    
    model_config = ConfigDict(extra='forbid')

    event_id: str = Field(..., description="The event's unique identifier.")
    calendar_id: str = Field(
        ..., description="The calendar ID this event was created in."
    )
    subject: str = Field(..., description="Event subject.")
    start: str = Field(..., description="Start time of the event.")
    end: str = Field(..., description="End time of the event.")
    timeZone: Optional[str] = Field(None, description="Time zone of the event.")
    organizer: Optional[str] = Field(
        None, description="Email address of the event organizer."
    )
    location: Optional[str] = Field(None, description="Location of the event.")
    body: Optional[str] = Field(None, description="Body of the event.")
    requiredAttendees: Optional[str] = Field(
        None, description="Required attendees' email addresses separated by semicolons."
    )
    optionalAttendees: Optional[str] = Field(
        None,
        description="Optional attendees' email addresses separated by semicolons.",
    )
    importance: Optional[str] = Field(None, description="Importance of the event.")
    isAllDay: Optional[bool] = Field(None, description="True if the event lasts all day.")
    recurrence: Optional[str] = Field(None, description="Recurrence pattern.")
    reminderMinutesBeforeStart: Optional[int] = Field(
        None, description="Minutes before event start for reminder."
    )
    isReminderOn: Optional[bool] = Field(
        None, description="True if an alert is set to remind the user."
    )
    showAs: Optional[str] = Field(
        None, description="Status to show during the event."
    )


class CreateEvent(Tool):
    """Create a new event in an Outlook calendar."""

    @property
    def name(self) -> str:
        return "create_event"

    @property
    def description(self) -> str:
        return (
            "Creates a new calendar event in a specified Outlook calendar using the Microsoft Graph API. "
            "This function supports recurring events, time zones, attendees, reminders, and allows setting "
            "event importance and visibility. The created event is accessible in the user's or shared calendar."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return CreateEventInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return CreateEventOutput

    async def run(
        self, db: InMemoryDatabase, request: CreateEventInput
    ) -> CreateEventOutput:
        """Create a new calendar event."""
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

        # Generate event ID
        event_id = f"AQMkAGI2{str(uuid.uuid4()).replace('-', '')[:32]}"

        # Create event
        event = CalendarEvent(
            event_id=event_id,
            calendar_id=request.calendar_id,
            subject=request.subject,
            start=request.start,
            end=request.end,
            timeZone=request.timeZone,
            location=request.location,
            body=request.body,
            organizer=calendar.owner_email,
            requiredAttendees=request.requiredAttendees,
            optionalAttendees=request.optionalAttendees,
            showAs=request.showAs,
            importance=request.importance,
            isAllDay=request.isAllDay or False,
            recurrence=request.recurrence,
            isReminderOn=request.isReminderOn or False,
            reminderMinutesBeforeStart=request.reminderMinutesBeforeStart,
        )

        db.create(event)

        return CreateEventOutput(
            event_id=event.event_id,
            calendar_id=event.calendar_id,
            subject=event.subject,
            start=event.start,
            end=event.end,
            timeZone=event.timeZone,
            organizer=event.organizer,
            location=event.location,
            body=event.body,
            requiredAttendees=event.requiredAttendees,
            optionalAttendees=event.optionalAttendees,
            importance=event.importance.value if event.importance else None,
            isAllDay=event.isAllDay,
            recurrence=event.recurrence.value if event.recurrence else None,
            reminderMinutesBeforeStart=event.reminderMinutesBeforeStart,
            isReminderOn=event.isReminderOn,
            showAs=event.showAs.value if event.showAs else None,
        )
