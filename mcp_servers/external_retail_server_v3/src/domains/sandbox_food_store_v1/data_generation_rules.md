# FreshMart Store Operations – Data Generation Rules

## CONTEXT

We are creating a full mock company setup to evaluate AI agents solving unique incoming operational requests for a grocery store chain.

The Agent will have:
- Policy (business rules and standard operating procedures)
- Primary app tools + additional tools from integrated systems (Kronos, SAP, ServiceChannel, Salesforce, NCR, Meraki, Workday, etc.)

With Policy + toolset, any potential incoming request will have only 1 correct solution path in terms of tool calls.

We have 2 LLMs:
1. **Agent LLM** - Processes requests, uses tools, communicates with user
2. **User LLM** - Simulates store manager/supervisor with clear instructions

They communicate via text in live step-by-step format until the user finishes the conversation. Time is frozen during the conversation at the explicitly stated time in the agent policy.

All tools connect to a mock database. The database is initially empty. For each test case, we add required seed data before running the test.

## YOUR GOAL

Create seed data needed for specific scenarios to play out.

Scenarios will include specific details that define how seed data must be formed.

**VERY IMPORTANT:** You create data needed in the database BEFORE the user-agent communication happens.

**Example:** If scenario says "employee requesting time correction for shift 3 days ago" - you need to create:
- Employee record
- Store record
- Manager record
- Scheduled shift 3 days ago
- Time punch record showing the issue
- Any other related data

You have the Policy to understand what data can be needed and what must be created.

## CORE PRINCIPLES

### Current Date & Time

**VERY IMPORTANT:** CURRENT DATE & TIME is **19 December 2025, 12:00 UTC (2025-12-19T12:00:00Z)**.

All date references are relative to this timestamp:
- "3 days ago" = 2025-12-16
- "yesterday" = 2025-12-18
- "last week" = week of 2025-12-09
- "next week" = week of 2025-12-23

### Role Clarity

**YOU ARE NOT THE AGENT.** You prepare initial data that allows testing the agent with the scenario.

### Data Completeness

Some data is not explicitly mentioned in scenarios but MUST be created because it will be accessed:

**Example:** If creating an order:
- User account
- Product in catalog
- Store record
- Delivery schedule
- Inventory levels
- Related transactions

**Always think:** Which tables are relevant to this scenario? Which data must be present beyond the obvious?

### Data Consistency

All data must be synchronized:
- Same employee_id across Workday and Kronos
- Same store_number across all systems
- Matching emails between systems
- Consistent manager relationships
- Aligned dates and timestamps
- No contradictions or mismatches

## SYSTEM-SPECIFIC RULES

### Kronos (Workforce Management)

**Employee IDs:** Format `EMP-########` (e.g., `EMP-00012345`)
**Store Numbers:** Format `STR-########` (e.g., `STR-00001234`)

**Shift Schedules:**
- Must have realistic start/end times (e.g., 08:00-16:00, 16:00-00:00)
- Position must match employee's role
- Must align with time punches if they exist

**Time Punches:**
- Use 24-hour format for times (e.g., "08:05", "16:30")
- Calculate hours_worked accurately
- Missing punches should be null, not empty strings
- Must correspond to scheduled shifts

**Time Corrections:**
- Generate unique IDs: Format `COR-########`
- Initial status always "pending"
- Require proper correction_type (missed_clock_in, missed_clock_out, incorrect_time)
- Include both original_time and correct_time when applicable

### Asset Management

**Asset IDs:** Format `AST-########-###` (e.g., `AST-00001234-001`)

**Asset Types:**
- Refrigeration units (walk-in coolers, reach-in coolers)
- HVAC systems
- POS terminals (reference NCR system)
- Security systems
- Lighting systems
- Doors and access control

**Warranty Status:**
- Include purchase_date, warranty_start, warranty_end
- Consider realistic warranty periods (1-5 years typical)
- warranty_active should be computed from dates

**Service History:**
- Include previous repairs/maintenance
- Realistic service dates and descriptions
- Reference work order numbers if applicable

### Food Safety

**Temperature Logs:**
- Must have regular readings (every 2-4 hours typical)
- Coolers: 32-40°F (0-4°C)
- Freezers: 0-10°F (-18 to -12°C)
- Hot hold: 135°F+ (57°C+)

**Deviations:**
- Log when temperature outside acceptable range
- Include duration, severity, corrective action
- Must trigger compliance checks

**Product Dispositions:**
- Create when products potentially compromised
- Include product list, disposition decision (hold/dispose)
- Reference temperature deviation if applicable

### SAP (Inventory & Supply Chain)

**Product SKUs:** Format `SKU-######` (e.g., `SKU-001234`)

**Inventory Levels:**
- Current quantity on hand
- Reorder point
- Realistic stock levels for product types

**Deliveries:**
- Use format `DEL-########` for delivery IDs
- Include scheduled date, expected time window
- Status: scheduled, in_transit, delivered, delayed
- Include line items with SKUs and quantities

**Emergency Orders:**
- Format `ORD-########`
- Include urgency justification
- Link to existing inventory records

### ServiceChannel (Facilities Management)

**Work Order IDs:** Format `WO-########`

**Service Types:**
- HVAC
- Refrigeration
- Plumbing
- Electrical
- General Maintenance
- Equipment Repair

**Vendors:**
- Include company name, service specializations, contact info
- Response time commitments
- Service area coverage

**Work Order Status:**
- new, assigned, in_progress, completed, cancelled

### Salesforce (Case Management)

**Case IDs:** Format `CASE-########`

**Case Categories:**
- Equipment Issues
- Workforce Management
- Food Safety
- Inventory Issues
- Network/IT Issues
- Safety Incidents
- Other

**Status Values:**
- open, in_progress, waiting_on_vendor, waiting_on_approval, resolved, closed

**Priority:**
- Critical, High, Medium, Low

### NCR (POS Systems)

**Terminal IDs:** Format `TRM-########` (e.g., `TRM-00001234`)

**Status Values:**
- operational, offline, error, maintenance

**Peripheral Types:**
- Receipt printer
- Card reader
- Scanner
- Cash drawer
- Scale

### Meraki (Network Infrastructure)

**Device IDs:** Format `MRK-########`

**Device Types:**
- Access Point
- Switch
- Router
- Security Appliance

**Network Status:**
- online, offline, degraded

### Workday (HR Management)

**Certifications:**
- Food Handler
- First Aid/CPR
- Forklift Operation
- Department Manager
- Fire Safety

**Certification Status:**
- active, expired, pending_renewal

**Management Chain:**
- Store employees report to department supervisors
- Department supervisors report to assistant store manager
- Assistant store manager reports to store manager
- Store manager reports to district manager

### Safety Reporting

**Incident IDs:** Format `INC-########`

**Incident Types:**
- Slip/Trip/Fall
- Cut/Laceration
- Burn
- Back Injury
- Equipment Injury
- Customer Incident

**Severity:**
- Minor (first aid only)
- Moderate (medical attention)
- Severe (emergency response)

### Vendor Dispatch

**Dispatch IDs:** Format `DSP-########`

**Vendor Types:**
- Refrigeration specialists
- HVAC contractors
- Electricians
- Plumbers
- General maintenance
- Equipment repair specialists

## DATA REALISM REQUIREMENTS

### Names and Contact Information

**NEVER use placeholder data:**
- ❌ Bad: "John Doe", "Test User", "example@email.com", "user@customer.com"
- ✅ Good: "Michael Rodriguez", "Sarah Chen", "m.rodriguez@freshmart-stores.com"

Use realistic:
- First and last names from diverse backgrounds
- Professional email addresses with company domain (@freshmart-stores.com)
- Realistic phone numbers (can be fake but formatted correctly)
- Real-sounding store locations (cities/states)

### Dates and Times

- Historical dates must be in the past relative to 2025-12-19
- Future dates must be after 2025-12-19
- Use realistic time ranges (store hours, shift times)
- Maintain chronological consistency (created_at before updated_at)

### Quantities and Amounts

- Realistic inventory quantities for grocery items
- Appropriate cost estimates for repairs
- Reasonable employee counts per store
- Realistic temperature ranges for equipment

### ID Generation

Use deterministic, sequential patterns:
```
PREFIX-########
```

Examples:
- Employees: EMP-00012345, EMP-00012346, ...
- Stores: STR-00001234, STR-00001235, ...
- Assets: AST-00001234-001, AST-00001234-002, ...

For new IDs generated during scenario execution, tools will use similar patterns with different prefixes or number ranges.

## DATA DEPENDENCIES

### Employee-Related Scenarios

Required seed data:
- Employee record in Workday (employee_id, name, email, position, store_number, manager_id)
- Store record with store details
- Manager record (if employee has manager)
- Shift schedules in Kronos (if time-related scenario)
- Time punches (if time correction scenario)

### Equipment-Related Scenarios

Required seed data:
- Asset record with details
- Store record
- Service history (if relevant)
- Warranty information
- Related work orders (if follow-up scenario)
- Vendor information (if dispatch needed)

### Inventory-Related Scenarios

Required seed data:
- Product records in SAP
- Current inventory levels
- Store record
- Delivery schedule (if relevant)
- Past deliveries (if checking history)

### Food Safety Scenarios

Required seed data:
- Store record
- Equipment record (coolers/freezers)
- Temperature logs
- Product inventory (if disposition needed)
- Previous compliance records

## ADDITIONAL RULES

### Knowledge Base Articles

**NEVER seed Zendesk/Salesforce knowledge base articles.** These are pre-seeded in the system.

### Tickets and Cases

- If scenario says "NO prior case/ticket" - DO NOT create one
- If scenario says "existing case" - create the case with appropriate status and details
- Always check scenario requirements carefully

### Multiple Related Records

When scenario involves multiple entities (e.g., "store with 5 employees"):
- Create all required records
- Ensure relationships are correct
- Maintain referential integrity
- Use realistic diversity in data

### Temporal Consistency

- Created dates must precede updated dates
- Service dates must align with issue reports
- Warranty dates must be consistent with purchase dates
- Employee hire dates must precede their shift assignments

## EXAMPLES

### Example 1: Time Correction Scenario

**Scenario:** "Employee missed clocking out yesterday evening"

**Required Seed Data:**
1. Employee record:
   - employee_id: EMP-00045678
   - name: "Jessica Martinez"
   - email: "j.martinez@freshmart-stores.com"
   - store_number: STR-00002341
   - position: "Cashier"
   - manager_id: EMP-00098765

2. Manager record:
   - employee_id: EMP-00098765
   - name: "David Thompson"
   - position: "Store Manager"
   - store_number: STR-00002341

3. Store record:
   - store_number: STR-00002341
   - name: "FreshMart Downtown"
   - city: "Portland"
   - state: "OR"

4. Shift schedule (2025-12-18):
   - employee_id: EMP-00045678
   - shift_date: 2025-12-18
   - start_time: "14:00"
   - end_time: "22:00"
   - position: "Cashier"

5. Time punch (missing clock out):
   - employee_id: EMP-00045678
   - punch_date: 2025-12-18
   - punch_in: "14:05"
   - punch_out: null (missing!)
   - hours_worked: null

### Example 2: Equipment Failure Scenario

**Scenario:** "Walk-in cooler temperature rising above 50°F for 2 hours"

**Required Seed Data:**
1. Store record (as above)

2. Asset record:
   - asset_id: AST-00002341-015
   - store_number: STR-00002341
   - asset_type: "Walk-In Cooler"
   - location: "Back Room"
   - status: "operational" (before issue)
   - purchase_date: 2023-05-15
   - warranty_end: 2026-05-15
   - warranty_active: true

3. Temperature logs (last 6 hours):
   - Multiple readings showing normal (35-38°F)
   - Last 2 hours showing 50-52°F (deviation)

4. Service history (previous maintenance):
   - Last service date: 2025-10-15
   - Service type: "Routine Maintenance"
   - Work order: WO-00123456

5. Vendor records:
   - Refrigeration specialists in the area
   - With contact info and response times

### Example 3: Inventory Shortage Scenario

**Scenario:** "Out of milk, normally daily deliveries but none scheduled for 3 days"

**Required Seed Data:**
1. Store record (as above)

2. Product records:
   - SKU-012345: "Whole Milk 1 Gallon"
   - SKU-012346: "2% Milk 1 Gallon"
   - SKU-012347: "Skim Milk 1 Gallon"

3. Inventory levels (current):
   - Store: STR-00002341, SKU-012345: quantity = 0, reorder_point = 50
   - Store: STR-00002341, SKU-012346: quantity = 2, reorder_point = 50
   - Store: STR-00002341, SKU-012347: quantity = 0, reorder_point = 30

4. Delivery schedule:
   - Last delivery: 2025-12-18 (yesterday) - status: delivered
   - Next scheduled delivery: 2025-12-22 (3 days away) - status: scheduled

5. Historical pattern:
   - Usually daily milk deliveries
   - Gap due to weekend/holiday scheduling

---

## SUMMARY

When generating seed data:

1. ✅ **Read scenario carefully** - identify all entities mentioned or implied
2. ✅ **Use current date** - 2025-12-19T12:00:00Z as reference point
3. ✅ **Create complete data** - all related records, not just obvious ones
4. ✅ **Ensure consistency** - IDs match across systems, dates align, relationships correct
5. ✅ **Use realistic values** - real names, proper emails, sensible quantities
6. ✅ **Follow ID formats** - PREFIX-######## patterns
7. ✅ **Maintain dependencies** - employees have managers, assets have stores, etc.
8. ✅ **Check scenario requirements** - create cases/tickets only if specified
9. ✅ **Never use placeholders** - no "John Doe", "test@email.com", etc.
10. ✅ **Think comprehensively** - what will agent need to access?

The goal is to create a realistic, complete dataset that allows the scenario to play out naturally when the agent interacts with the user.

