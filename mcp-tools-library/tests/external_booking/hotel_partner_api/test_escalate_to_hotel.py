"""Tests for escalate_to_hotel tool."""

import pytest
from mcp_core import InMemoryDatabase
from mcp_tools_library.external_booking.hotel_partner_api.tools.escalate_to_hotel import (
    EscalateToHotelTool,
    EscalateToHotelInput,
)
from mcp_tools_library.external_booking.hotel_partner_api.models import (
    EscalationDetails,
)
from mcp_tools_library.external_booking.booking_api.models import Booking
from mcp_tools_library.external_booking.zendesk.models import Ticket


@pytest.mark.anyio
async def test_escalate_to_hotel_success(db: InMemoryDatabase):
    """Test successful escalation creation."""
    tool = EscalateToHotelTool()
    
    escalation_details = EscalationDetails(
        issue_type="same-day-modification",
        description="Customer needs to change check-in time to 2 PM today"
    )
    
    request = EscalateToHotelInput(
        hotel_id="HTL-00012345",
        booking_reference="BKG-00012345",
        escalation_details=escalation_details
    )
    
    result = await tool.run(db, request)
    
    assert result.escalation_ticket_id.startswith("ZDSK-")
    # Premium hotel uses escalation_contact when available
    assert result.hotel_contact_email == "director@grandplaza.com"
    assert result.hotel_contact_phone == "+1-555-0001"


@pytest.mark.anyio
async def test_escalate_to_hotel_uses_escalation_contact(db: InMemoryDatabase):
    """Test that escalation uses escalation_contact when available."""
    tool = EscalateToHotelTool()
    
    escalation_details = EscalationDetails(
        issue_type="guest-complaint",
        description="Guest complaint about room cleanliness"
    )
    
    request = EscalateToHotelInput(
        hotel_id="HTL-00012345",
        booking_reference="BKG-00012345",
        escalation_details=escalation_details
    )
    
    result = await tool.run(db, request)
    
    # Should use escalation_contact if available (premium hotel has it)
    assert result.hotel_contact_email == "director@grandplaza.com"


@pytest.mark.anyio
async def test_escalate_to_hotel_sequential_ticket_ids(db: InMemoryDatabase):
    """Test that ticket IDs are generated sequentially."""
    tool = EscalateToHotelTool()
    
    escalation_details = EscalationDetails(
        issue_type="system-error",
        description="System error during booking modification"
    )
    
    request = EscalateToHotelInput(
        hotel_id="HTL-00012345",
        booking_reference="BKG-00012345",
        escalation_details=escalation_details
    )
    
    result1 = await tool.run(db, request)
    result2 = await tool.run(db, request)
    
    # Extract ticket numbers
    ticket_num1 = int(result1.escalation_ticket_id.split("-")[1])
    ticket_num2 = int(result2.escalation_ticket_id.split("-")[1])
    
    # Second ticket should be one higher than first
    assert ticket_num2 == ticket_num1 + 1


@pytest.mark.anyio
async def test_escalate_to_hotel_invalid_hotel(db: InMemoryDatabase):
    """Test escalation with invalid hotel ID."""
    tool = EscalateToHotelTool()
    
    escalation_details = EscalationDetails(
        issue_type="same-day-modification",
        description="Test escalation"
    )
    
    request = EscalateToHotelInput(
        hotel_id="HTL-99999999",
        booking_reference="BKG-00012345",
        escalation_details=escalation_details
    )
    
    with pytest.raises(tool.ExecutionError, match="Hotel 'HTL-99999999' not found"):
        await tool.run(db, request)


@pytest.mark.anyio
async def test_escalate_to_hotel_invalid_booking(db: InMemoryDatabase):
    """Test escalation with invalid booking reference."""
    tool = EscalateToHotelTool()
    
    escalation_details = EscalationDetails(
        issue_type="same-day-modification",
        description="Test escalation"
    )
    
    request = EscalateToHotelInput(
        hotel_id="HTL-00012345",
        booking_reference="BKG-99999999",
        escalation_details=escalation_details
    )
    
    with pytest.raises(tool.ExecutionError, match="Booking 'BKG-99999999' not found"):
        await tool.run(db, request)


@pytest.mark.anyio
async def test_escalate_to_hotel_ticket_stored_in_db(db: InMemoryDatabase):
    """Test that escalation ticket is stored in Zendesk database."""
    tool = EscalateToHotelTool()
    
    escalation_details = EscalationDetails(
        issue_type="large-group-booking",
        description="Large group booking modification request"
    )
    
    request = EscalateToHotelInput(
        hotel_id="HTL-00012345",
        booking_reference="BKG-00012345",
        escalation_details=escalation_details
    )
    
    result = await tool.run(db, request)
    
    # Verify ticket is in Zendesk database using get_all
    tickets = db.get_all(Ticket)
    
    # Find our ticket
    ticket = next((t for t in tickets if t.id == result.escalation_ticket_id), None)
    assert ticket is not None
    # Check Zendesk Ticket fields
    assert ticket.subject == "Hotel Escalation: large-group-booking"
    assert ticket.description == "Large group booking modification request"
    assert ticket.type.value == "incident"
    assert ticket.status.value == "open"
    assert ticket.priority.value == "high"
    # Check hotel escalation custom fields
    assert ticket.booking_reference == "BKG-00012345"
    assert ticket.hotel_id == "HTL-00012345"
    assert ticket.escalation_reason == "large-group-booking"


@pytest.mark.anyio
async def test_escalate_to_hotel_standard_tier_hotel(db: InMemoryDatabase):
    """Test escalation for standard tier hotel."""
    tool = EscalateToHotelTool()
    
    escalation_details = EscalationDetails(
        issue_type="hotel-confirmation-required",
        description="Need confirmation for special request"
    )
    
    request = EscalateToHotelInput(
        hotel_id="HTL-00012346",
        booking_reference="BKG-00012345",
        escalation_details=escalation_details
    )
    
    result = await tool.run(db, request)
    
    # Standard tier hotel should use regular contact (no escalation_contact)
    assert result.hotel_contact_email == "contact@citycenter.com"
    assert result.hotel_contact_phone == "+1-555-0002"