"""Data models for Outlook toolset.

Microsoft Outlook/Graph API integration for calendar management.
Manages calendars and calendar events for bank employees.
"""

from enum import Enum
from typing import ClassVar, Optional
from pydantic import BaseModel, Field


# ==============================
# ENUMS
# ==============================

class ShowAsEnum(str, Enum):
    """Show status during calendar event."""
    FREE = "free"
    TENTATIVE = "tentative"
    BUSY = "busy"
    OOF = "oof"
    WORKING_ELSEWHERE = "workingElsewhere"
    UNKNOWN = "unknown"


class ImportanceEnum(str, Enum):
    """Event importance levels."""
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"


class RecurrenceEnum(str, Enum):
    """Recurrence patterns for calendar events."""
    NONE = "none"
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    YEARLY = "yearly"


# ==============================
# MODELS
# ==============================

class Calendar(BaseModel):
    """User calendar from Microsoft Outlook/Graph API.
    
    Each user has a primary calendar and may have additional shared or group calendars.
    Used for scheduling meetings, checking availability, and calendar management.
    """
    
    table_name: ClassVar[str] = "Calendars"
    
    calendar_id: str = Field(
        ...,
        description="Unique identifier for the calendar (Microsoft Graph calendar ID, e.g., 'AAMkAGI2...')."
    )
    name: str = Field(
        ...,
        description="Display name of the calendar (e.g., 'Calendar', 'Team Meetings')."
    )
    owner_email: str = Field(
        ...,
        description="Email address of the calendar owner. Must match Salesforce.Employees.email (FK)."
    )
    owner_name: Optional[str] = Field(
        None,
        description="Display name of the calendar owner (denormalized from Employees)."
    )
    
    def get_id(self) -> str:
        """Return unique identifier for this calendar."""
        return self.calendar_id


class CalendarEvent(BaseModel):
    """Calendar event from Microsoft Outlook.
    
    Used for scheduling, availability checking, meeting coordination, and time management.
    Events are retrieved and created via Microsoft Graph API.
    """
    
    table_name: ClassVar[str] = "CalendarEvents"
    
    event_id: str = Field(
        ...,
        description="Unique identifier for the event (Microsoft Graph event ID)."
    )
    calendar_id: str = Field(
        ...,
        description="Calendar this event belongs to (FK to Calendars.calendar_id)."
    )
    subject: str = Field(
        ...,
        description="Event subject/title."
    )
    start: str = Field(
        ...,
        description="Start time of the event (ISO-8601, e.g., '2025-01-15T14:00:00')."
    )
    end: str = Field(
        ...,
        description="End time of the event (ISO-8601, e.g., '2025-01-15T15:00:00')."
    )
    timeZone: Optional[str] = Field(
        None,
        description="Time zone for the event (e.g., 'Eastern Standard Time')."
    )
    location: Optional[str] = Field(
        None,
        description="Location of the event (room name, address, or virtual meeting link)."
    )
    body: Optional[str] = Field(
        None,
        description="Event description/body content (supports HTML)."
    )
    organizer: Optional[str] = Field(
        None,
        description="Email address of the event organizer."
    )
    requiredAttendees: Optional[str] = Field(
        None,
        description="Required attendees' email addresses (semicolon-separated)."
    )
    optionalAttendees: Optional[str] = Field(
        None,
        description="Optional attendees' email addresses (semicolon-separated)."
    )
    showAs: Optional[ShowAsEnum] = Field(
        None,
        description="Status shown during the event."
    )
    importance: Optional[ImportanceEnum] = Field(
        None,
        description="Event importance level."
    )
    isAllDay: Optional[bool] = Field(
        None,
        description="True if the event lasts all day."
    )
    recurrence: Optional[RecurrenceEnum] = Field(
        None,
        description="Recurrence pattern for the event."
    )
    isReminderOn: Optional[bool] = Field(
        None,
        description="True if reminder is enabled."
    )
    reminderMinutesBeforeStart: Optional[int] = Field(
        None,
        description="Minutes before event start to trigger reminder."
    )
    
    def get_id(self) -> str:
        """Return unique identifier for this event."""
        return self.event_id


__all__ = [
    "ShowAsEnum",
    "ImportanceEnum",
    "RecurrenceEnum",
    "Calendar",
    "CalendarEvent",
]
