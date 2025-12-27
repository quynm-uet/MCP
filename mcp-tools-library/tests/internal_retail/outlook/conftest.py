import pytest
from datetime import datetime
from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.internal_retail.outlook.models import (
    GraphClientReceiveMessage,
    GraphClientReceiveFileAttachment,
    Calendar,
    GraphCalendarEventClientReceive,
    EmailAddressV2,
    ImportanceEnum,
)


@pytest.fixture(scope="function")
def real_db():
    """Prepare an in-memory DB with mock Outlook data."""
    db = InMemoryDatabase()
    db._store = {}

    # Create test messages
    messages = [
        GraphClientReceiveMessage(
            id="AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAAB",
            from_address="sender@example.com",
            to_recipients="recipient@example.com",
            subject="Test Email",
            body="<p>This is a test email.</p>",
            importance=ImportanceEnum.normal,
            body_preview="This is a test email.",
            has_attachments=False,
            internet_message_id="<CA+12345@example.com>",
            conversation_id="AAQkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOAAQAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA=",
            received_date_time=datetime(2024, 1, 15, 10, 30, 0),
            is_read=False,
            attachments=None,
            is_html=True,
            sensitivity_label_info=None,
            folder_path="Inbox",
            mailbox_address=None,
        ),
        GraphClientReceiveMessage(
            id="AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAAC",
            from_address="manager@example.com",
            to_recipients="team@example.com",
            cc_recipients="boss@example.com",
            subject="Project Update",
            body="<p>Project status update.</p>",
            importance=ImportanceEnum.high,
            body_preview="Project status update.",
            has_attachments=True,
            internet_message_id="<CA+67890@example.com>",
            conversation_id="AAQkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOAAQAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA=",
            received_date_time=datetime(2024, 1, 16, 14, 20, 0),
            is_read=True,
            attachments=[
                GraphClientReceiveFileAttachment(
                    id="att1",
                    name="report.pdf",
                    content_bytes="VGhpcyBpcyBhIHNhbXBsZSBmaWxlLg==",
                    content_type="application/pdf",
                    size=1024,
                    is_inline=False,
                    last_modified_date_time=datetime(2024, 1, 16, 14, 15, 0),
                )
            ],
            is_html=True,
            sensitivity_label_info=None,
            folder_path="Inbox",
            mailbox_address=None,
        ),
    ]

    # Create test calendars
    calendars = [
        Calendar(
            id="AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA=",
            name="Calendar",
            owner=EmailAddressV2(name="John Doe", address="john.doe@example.com"),
        )
    ]

    # Create test events
    events = [
        GraphCalendarEventClientReceive(
            id="AQMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA=",
            subject="Team Meeting",
            start="2024-02-01T10:00:00.0000000",
            end="2024-02-01T11:00:00.0000000",
            start_with_time_zone="2024-02-01T10:00:00.0000000+00:00",
            end_with_time_zone="2024-02-01T11:00:00.0000000+00:00",
            body="<p>Weekly team sync meeting.</p>",
            is_html=True,
            created_date_time="2024-01-30T14:00:00.0000000Z",
            last_modified_date_time="2024-01-30T14:00:00.0000000Z",
            organizer="john.doe@example.com",
            time_zone="Pacific Standard Time",
            calendar_id="AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA=",
        ),
        GraphCalendarEventClientReceive(
            id="AQMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAAB",
            subject="Client Presentation",
            start="2024-05-15T14:00:00.0000000",
            end="2024-05-15T15:30:00.0000000",
            start_with_time_zone="2024-05-15T14:00:00.0000000+00:00",
            end_with_time_zone="2024-05-15T15:30:00.0000000+00:00",
            body="<p>Quarterly review presentation.</p>",
            is_html=True,
            created_date_time="2024-05-10T10:00:00.0000000Z",
            last_modified_date_time="2024-05-10T10:00:00.0000000Z",
            organizer="john.doe@example.com",
            time_zone="Pacific Standard Time",
            calendar_id="AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA=",
            location="Conference Room A",
            importance=ImportanceEnum.high,
        ),
    ]
    
    # Add draft message for testing
    draft_message = GraphClientReceiveMessage(
        id="AAMkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOABGAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAAD",
        from_address="sender@example.com",
        to_recipients="recipient@example.com",
        subject="Draft Email",
        body="<p>This is a draft email.</p>",
        importance=ImportanceEnum.normal,
        body_preview="This is a draft email.",
        has_attachments=False,
        internet_message_id="<CA+DRAFT@example.com>",
        conversation_id="AAQkAGI2MTM0YTc4LTk2YjgtNDRkZS05OGVkLWM3M2FmODY2OWUxOAAQAAAAAAAiQ8W967B7TKBjgx9rVEURBwA1MTM0YTc4LTk2YjgtNDRkZS05OGVkAAAAAAEJAAA=",
        received_date_time=datetime(2024, 1, 20, 9, 0, 0),
        is_read=False,
        attachments=None,
        is_html=True,
        sensitivity_label_info=None,
        folder_path="Drafts",
        mailbox_address=None,
    )
    messages.append(draft_message)

    db._store[GraphClientReceiveMessage] = messages
    db._store[Calendar] = calendars
    db._store[GraphCalendarEventClientReceive] = events
    db._stem_to_model_cls = {
        "message": GraphClientReceiveMessage,
        "calendar": Calendar,
        "calendarevent": GraphCalendarEventClientReceive,
    }
    db._model_cls_to_stem = {
        GraphClientReceiveMessage: "message",
        Calendar: "calendar",
        GraphCalendarEventClientReceive: "calendarevent",
    }
    return db

