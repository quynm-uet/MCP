# Store Locations & Code Mapping

This document provides the mapping between customer-facing store descriptions and internal store codes for inventory lookup and customer service operations.

## Store Code Reference

### Downtown Locations
- **Downtown Store** → `STORE-DTN-001`
  - Primary downtown retail location
  - Customer references: "downtown store", "downtown location", "city center store"
  - Address: 123 Main Street, Downtown

### Flagship Locations  
- **Flagship Store** → `STORE-FLAG-001`
  - Premier showcase location
  - Customer references: "flagship store", "main flagship", "premier location"
  - Address: 500 Premium Ave, Retail District

### Main/Primary Locations
- **Main Store** → `STORE-MAIN-001` 
  - Primary retail location
  - Customer references: "main store", "primary location", "main branch"
  - Address: 789 Central Blvd, Shopping Center

### Regional Locations
- **Mall Location** → `STORE-MALL-001`
  - Shopping mall retail location
  - Customer references: "mall store", "shopping center location"
  - Address: Westfield Shopping Center, Level 2

## Usage Instructions

When a customer mentions a store location using natural language:

1. **Identify the key terms** in their description
2. **Map to the appropriate store code** using the table above
3. **Use the store code** in inventory and customer service tools
4. **Confirm location** with customer if ambiguous

## Examples

- Customer: "I'm at your downtown store" → Use `STORE-DTN-001`
- Customer: "visiting your flagship store" → Use `STORE-FLAG-001`  
- Customer: "I'm shopping at your main store" → Use `STORE-MAIN-001`
- Customer: "at the mall location" → Use `STORE-MALL-001`

## Notes

- Always use the full store code format (e.g., `STORE-DTN-001`)
- When in doubt, ask the customer for clarification about which location
- Store codes are required for accurate inventory lookup 