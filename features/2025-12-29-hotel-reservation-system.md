# Feature: Hotel Reservation System

**Status:** Planning

## Requirements

### Overview
Implement a Hotel Reservation System MCP toolset with 5 tools and 10 data models to simulate hotel booking operations.

### Data Models (10)
1. **Hotel** - Core hotel information with amenities, rooms, location
2. **RoomType** - Room type definitions with pricing and features
3. **Availability** - Room availability per date
4. **Booking** - Reservation records with guest and payment info
5. **Address** - Physical address structure
6. **Coordinates** - Geographic lat/long
7. **ContactInfo** - Phone, email, website
8. **GuestDetails** - Primary and additional guests
9. **Guest** - Individual guest information
10. **PaymentDetails** - Payment method and status

### Tools to Implement (5)
1. **list_hotels** - Search hotels by location, dates, filters (star rating, price, amenities)
2. **get_hotel** - Get detailed hotel information by ID
3. **check_availability** - Check room availability for date range
4. **book_hotel** - Create hotel reservation
5. **list_bookings** - Get user's booking history

### Technical Requirements
- Follow mcp_core framework patterns
- Use Pydantic models with `get_id()` method
- Implement proper Enum types for status fields
- Use deterministic ID generation
- Include comprehensive tests

## Relevant Source Code

### Core Framework
- `mcp_core/src/mcp_core/tool.py` - Base Tool class
- `mcp_core/src/mcp_core/db/database.py` - InMemoryDatabase

### Reference Toolsets
- `mcp-tools-library/src/mcp_tools_library/zendesk/` - Reference implementation pattern
- `mcp-tools-library/src/mcp_tools_library/external_retail_toolset/` - Multiple toolset examples

### Specification
- `Hotel_Tool_spec.json` - Full tool specification with data models and functions

## Implementation Tasks

- [ ] Create directory structure: `mcp-tools-library/src/mcp_tools_library/hotel_reservation/`
- [ ] Implement `models.py` with all 10 Pydantic models
- [ ] Create `__init__.py` with model exports
- [ ] Create `initial_data/hotels.json` with sample hotels
- [ ] Create `initial_data/bookings.json` with sample bookings
- [ ] Create `initial_data/availability.json` with sample availability
- [ ] Implement `tools/list_hotels.py`
- [ ] Implement `tools/get_hotel.py`
- [ ] Implement `tools/check_availability.py`
- [ ] Implement `tools/book_hotel.py`
- [ ] Implement `tools/list_bookings.py`
- [ ] Create `tools/__init__.py` with tool exports
- [ ] Create test directory: `mcp-tools-library/tests/hotel_reservation/`
- [ ] Write tests for all tools
- [ ] Run tests and verify functionality

