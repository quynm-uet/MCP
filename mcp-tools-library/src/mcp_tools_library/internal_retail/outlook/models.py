from datetime import datetime
from enum import Enum
from typing import ClassVar, List, Optional
from pydantic import BaseModel, Field


# ==============================
# ENUMS
# ==============================

class ImportanceEnum(str, Enum):
    """Email/Event importance levels."""
    low = "low"
    normal = "normal"
    high = "high"


class SensitivityEnum(str, Enum):
    """Email/Event sensitivity levels."""
    normal = "normal"
    personal = "personal"
    private = "private"
    confidential = "confidential"


class ResponseTypeEnum(str, Enum):
    """Calendar event response types."""
    none = "none"
    organizer = "organizer"
    tentatively_accepted = "tentativelyAccepted"
    accepted = "accepted"
    declined = "declined"
    not_responded = "notResponded"


class RecurrenceEnum(str, Enum):
    """Recurrence patterns for calendar events."""
    none = "none"
    daily = "daily"
    weekly = "weekly"
    monthly = "monthly"
    yearly = "yearly"


class ShowAsEnum(str, Enum):
    """Show status during calendar event."""
    free = "free"
    tentative = "tentative"
    busy = "busy"
    oof = "oof"
    working_elsewhere = "workingElsewhere"
    unknown = "unknown"


# ==============================
# CORE MODELS
# ==============================

class SensitivityLabelMetadata(BaseModel):
    """Sensitivity label metadata for email or attachment."""
    sensitivity_label_id: Optional[str] = Field(None, alias="sensitivityLabelId", description="SensitivityLabel Id.")
    name: Optional[str] = Field(None, description="SensitivityLabel name.")
    display_name: Optional[str] = Field(None, alias="displayName", description="SensitivityLabel display name info.")
    tooltip: Optional[str] = Field(None, description="SensitivityLabel details on tooltip.")
    priority: Optional[int] = Field(None, description="SensitivityLabel priority.")
    color: Optional[str] = Field(None, description="SensitivityLabel color.")
    is_encrypted: Optional[bool] = Field(None, alias="isEncrypted", description="Is SensitivityLabel Encrypted.")
    is_enabled: Optional[bool] = Field(None, alias="isEnabled", description="Whether SensitivityLabel is Enabled.")
    is_parent: Optional[bool] = Field(None, alias="isParent", description="Whether SensitivityLabel is Parent.")
    parent_sensitivity_label_id: Optional[str] = Field(None, alias="parentSensitivityLabelId", description="Parent SensitivityLabel Id.")

    class Config:
        populate_by_name = True


class GraphClientReceiveFileAttachment(BaseModel):
    """File Attachment for GraphClientReceiveMessage."""
    id: Optional[str] = Field(None, description="Attachment Id.")
    name: Optional[str] = Field(None, description="Attachment name.")
    content_bytes: Optional[str] = Field(None, alias="contentBytes", description="Attachment content.")
    content_type: Optional[str] = Field(None, alias="contentType", description="Attachment content type.")
    size: Optional[int] = Field(None, description="The size in bytes of the attachment.")
    is_inline: Optional[bool] = Field(None, alias="isInline", description="Set to true if this is an inline attachment.")
    last_modified_date_time: Optional[datetime] = Field(None, alias="lastModifiedDateTime", description="The date and time when the attachment was last modified.")
    content_id: Optional[str] = Field(None, alias="contentId", description="Content Id.")

    class Config:
        populate_by_name = True


class GraphClientReceiveMessage(BaseModel):
    """Graph Client Receive Email Message."""
    table_name: ClassVar[str] = "Message"
    
    id: Optional[str] = Field(None, description="The unique identifier of the message.")
    from_address: Optional[str] = Field(None, alias="from", description="The mailbox owner and sender of the message.")
    to_recipients: Optional[str] = Field(None, alias="toRecipients", description="The recipients for the message.")
    cc_recipients: Optional[str] = Field(None, alias="ccRecipients", description="The Cc recipients for the message.")
    bcc_recipients: Optional[str] = Field(None, alias="bccRecipients", description="The Bcc recipients for the message.")
    reply_to: Optional[str] = Field(None, alias="replyTo", description="The email addresses to use when replying.")
    subject: Optional[str] = Field(None, description="The subject of the message.")
    body: Optional[str] = Field(None, description="The body of the message.")
    importance: Optional[ImportanceEnum] = Field(None, description="The importance of the message (low, normal, high).")
    body_preview: Optional[str] = Field(None, alias="bodyPreview", description="The preview of the message.")
    has_attachments: Optional[bool] = Field(None, alias="hasAttachments", description="Indicates whether the message has attachments.")
    internet_message_id: Optional[str] = Field(None, alias="internetMessageId", description="The message ID in the format specified by RFC2822.")
    conversation_id: Optional[str] = Field(None, alias="conversationId", description="The Id of the conversation the email belongs to.")
    received_date_time: Optional[datetime] = Field(None, alias="receivedDateTime", description="The date and time the message was received.")
    is_read: Optional[bool] = Field(None, alias="isRead", description="Indicates whether the message has been read.")
    attachments: Optional[List[GraphClientReceiveFileAttachment]] = Field(None, description="The file attachments for the message.")
    is_html: Optional[bool] = Field(None, alias="isHtml", description="Is Html?")
    sensitivity_label_info: Optional[List[SensitivityLabelMetadata]] = Field(None, alias="sensitivityLabelInfo", description="Sensitivity label information associated with the message.")
    folder_path: Optional[str] = Field(None, description="Folder path where the message is stored.")
    mailbox_address: Optional[str] = Field(None, description="Mailbox address for shared mailboxes.")

    def get_id(self) -> str:
        """Return primary ID for database lookups."""
        return self.id or ""

    class Config:
        populate_by_name = True


class EmailAddressV2(BaseModel):
    """Represents an email address for calendar owners and event attendees."""
    name: Optional[str] = Field(None, description="Display name of the email address.")
    address: Optional[str] = Field(None, description="The email address.")


class Calendar(BaseModel):
    """Calendar model."""
    id: str = Field(..., description="The unique identifier of the calendar.")
    name: str = Field(default="Calendar", description="The display name of the calendar.")
    owner: Optional[EmailAddressV2] = Field(None, description="Owner of the calendar.")

    def get_id(self) -> str:
        """Return primary ID for database lookups."""
        return self.id


class GraphCalendarEventClientReceive(BaseModel):
    """Connector specific calendar event model class for the client with Graph API."""
    table_name: ClassVar[str] = "CalendarEvent"
    
    id: str = Field(..., description="The event's unique identifier.")
    subject: str = Field(..., description="Event subject.")
    start: str = Field(..., description="Start time of the event (example: '2017-08-29T04:00:00.0000000').")
    end: str = Field(..., description="End time of the event (example: '2017-08-29T05:00:00.0000000').")
    start_with_time_zone: Optional[str] = Field(None, alias="startWithTimeZone", description="Start time of the event with time zone (example: '2017-08-29T04:00:00.0000000+00:00').")
    end_with_time_zone: Optional[str] = Field(None, alias="endWithTimeZone", description="End time of the event with time zone (example: '2017-08-29T05:00:00.0000000+00:00').")
    body: Optional[str] = Field(None, description="Body of the message associated with the event.")
    is_html: Optional[bool] = Field(None, alias="isHtml", description="Set to true if the body is Html.")
    response_type: Optional[ResponseTypeEnum] = Field(None, alias="responseType", description="The response type of the event (none, organizer, tentativelyAccepted, accepted, declined or notResponded).")
    response_time: Optional[str] = Field(None, alias="responseTime", description="The response time of the event.")
    created_date_time: Optional[str] = Field(None, alias="createdDateTime", description="The date and time that the event was created.")
    last_modified_date_time: Optional[str] = Field(None, alias="lastModifiedDateTime", description="The date and time that the event was last modified.")
    organizer: Optional[str] = Field(None, description="The organizer of the event.")
    time_zone: Optional[str] = Field(None, alias="timeZone", description="Time zone of the event.")
    series_master_id: Optional[str] = Field(None, alias="seriesMasterId", description="Unique identifier for Series Master event type.")
    i_cal_uid: Optional[str] = Field(None, alias="iCalUId", description="A unique identifier for an event across calendars. This ID is different for each occurrence in a recurring series.")
    categories: Optional[List[str]] = Field(None, description="The categories associated with the event.")
    web_link: Optional[str] = Field(None, alias="webLink", description="The URL to open the event in Outlook Web App.")
    required_attendees: Optional[str] = Field(None, alias="requiredAttendees", description="Required attendees for the event separated by semicolons.")
    optional_attendees: Optional[str] = Field(None, alias="optionalAttendees", description="Optional attendees for the event separated by semicolons.")
    resource_attendees: Optional[str] = Field(None, alias="resourceAttendees", description="Resource attendees for the event separated by semicolons.")
    location: Optional[str] = Field(None, description="Location of the event.")
    importance: Optional[ImportanceEnum] = Field(None, description="The importance of the event: low, normal, or high.")
    is_all_day: Optional[bool] = Field(None, alias="isAllDay", description="Set to true if the event lasts all day.")
    recurrence: Optional[RecurrenceEnum] = Field(None, description="The recurrence pattern for the event: none, daily, weekly, monthly or yearly.")
    recurrence_end: Optional[str] = Field(None, alias="recurrenceEnd", description="End Date of the recurrence.")
    number_of_occurrences: Optional[int] = Field(None, alias="numberOfOccurences", description="How many times to repeat the event.")
    reminder_minutes_before_start: Optional[int] = Field(None, alias="reminderMinutesBeforeStart", description="Time in minutes before event start to remind.")
    is_reminder_on: Optional[bool] = Field(None, alias="isReminderOn", description="Set to true if an alert is set to remind the user of the event.")
    show_as: Optional[ShowAsEnum] = Field(None, alias="showAs", description="Status to show during the event: free, tentative, busy, oof, workingElsewhere or unknown.")
    response_requested: Optional[bool] = Field(None, alias="responseRequested", description="Set to true if the sender would like a response when the event is accepted or declined.")
    sensitivity: Optional[SensitivityEnum] = Field(None, description="The possible values are: normal, personal, private, confidential.")
    calendar_id: Optional[str] = Field(None, description="The calendar ID this event belongs to.")

    def get_id(self) -> str:
        """Return primary ID for database lookups."""
        return self.id

    class Config:
        populate_by_name = True


__all__ = [
    "GraphClientReceiveMessage",
    "GraphClientReceiveFileAttachment",
    "SensitivityLabelMetadata",
    "GraphCalendarEventClientReceive",
    "EmailAddressV2",
    "Calendar",
    "ImportanceEnum",
    "SensitivityEnum",
    "ResponseTypeEnum",
    "RecurrenceEnum",
    "ShowAsEnum",
]

