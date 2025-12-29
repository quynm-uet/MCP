"""Data models for Hotel Reservation MCP server."""

from datetime import datetime
from enum import Enum
from typing import ClassVar, List, Optional
from pydantic import BaseModel, Field


class BookingStatus(str, Enum):
    """Booking status values."""
    CONFIRMED = "confirmed"
    PENDING = "pending"
    CANCELLED = "cancelled"
    COMPLETED = "completed"


class PaymentMethod(str, Enum):
    """Payment method values."""
    CREDIT_CARD = "credit_card"
    DEBIT_CARD = "debit_card"
    PAYPAL = "paypal"
    BANK_TRANSFER = "bank_transfer"


class PaymentStatus(str, Enum):
    """Payment status values."""
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    REFUNDED = "refunded"


class Coordinates(BaseModel):
    """Represents geographic coordinates (latitude and longitude)."""
    
    latitude: float = Field(..., description="Latitude coordinate.")
    longitude: float = Field(..., description="Longitude coordinate.")


class Address(BaseModel):
    """Represents a physical address with location details."""
    
    street: str = Field(..., description="Street address.")
    city: str = Field(..., description="City name.")
    state: Optional[str] = Field(None, description="State or province.")
    country: str = Field(..., description="Country name.")
    postal_code: str = Field(..., description="Postal or ZIP code.")
    coordinates: Optional[Coordinates] = Field(None, description="Geographic coordinates of the address.")


class ContactInfo(BaseModel):
    """Represents contact information for a hotel."""
    
    phone: str = Field(..., description="Primary phone number.")
    email: str = Field(..., description="Primary email address.")
    website: Optional[str] = Field(None, description="Hotel website URL.")


class RoomType(BaseModel):
    """Represents a specific room type with its features and pricing."""
    
    room_type_id: str = Field(..., description="Unique identifier for the room type.")
    name: str = Field(..., description="Name of the room type (e.g., 'Standard', 'Deluxe', 'Suite').")
    description: str = Field(..., description="Description of the room type and its features.")
    max_occupancy: int = Field(..., description="Maximum number of guests that can stay in this room type.")
    bed_type: str = Field(..., description="Type of bed(s) in the room (e.g., 'King', 'Queen', 'Twin').")
    amenities: List[str] = Field(default_factory=list, description="Room-specific amenities (e.g., 'balcony', 'ocean_view', 'minibar').")
    base_price: float = Field(..., description="Base price per night for this room type.")
    size_sqm: int = Field(..., description="Room size in square meters.")


class Hotel(BaseModel):
    """Represents a hotel with its basic information, amenities, location, and pricing details."""
    
    table_name: ClassVar[str] = "hotels"
    
    hotel_id: str = Field(..., description="Unique identifier for the hotel.")
    name: str = Field(..., description="Name of the hotel.")
    description: str = Field(..., description="Detailed description of the hotel and its features.")
    address: Address = Field(..., description="Physical address of the hotel.")
    star_rating: int = Field(..., ge=1, le=5, description="Hotel star rating (1-5 stars).")
    amenities: List[str] = Field(default_factory=list, description="List of hotel amenities (e.g., 'wifi', 'pool', 'gym', 'spa').")
    room_types: List[RoomType] = Field(default_factory=list, description="Available room types at the hotel.")
    contact_info: ContactInfo = Field(..., description="Hotel contact information including phone and email.")
    images: List[str] = Field(default_factory=list, description="URLs of hotel images.")
    
    def get_id(self) -> str:
        """Return the unique identifier for this hotel."""
        return self.hotel_id


class Availability(BaseModel):
    """Represents room availability for a specific hotel and date range."""
    
    table_name: ClassVar[str] = "availability"
    
    id: str = Field(..., description="Unique identifier for the availability record.")
    hotel_id: str = Field(..., description="Identifier of the hotel.")
    room_type_id: str = Field(..., description="Identifier of the room type.")
    date: str = Field(..., description="Date in YYYY-MM-DD format.")
    available_rooms: int = Field(..., ge=0, description="Number of rooms available for this room type on this date.")
    price_per_night: float = Field(..., description="Price per night for this room type on this date.")
    is_available: bool = Field(..., description="Whether the room type is available on this date.")
    
    def get_id(self) -> str:
        """Return the unique identifier for this availability record."""
        return self.id


class Guest(BaseModel):
    """Represents an individual guest's information."""
    
    first_name: str = Field(..., description="Guest's first name.")
    last_name: str = Field(..., description="Guest's last name.")
    email: Optional[str] = Field(None, description="Guest's email address.")
    phone: Optional[str] = Field(None, description="Guest's phone number.")
    date_of_birth: Optional[str] = Field(None, description="Guest's date of birth in YYYY-MM-DD format.")


class GuestDetails(BaseModel):
    """Represents guest information for a booking."""
    
    primary_guest: Guest = Field(..., description="Information about the primary guest.")
    additional_guests: List[Guest] = Field(default_factory=list, description="Information about additional guests.")


class PaymentDetails(BaseModel):
    """Represents payment information for a booking."""
    
    payment_method: PaymentMethod = Field(..., description="Method of payment used.")
    card_last_four: Optional[str] = Field(None, description="Last four digits of the payment card.")
    payment_status: PaymentStatus = Field(..., description="Status of the payment.")
    transaction_id: Optional[str] = Field(None, description="Unique identifier for the payment transaction.")


class Booking(BaseModel):
    """Represents a hotel reservation with guest details, dates, and payment information."""
    
    table_name: ClassVar[str] = "bookings"
    
    booking_id: str = Field(..., description="Unique identifier for the booking.")
    hotel_id: str = Field(..., description="Identifier of the hotel.")
    room_type_id: str = Field(..., description="Identifier of the booked room type.")
    user_id: str = Field(..., description="Identifier of the user who made the booking.")
    guest_details: GuestDetails = Field(..., description="Information about the guest(s) staying.")
    check_in_date: str = Field(..., description="Check-in date in YYYY-MM-DD format.")
    check_out_date: str = Field(..., description="Check-out date in YYYY-MM-DD format.")
    number_of_guests: int = Field(..., ge=1, description="Number of guests staying.")
    total_price: float = Field(..., description="Total price for the entire stay.")
    booking_status: BookingStatus = Field(..., description="Current status of the booking.")
    payment_details: PaymentDetails = Field(..., description="Payment information for the booking.")
    special_requests: Optional[str] = Field(None, description="Special requests or notes for the hotel.")
    created_at: str = Field(..., description="Timestamp when the booking was created.")
    
    def get_id(self) -> str:
        """Return the unique identifier for this booking."""
        return self.booking_id

