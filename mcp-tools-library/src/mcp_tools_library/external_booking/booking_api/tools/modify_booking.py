"""Modify booking tool for Booking Management System.

Execute modifications to an existing booking.

Updates booking details including dates, room type, board type, guest counts, or special requests.
Calculates price differences, applies modification tracking, and returns updated booking confirmation.
This is the primary write operation for all booking changes.
"""

from typing import Type, Optional
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime, timezone

from mcp_core import InMemoryDatabase, Tool
from ..models import Booking, HotelInventory, RoomType, BoardType, BookingStatus, ModificationDetails


# Fixed time for deterministic behavior (2025-11-25T10:00:00Z)
FIXED_CURRENT_TIME = datetime(2025, 11, 25, 10, 0, 0, tzinfo=timezone.utc)


class ModifyBookingInput(BaseModel):
    """Input model for modify_booking tool."""
    
    booking_reference: str = Field(
        ...,
        description="Booking reference number",
        examples=["BKG-00012345"]
    )
    modification_details: ModificationDetails = Field(
        ...,
        description="Object containing fields to modify",
        examples=[
            {"check_in_date": "2025-12-16T15:00:00Z", "room_type": "suite"},
            {"room_type": "suite", "board_type": "half_board"},
            {"adults_count": 3, "children_count": 2},
            {"special_requests": ["late checkout", "high floor"]}
        ]
    )


class ModifyBookingOutput(BaseModel):
    """Output model for modify_booking tool."""
    
    model_config = ConfigDict(extra='forbid')
    
    updated_booking: dict = Field(
        ...,
        description="Updated booking record with new configuration"
    )
    price_difference: float = Field(
        ...,
        description="Price difference due to modification (positive for additional charge, negative for refund)"
    )


class ModifyBookingTool(Tool):
    """Tool for executing modifications to an existing booking."""
    
    @property
    def name(self) -> str:
        return "modify_booking"
    
    @property
    def description(self) -> str:
        return (
            "Updates booking details including dates, room type, board type, guest counts, or special requests. "
            "Calculates price differences, applies modification tracking, and returns updated booking confirmation. "
            "This is the primary write operation for all booking changes."
        )
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return ModifyBookingInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return ModifyBookingOutput
    
    async def run(self, db: InMemoryDatabase, request: ModifyBookingInput) -> ModifyBookingOutput:
        """Execute booking modifications."""
        
        # Find the booking
        all_bookings = db.get_all(Booking)
        booking = None
        for b in all_bookings:
            if b.booking_reference == request.booking_reference:
                booking = b
                break
        
        if booking is None:
            raise Tool.ExecutionError(f"Booking not found with booking_reference '{request.booking_reference}'")
        
        # Minimal hard guard: booking must be confirmed to modify
        if booking.booking_status != BookingStatus.CONFIRMED:
            raise Tool.ExecutionError(
                f"Booking cannot be modified. Current status is '{booking.booking_status.value}', must be 'confirmed'"
            )
        
        # Track what fields are being modified
        modifications = []
        price_difference = 0.0
        
        # Store original values for price calculation
        original_check_in = booking.check_in_date
        original_check_out = booking.check_out_date
        original_room_type = booking.room_type
        original_board_type = booking.board_type
        original_value = booking.booking_value
        
        # Apply modifications
        mod_details = request.modification_details
        
        if mod_details.check_in_date is not None:
            booking.check_in_date = mod_details.check_in_date
            modifications.append(f"check_in_date: {original_check_in} -> {mod_details.check_in_date}")
        
        if mod_details.check_out_date is not None:
            booking.check_out_date = mod_details.check_out_date
            modifications.append(f"check_out_date: {original_check_out} -> {mod_details.check_out_date}")
        
        if mod_details.room_type is not None:
            booking.room_type = mod_details.room_type
            modifications.append(f"room_type: {original_room_type.value} -> {mod_details.room_type.value}")
        
        if mod_details.board_type is not None:
            booking.board_type = mod_details.board_type
            modifications.append(f"board_type: {original_board_type.value} -> {mod_details.board_type.value}")
        
        if mod_details.adults_count is not None:
            original_adults = booking.adults_count
            booking.adults_count = mod_details.adults_count
            modifications.append(f"adults_count: {original_adults} -> {mod_details.adults_count}")
        
        if mod_details.children_count is not None:
            original_children = booking.children_count
            booking.children_count = mod_details.children_count
            modifications.append(f"children_count: {original_children} -> {mod_details.children_count}")
        
        if mod_details.special_requests is not None:
            # Handle null as empty list
            new_requests = mod_details.special_requests if mod_details.special_requests is not None else []
            booking.special_requests = new_requests
            modifications.append(f"special_requests updated")
        
        if mod_details.booking_status is not None:
            original_status = booking.booking_status
            booking.booking_status = mod_details.booking_status
            modifications.append(f"booking_status: {original_status.value} -> {mod_details.booking_status.value}")
        
        # Calculate price difference if dates, room_type, or board_type changed
        if (mod_details.check_in_date is not None or 
            mod_details.check_out_date is not None or
            mod_details.room_type is not None or 
            mod_details.board_type is not None):
            
            new_value = self._calculate_booking_value(
                db,
                booking.hotel_id,
                booking.check_in_date,
                booking.check_out_date,
                booking.room_type,
                booking.board_type
            )
            
            if new_value is not None:
                price_difference = new_value - original_value
                booking.booking_value = new_value
            else:
                # If we can't calculate (no inventory data), keep original value
                price_difference = 0.0
        
        # Add modification history entry
        timestamp = FIXED_CURRENT_TIME.isoformat().replace('+00:00', 'Z')
        history_entry = f"{timestamp}: " + "; ".join(modifications)
        booking.modification_history.append(history_entry)
        
        # Update timestamp
        booking.updated_at = timestamp
        
        # Save changes to database
        db.update(booking)
        
        return ModifyBookingOutput(
            updated_booking=booking.model_dump(),
            price_difference=round(price_difference, 2)
        )
    
    def _calculate_booking_value(
        self,
        db: InMemoryDatabase,
        hotel_id: str,
        check_in_date: str,
        check_out_date: str,
        room_type: RoomType,
        board_type: BoardType
    ) -> Optional[float]:
        """Calculate booking value based on hotel inventory pricing."""
        
        try:
            check_in = datetime.fromisoformat(check_in_date.replace('Z', '+00:00'))
            check_out = datetime.fromisoformat(check_out_date.replace('Z', '+00:00'))
        except ValueError:
            return None
        
        # Get inventory records
        all_inventory = db.get_all(HotelInventory)
        total_value = 0.0
        nights_counted = 0
        
        # Sum up price_per_night for each night in the date range
        for inv in all_inventory:
            if (inv.hotel_id == hotel_id and 
                inv.room_type == room_type and 
                inv.board_type == board_type):
                
                try:
                    inv_date = datetime.fromisoformat(inv.date.replace('Z', '+00:00'))
                    if check_in <= inv_date < check_out:
                        total_value += inv.price_per_night
                        nights_counted += 1
                except ValueError:
                    continue
        
        return total_value if nights_counted > 0 else None
