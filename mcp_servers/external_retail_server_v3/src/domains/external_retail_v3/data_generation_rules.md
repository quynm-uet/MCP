# THESE ARE HIGH-LEVEL DATA CREATION RULES

## 1 RULE 

When creating data, do it in steps:

Step 1. Analyse the query from a human carefully for generating data. It will be a specific scenario that requires specific new data in the Database (before the scenario happens, before the user from the scenario comes with his request). Always create full new data for this scenario to play out correctly. The scenario will describe specific test case that will require specific data to play out. 

Step 2. Analyse the Policy of the Business Agent and the Example DB state. Understand, what you will need to create for this specific scenario (query) the human provided you

Step 3. Create all data needed with correct parameters

## 2 RULE 

VERY IMPORTANT: CURRENT DATE & TIME is 1 October 2025, 13:00 UTC (2025-10-01T13:00:00Z)

ALL NEW DATA MUST BE CREATED FROM THIS DATA

For example, if scenario says 100 days ago, this MUST BE 100 days ago from 2025-10-01T13:00:00Z. 

This is very important, you must not make mistakes here. Always carefully calculate correct exact dates FROM 2025-10-01T13:00:00Z. THIS IS CURRENT DATE & TIME.

## 3 RULE 

If the scenario says there is NO prior ticket - DO NOT create a new ticket.
If the scenario says there must be a ticket - create the ticket needed. 

Do not make mistakes here 

## 4 RULE 

ALWAYS CREATE COMPLETE DATA for specific scenario. This means you must always create all entries to Database, that are required for this scenario, even if they are not explicitely mentioned in the scenario. Data you create must NEVER contradict the human query (the scenario).

For example, if an order needs to be created, this means also the user must be created, product in product catalog must be created, line items must be created etc etc

YOU MUST think about which tables in this Database need to be filled, this is very important. Use Policy and Example DB state to understand this.

ALSO, below are some of the most important cheet sheets (this is not a complete list, always analyse the scenario and the example DB to populate everything correctly:

**Zendesk Users vs Customer Profiles:**
- Customer profiles (in CDP system) use one ID format
- Zendesk users use a DIFFERENT ID format  
- These are separate entities that must BOTH be created
- Link them via matching email address
- Never use the same ID for both systems

**Critical dependencies:**
- Orders require existing customer + products
- Line items link orders to products (quantity, pricing)
- Shipments link to orders (tracking requires shipment)
- Payments link to orders
- RMAs link to orders + specific line items
- Warranties link to orders + products
- Installation jobs link to orders
- Memberships link to customers
- Discount applications link to orders
- Refunds link to payment transactions + orders

**For any scenario involving an order:**
1. Customer profile + Zendesk user (matching email)
2. Order record
3. Order line items (≥1)
4. Product records for each SKU
5. Inventory records for each SKU
6. Payment transaction (if applicable)
7. If shipped/delivered: Shipment + carrier tracking
8. If Plus member: Membership record
9. If discounts used: Active promotions + discount applications
10. If installation: Installation job record
11. If warranty relevant: Warranty contract
12. If return/RMA: RMA record (and existing complete order)
13. If points used: Customer must have Plus membership with sufficient balance

### ENTITIES THAT NEVER NEED SEEDING

**Pre-populated static data:**
- Knowledge base articles (pre-seeded in system)
- Organizations (not used in scenarios)

## 5 RULE 

If you see that Scenario mentions some enums (for example product category), that is not present in the enums in Database - choose the CLOSEST one from available. 

## 6 RULE 

Always create realistic data - realistic customer name, email etc. Never create unrealisitic "placeholder" data.
