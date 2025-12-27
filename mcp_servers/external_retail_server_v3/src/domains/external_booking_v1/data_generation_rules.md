# External Booking System - Data Generation Rules

## General Principles
- Generate realistic booking and customer data
- Use deterministic ID generation for consistency
- Maintain referential integrity between related entities
- Follow realistic business patterns and relationships

## ID Generation Patterns

### Booking IDs
- Format: `BK-YYYYMMDD-NNNN` (e.g., `BK-20240115-0001`)
- Use sequential numbering within date
- Ensure uniqueness across all bookings

### Customer IDs
- Format: `CUST-NNNNNN` (e.g., `CUST-000001`)
- Use zero-padded 6-digit numbers
- Maintain consistency across systems

### Corporate Account IDs
- Format: `CORP-NNNNNN` (e.g., `CORP-000001`)
- Use zero-padded 6-digit numbers
- Link to multiple customer IDs

### Hotel Partner IDs
- Format: `HTL-NNNNNN` (e.g., `HTL-000001`)
- Use zero-padded 6-digit numbers
- Include property details and location

### Transaction IDs
- Format: `TXN-YYYYMMDD-NNNN` (e.g., `TXN-20240115-0001`)
- Sequential per day
- Link to booking and payment records

### Support Ticket IDs
- Format: `TKT-NNNNNN` (e.g., `TKT-000001`)
- Use zero-padded 6-digit numbers
- Link to customer and booking IDs

## Data Relationships

### Customer-Booking Relationship
- Each booking must have a valid customer
- Customers can have multiple bookings
- Track booking history and patterns

### Booking-Payment Relationship
- Each booking requires at least one payment
- Payments link to transaction records
- Support partial payments and refunds

### Corporate-Customer Relationship
- Corporate accounts link to multiple customers
- Track department and cost center allocations
- Enforce corporate travel policies

### Booking-Hotel Relationship
- Each booking links to a hotel partner
- Validate room availability
- Track inventory and occupancy

## Realistic Data Patterns

### Booking Dates
- Check-in dates should be in the future or recent past
- Check-out dates must be after check-in dates
- Typical stays: 1-7 nights for business, 3-14 for leisure

### Pricing
- Room rates: $50-$500 per night depending on hotel category
- Apply seasonal variations and demand pricing
- Include taxes and fees in total amount

### Customer Behavior
- Repeat customers should have consistent preferences
- Business travelers book shorter stays
- Leisure travelers book longer stays and weekends

### Payment Patterns
- Most bookings paid by credit card
- Corporate bookings often invoiced
- Include realistic payment processing times

### Support Tickets
- Link tickets to actual bookings and customers
- Common issues: changes, cancellations, billing questions
- Include resolution times and status updates

## Temporal Consistency
- Creation dates should precede modification dates
- Payment dates should align with booking creation
- Check-in dates should be realistic relative to booking date
- Support tickets should be created around booking lifecycle events

## Volume Guidelines
- Generate diverse mix of booking types
- Include various hotel categories and locations
- Mix individual and corporate bookings
- Vary booking statuses (confirmed, cancelled, completed)
- Include range of payment methods

