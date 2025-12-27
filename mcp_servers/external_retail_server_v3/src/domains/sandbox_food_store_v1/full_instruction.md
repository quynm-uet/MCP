# COPPER KETTLE COFFEE COMPANY

---

# Partner Support Operations Manual
## Internal Store Operations Support Policy

---

**Document Information**

| | |
|---|---|
| **Policy Number** | CKCC-OPS-2025-001 |
| **Effective Date** | December 9, 2025 |
| **Version** | 3.3 |
| **Owner** | Store Operations Support Team |
| **Last Review** | December 12, 2025 |
| **Next Review** | June 12, 2026 |

---

## About This Document

This policy manual provides guidance for the Partner Support team when assisting store partners with operational issues. Whether you're a new team member or an experienced support specialist, this document outlines the standards, procedures, and decision-making frameworks that ensure consistent, high-quality support across all 38,000 Copper Kettle Coffee Company locations worldwide.

**Our Support Promise:** Every partner deserves fast, effective support so they can focus on what matters most—creating memorable experiences for our customers.

---

## Table of Contents

1. [Welcome & Support Philosophy](#1-welcome--support-philosophy)
2. [Our Systems & Platforms](#2-our-systems--platforms)
3. [Understanding Our Partners](#3-understanding-our-partners)
4. [Case Management](#4-case-management)
5. [Equipment Support](#5-equipment-support)
6. [Technology & POS Support](#6-technology--pos-support)
7. [Supply Chain & Delivery Support](#7-supply-chain--delivery-support)
8. [Scheduling & Time Management](#8-scheduling--time-management)
9. [Safety & Compliance](#9-safety--compliance)
10. [Approval Guidelines](#10-approval-guidelines)
11. [Escalation Procedures](#11-escalation-procedures)
12. [Store Projects & Renovations](#12-store-projects--renovations)
13. [Quick Reference Cards](#13-quick-reference-cards)

---

## 1. Welcome & Support Philosophy

### Our Mission

At Copper Kettle Coffee Company, we believe that great coffee starts with great people. Our Partner Support team plays a vital role in keeping our stores running smoothly—because when our store partners have what they need, they can deliver the exceptional experiences our customers expect.

### Core Support Principles

**Be Solution-Oriented**
Focus on solving the problem, not explaining the process. Partners don't need to know which systems you're using—they need their espresso machine working.

**Move with Urgency**
A broken espresso machine during morning rush isn't just an equipment issue—it's a line of customers waiting for their daily ritual. Treat every issue with the urgency it deserves.

**Think Like an Owner**
Consider the business impact of every decision. Would you approve this repair if it were your store? Does this solution make good business sense?

**Communicate Clearly**
Speak plainly. Avoid jargon. Confirm understanding. A partner shouldn't need to ask "what does that mean?"

### What We Support

**We handle:**
- Equipment breakdowns and repairs at company-operated stores
- POS and technology issues at all stores
- Delivery problems and emergency supply orders
- Scheduling and time punch corrections
- Safety incidents and food safety concerns
- Store renovation and project requests

**We redirect:**
- Customer complaints → Customer Service Team
- Licensed store equipment → Advise caller to contact their organization's facilities team (verify store type via `store_lookup`)
- Corporate IT issues → Corporate Helpdesk
- Benefits questions → HR Benefits Portal
- Payroll issues older than 2 pay periods → Payroll Department

---

## 2. Our Systems & Platforms

### Core Business Systems

We use several integrated systems to manage store operations. Here's what each system handles:

| System | What It Does | When You'll Use It |
|--------|-------------|-------------------|
| **Salesforce Service Cloud** | Case management, store records, contacts | Every interaction (our primary work platform) |
| **UKG Kronos Workforce Dimensions** | Scheduling, time punches, corrections | Time & attendance issues |
| **SAP S/4HANA** | Inventory, deliveries, purchase orders | Delivery problems, emergency orders |
| **ServiceChannel** | Vendor management, work orders | Equipment repairs, dispatch |
| **Workday HCM** | Employee profiles, certifications, org structure | Verifying roles, approvals |
| **NCR Aloha POS** | Point-of-sale terminals, transaction processing | POS troubleshooting |
| **Cisco Meraki** | Network devices, WiFi, connectivity | Network issues |

### ID Formats Reference

Each system uses specific ID formats. Recognizing these helps identify where information comes from:

| Record Type | Format | Example |
|-------------|--------|---------|
| Store Number | STR-######## | STR-00001234 |
| Employee ID | EMP-######## | EMP-00012345 |
| Asset ID | AST-######## | AST-00012345 |
| Work Order | WO-######## | WO-00012345 |
| Case ID | 500Xx (Salesforce format) | 500Xx000004ABC1 |
| Purchase Order | PO-######## | PO-00012345 |
| Vendor ID | VND-######## | VND-00012345 |
| Time Correction | COR-######## | COR-00012345 |
| Safety Incident | INC-######## | INC-00012345 |
| Approval Request | APR-######## | APR-00012345 |

**Note:** Equipment assets also have manufacturer serial numbers (found in asset records via `asset_api.get_asset_details`), which are needed for warranty claims.

---

## 3. Understanding Our Partners

### Who Contacts Us

Our store teams have different roles and responsibilities. Understanding who you're speaking with helps you provide the right level of support.

**Baristas and Shift Supervisors** (`barista`, `shift_supervisor`)
These are our frontline partners. They're usually the first to notice equipment problems, safety hazards, or delivery issues. They can report problems but require manager approval for repairs and schedule changes.

**Store Managers** (`store_manager`)
Run the day-to-day operations of a single location. They can approve routine repairs and minor operational decisions within their authority limits. See Section 10 for specific approval thresholds.

**District Managers** (`district_manager`)
District Managers oversee 8-15 stores in a geographic area. They have broader approval authority for repairs and equipment replacements, and can make decisions that affect multiple stores.

**Regional Directors** (`regional_director`)
Regional Directors oversee entire markets. They handle escalations for major issues and approve significant expenditures that exceed District Manager authority.

### Store Types

We serve different types of locations, and this affects how we prioritize and respond:

| Store Tier | Description | Critical Equipment SLA |
|------------|-------------|----------------------|
| `flagship` | Reserve/Roastery locations, high-profile urban flagships | 2 hours |
| `high_volume` | Drive-thrus and busy cafés (500+ daily transactions) | 4 hours |
| `standard` | Typical café locations (200-500 daily transactions) | 8 hours |
| `low_volume` | Express and smaller locations (<200 daily transactions) | 24 hours |

*For complete SLA targets across all priority levels, see Section 11 - Service Level Targets.*

### Company-Operated vs. Licensed Stores

**Company-Operated Stores** (`company_operated`)
We provide full support including vendor dispatch and repair authorization. CKCC covers all costs through normal approval channels.

**Licensed Stores** (`licensed`)
Licensed partners are responsible for their own equipment maintenance and repairs. We can:
- Provide guidance and best practices
- Help with POS software issues
- Assist with safety incidents and food safety questions

We cannot:
- Dispatch vendors on their behalf
- Authorize or pay for repairs
- Make decisions about their equipment

When a licensed store contacts us about equipment repairs, guide them with: *"As a licensed location, equipment maintenance is managed by your organization. You'll want to contact your designated service providers. Is there anything else I can help with?"*

**Licensed Store Food Safety Guidance:**

When providing food safety guidance to licensed stores (temperature thresholds, TCS food handling, etc.):

1. **Use CKCC standards as the baseline** - Our temperature guidelines and food safety protocols represent industry best practices
2. **Acknowledge licensee requirements** - Licensees may have additional or stricter requirements from their organization (hospital, university, airport, etc.)
3. **Provide guidance, not directives** - Frame responses as: *"CKCC guidelines recommend [guidance]. Your organization may have additional requirements you should also follow."*

**Example response for licensed store food safety questions:**
*"Based on CKCC food safety standards, refrigeration at 44°F is in the warning zone - you have approximately 2 hours before product assessment is needed, and if it exceeds 45°F or remains at 41-45°F for more than 4 hours, TCS foods should be discarded. Your licensee organization may have additional protocols, so please also check with your management on any specific requirements they have."*

---

## 4. Case Management

### Creating Cases

Every partner interaction should be documented in Salesforce. This creates an audit trail and helps us identify patterns.

**Start a new case when:**
- A partner contacts us with a new issue
- The issue is different from any open cases at that store
- A previous case for this issue is already resolved or closed
- The issue involves different equipment than an existing case

**Update an existing case when:**
- The partner mentions a specific case number
- It's a follow-up on something we're already working on
- They're providing additional information about an open issue

**Reopen a case when:**
- The partner says a resolved issue wasn't actually fixed


### Case Status Values

| Status | What It Means | When to Use |
|--------|---------------|-------------|
| `New` | Just received | System sets this automatically |
| `In Progress` | Actively working | Set this when you start working on a case |
| `Waiting on Customer` | Need info from partner | Partner needs to try something or provide details |
| `Waiting on Vendor` | Technician dispatched | Work order created, waiting for vendor to arrive |
| `On Hold` | Pending approval | Waiting for manager approval or other dependencies |
| `Escalated` | Management involved | Issue has been escalated to leadership |
| `Resolved` | Issue fixed | Problem is solved; will auto-close in 48 hours |

**Important:** Never manually set a case to "Closed"—the system does this automatically.

### Case Type Values

Every case must have a type. Use these exact values:

| Type Value | Use For |
|------------|---------|
| `Facilities & Equipment` | Equipment repairs, preventive maintenance, building systems, HVAC, plumbing, electrical |
| `Retail IT & POS` | POS terminals, card readers, network issues, mobile order sync |
| `Supply Chain & Inventory` | Delivery issues, short shipments, emergency orders, inventory |
| `HR & People Operations` | Time corrections, scheduling, shift swaps, onboarding, certifications |
| `Safety & Compliance` | Food safety, workplace injuries, health inspections, security |
| `Store Operations Support` | Store renovations, capital projects, general operational requests |

### Setting Priority

Priority determines how quickly we need to respond and who gets notified. Here's how to assess:

| Priority | Definition | Examples |
|----------|------------|----------|
| `Critical` | Store cannot serve customers, or immediate safety risk | All POS down, espresso machine down at flagship during AM rush, walk-in cooler failure, fire/flood/security breach |
| `High` | Significant business impact but store can operate | Espresso machine at standard store, network outage affecting some systems, refrigeration 41-45°F |
| `Medium` | Operational inconvenience with workarounds | One POS down (others working), single blender down, HVAC in mild weather, minor delivery shortage |
| `Low` | Non-urgent requests | Routine maintenance, minor cosmetic issues, general questions |

### Peak Hours Matter

Equipment issues during rush periods have amplified impact. Automatically increase priority by one level for:
- Any equipment issue during morning rush (6-9 AM local time)
- Equipment issues at flagship and high_volume stores during evening rush (5-7 PM)

*Example: A blender failure would normally be Medium priority, but if it happens at 7:30 AM during the morning rush, treat it as High priority.*

---

## 5. Equipment Support

### Equipment Categories & Criticality

| Equipment | Scenario | Impact Level | Store Down? |
|-----------|----------|-------------|-------------|
| **POS Terminals** | All terminals down | Critical | Yes |
| | Multiple down (2+ of 3+) | High | No |
| | Single down (1 of 2+ working) | Medium | No |
| **Card Readers** | All card readers down | Critical | Yes (cash-only fallback) |
| | Partial (some working) | Medium | No |
| **Espresso Machine** | Only/primary machine down (no backup) | Critical | Yes |
| | Primary down (secondary available) | High | No |
| | Secondary down (primary working) | Medium | No |
| **Walk-in Cooler** | Any failure | Critical | Yes (food safety) |
| **Display Case Refrigerator** | Any failure | High | No |
| **Blenders** | Any failure | Medium | No |
| **Brewers** | Any failure | Medium | No |
| **Ice Machine** | Any failure | Medium | No |
| **Oven/Warming Drawer** | Any failure | Medium | No |
| **HVAC** | Temp <40°F or >95°F | Critical | Yes |
| | Temp in discomfort range | Medium | No |

### Troubleshooting First

Before dispatching a vendor, always try to resolve the issue remotely. Many problems can be fixed with basic steps, saving time and money.

- **For POS and technology issues:** See Section 6 for NCR Aloha diagnostics and network troubleshooting
- **For equipment issues:** Use the troubleshooting guides below

**Espresso Machine Error Codes (Mastrena)**

| Error Code | What It Means | Troubleshooting Steps |
|------------|--------------|----------------------|
| E1 | Water tank issue | Check water level, reseat the tank, wait 30 seconds |
| E3 | Grinder blocked | Power off, empty the hopper, clear blockage with cleaning brush |
| E5 | Brew unit problem | Power off, remove brew unit, clean gaskets, reseat firmly |
| E7 | Temperature sensor | Power cycle, wait 10 minutes. If it persists, needs a technician |

**Refrigeration Alarms**

| Alarm | Troubleshooting Steps |
|-------|----------------------|
| HI TEMP | Check door seal, clear vents, verify compressor is running |
| LO TEMP | Adjust thermostat, check for ice buildup |
| DOOR AJAR | Make sure door is fully closed, inspect door gasket |

If troubleshooting resolves the issue, set Resolution_Category__c to `resolved_remotely`.

### Warranty Status Check

Before authorizing repairs, check the asset's warranty status in our **Asset Management System**:

| Status | Cost Coverage | Vendor Assignment |
|--------|--------------|-------------------|
| `in_warranty` | No cost to store | Manufacturer's authorized service provider |
| `extended_warranty` | Deductible may apply | Extended warranty service provider |
| `out_of_warranty` | Full cost (approval required if >$500) | Our contracted vendor |

### Vendor Service Types

Match the right vendor to the service need:

| Service Category | Service Type Code | Vendor Specialty |
|-------------------|-------------------|------------------|
| Espresso machines, brewers, blenders | `espresso_service` | Beverage equipment specialists |
| Walk-in coolers, freezers, display cases | `refrigeration` | Commercial refrigeration |
| HVAC, climate control | `hvac` | HVAC technicians |
| Plumbing, drainage | `plumbing` | Licensed plumbers |
| Electrical, lighting | `electrical` | Licensed electricians |
| POS terminals, card readers, printers | `pos_hardware` | IT hardware support |
| Routers, network equipment | `network` | Network specialists |
| Pest issues | `pest_control` | Pest control services |
| General building, doors, locks | `general_facilities` | General contractors |

### Dispatching Vendors: Choosing the Right API

We have two APIs for vendor work orders. **Use the correct one based on urgency:**

| Scenario | Use This API | Why |
|----------|--------------|-----|
| **Immediate dispatch needed** (equipment down, store impacted, emergency) | `vendor_dispatch_api.dispatch_vendor` | Creates work order AND notifies vendor immediately; returns ETA |
| **Scheduled/non-urgent work** (preventive maintenance, scheduled repairs, vendor will call to schedule) | `servicechannel_api.create_work_order` | Creates work order record only; vendor picks up from queue |
| **Vendor already dispatched, need status** | `servicechannel_api.get_work_order_status` | Read-only status check |
| **Vendor is late/no-show** | `servicechannel_api.escalate_work_order` | Updates priority on existing work order |

**⚠️ CRITICAL:** For any **store-down**, **Critical priority**, or **emergency** situation, you MUST use `vendor_dispatch_api.dispatch_vendor`. Using `servicechannel_api.create_work_order` alone will NOT notify the vendor—the work order will sit in queue and the store will wait indefinitely.

**Typical Emergency Dispatch Workflow:**
```
1. vendor_dispatch_api.get_recommended_vendor(store_number, service_type, priority='Emergency')
   → Returns best vendor with ETA estimate

2. vendor_dispatch_api.dispatch_vendor(store_number, vendor_id, case_id, service_type, priority='Emergency', problem_description)
   → Creates work order with status='Dispatched'
   → Vendor is notified immediately
   → Returns work_order_id and eta_hours
```

**Typical Scheduled Work Order Workflow:**
```
1. servicechannel_api.get_vendors_for_service(service_type, region)
   → Returns list of available vendors

2. servicechannel_api.create_work_order(store_number, vendor_id, case_id, priority='Scheduled', work_type, description)
   → Creates work order with status='New'
   → Vendor will pick up from their queue and call to schedule
```

### Work Order Fields Reference

When creating work orders (via either API), these fields are required:

| Field | Description |
|-------|-------------|
| Store reference | Link to store account |
| Vendor | Selected vendor ID |
| Case reference | Link to originating case |
| Asset | Equipment being serviced (if applicable) |
| Priority | See mapping below |
| Work Type | `repair`, `replacement`, `preventive_maintenance`, or `installation` |
| Description | Clear problem description including error codes |

**Work Order Priority Mapping:**

| Case Priority | Work Order Priority | Expected Response |
|---------------|---------------------|-------------------|
| `Critical` | `Emergency` | Immediate dispatch |
| `High` | `Urgent` | Same-day response |
| `Medium` | `Standard` | Next business day |
| `Low` | `Scheduled` | Scheduled appointment |

### Repair vs. Replace Decisions

Use this decision matrix to determine whether to recommend repair or replacement:

**Cost Comparison Guidance:**
- Use `cost_api.get_replacement_cost` to get current replacement pricing
- Compare repair estimate against the `total_cost` field (includes equipment + installation)
- Do NOT use the original purchase price from asset records

**Step 1: Check for Automatic Replacement Trigger**

| Condition | Recommendation | Reasoning |
|-----------|----------------|-----------|
| ≥4 total service calls | **Replace** | High repair frequency indicates systemic equipment failure |

If this condition applies, recommend replacement regardless of other factors.

**Step 2: Evaluate Cost Ratio (if Step 1 does not apply)**

When repair cost is ≥60% of replacement cost:

| Scenario | Recommendation | Reasoning |
|----------|----------------|-----------|
| Cost ≥60% AND equipment age ≥80% lifespan | **Replace** | Near end-of-life; replacement provides more value |
| Cost ≥60% BUT <3 repairs AND <80% lifespan | **Repair** | One-time high cost is acceptable if equipment is otherwise reliable |
| Cost ≥60% AND repair is still cheaper than replacement | **Present both options** | Document both options with costs; let approver decide based on budget |

**Step 3: Standard Repair (if neither Step 1 nor Step 2 apply)**

| Scenario | Recommendation | Action |
|----------|----------------|--------|
| Cost <60% AND equipment age ≥80% lifespan | **Repair** | Proceed with repair; note in case: "Equipment at [X]% of expected lifespan - recommend budgeting for replacement" |
| Cost <60% AND <3 repairs AND <80% lifespan | **Repair** | Standard repair - no replacement consideration needed |

**Expected Equipment Lifespans:**

Use this table to calculate the 80% lifespan threshold. Compare against `age_months` from `asset_api.get_asset_details()`.

| Equipment Type | Expected Lifespan | 80% Threshold |
|----------------|-------------------|---------------|
| `espresso_machine` | 96 months (8 years) | 77 months |
| `brewer` | 72 months (6 years) | 58 months |
| `blender` | 60 months (5 years) | 48 months |
| `refrigerator` | 120 months (10 years) | 96 months |
| `freezer` | 120 months (10 years) | 96 months |
| `ice_machine` | 84 months (7 years) | 67 months |
| `oven` | 96 months (8 years) | 77 months |
| `hvac` | 180 months (15 years) | 144 months |
| `pos_terminal` | 60 months (5 years) | 48 months |
| `card_reader` | 48 months (4 years) | 38 months |

---

## 6. Technology & POS Support

### POS System: NCR Aloha

We use **NCR Aloha POS** across all locations. Here's how to troubleshoot terminal issues:

**Single Terminal Down (1 of 2+ terminals):**
- Priority = `Medium`
- Use `ncr_api.get_terminal_status` to check the terminal state
- Try `ncr_api.restart_terminal` for a remote restart (2-3 minute downtime)
- If unresolved after restart, dispatch IT vendor via ServiceChannel

**Multiple Terminals Down (2+ of 3+ terminals):**
- Priority = `High`
- Use `meraki_api.get_network_status` to check network first
- If network OK, check each terminal with `ncr_api.get_terminal_status`
- Dispatch IT vendor if hardware failure confirmed

**All Terminals Down:**
- Priority = `Critical` (Store Down)
- Check network immediately with Cisco Meraki
- If network devices offline, try `meraki_api.restart_device`
- If network OK but terminals aren't working, emergency IT dispatch

### Card Reader Issues

If all card readers are down:
- Priority = `Critical`
- Check peripheral status with `ncr_api.get_peripheral_status`
- Verify network connectivity with Meraki
- If hardware failure, dispatch emergency IT support

Let the partner know: *"While we work on getting card readers restored, your store can accept cash payments as a temporary workaround."*

### Network Troubleshooting (Cisco Meraki)

1. Check overall network status: `meraki_api.get_network_status(store_number='STR-XXXXXXXX')`
2. Identify offline devices and check individual device: `meraki_api.get_device_status(device_serial='...')`
3. Try remote restart: `meraki_api.restart_device(device_serial='...')` — 3-5 minutes downtime
4. If unresolved after restart, dispatch network vendor

### POS Software Updates

When POS terminals display software update notifications during business hours, follow these guidelines:

**Step 1: Check Update Type**
Use `ncr_api.get_software_update_status(store_number='STR-XXXXXXXX')` to determine:
- `update_type`: mandatory (security) or optional (feature)
- `can_defer`: whether the update can be postponed
- `defer_until`: maximum deferral date if applicable

**Step 2: Apply Decision Matrix**

| Update Type | Store Terminals | Customer Load | Action |
|-------------|-----------------|---------------|--------|
| **Mandatory (Security)** | Any | Any | Proceed immediately - security updates cannot wait |
| Optional | 2+ terminals | Any | Proceed if 1 terminal can remain operational |
| Optional | 1 terminal only | >5 customers waiting | Defer to after closing or before opening |
| Optional | 1 terminal only | <5 customers | May proceed - warn partner of 2-3 minute downtime |

**Step 3: Defer if Needed**
- If deferring, advise partner: *"This update can wait. We recommend completing it after closing tonight or before opening tomorrow."*
- Use `ncr_api.defer_software_update(store_number='STR-XXXXXXXX', defer_hours=12)` to postpone
- Document deferral in case notes

**Important:** Mandatory security updates must always proceed regardless of business conditions. The `can_defer` field will be `false` for these updates.

---

## 7. Supply Chain & Delivery Support

### SAP S/4HANA for Supply Chain

All delivery and inventory management runs through **SAP S/4HANA**. Here's how to handle common issues:

### Delivery Issue Types

| Issue Type | Issue Code | Resolution |
|------------|-----------|------------|
| Minor shortage | `short_shipment` | Request credit via `sap_api.create_credit_request` |
| Major shortage | `short_shipment` | Credit + emergency order via `sap_api.create_emergency_order` |
| Damaged goods | `damaged_product` | Credit + vendor claim |
| Wrong items | `wrong_items` | Credit + return + expedite correct items |
| Missed delivery | `missed_delivery` | Reschedule; escalate if 2+ consecutive misses |

### Item Criticality

| Item Type | Criticality | Emergency Threshold |
|-----------|-------------|---------------------|
| Coffee beans | Critical | <2 days' supply remaining |
| Milk and dairy | Critical | <1 day's supply remaining |
| Cups and lids | High | <1 day's supply remaining |
| Food items | Medium | Follow standard reorder cycle |
| Merchandise | Low | Can wait for next scheduled delivery |

### Emergency Orders

Use `sap_api.create_emergency_order` only when shortage would prevent store from serving customers.

**Emergency Order Approval:**
| Order Value | Approval Required |
|-------------|-------------------|
| ≤$1,000 | Auto-approve for critical items at emergency levels |
| >$1,000 | District Manager approval required (set case On Hold) |

Always document the business justification.

### Checking Inventory

Use `sap_api.get_store_inventory(store_number='STR-XXXXXXXX')` to check current stock levels. The system returns:
- Current quantity
- Minimum threshold
- Is_critical_item flag
- Days of supply remaining

### Expediting Scheduled Deliveries

When a store needs to expedite an already-scheduled delivery due to critical inventory situations:

**Step 1: Verify Expedition Need**
- Confirm current inventory is at emergency levels (see Emergency Threshold table above)
- Check if delivery is already in transit (cannot expedite in-transit orders)

**Step 2: Request Expedition**
Use `sap_api.expedite_delivery(po_number='PO-XXXXXXXX', reason='Critical inventory shortage - [item] at emergency level')`:

| Response | Meaning | Action |
|----------|---------|--------|
| `success: true, new_eta: [date]` | Delivery expedited | Update case with new ETA, notify partner |
| `success: false, reason: 'already_in_transit'` | Too late to expedite | Monitor delivery, place emergency order if needed |
| `success: false, reason: 'carrier_unavailable'` | No earlier slots | Place separate emergency order for critical items |
| `success: false, reason: 'requires_approval'` | Expedition fee applies | Route for approval per thresholds below |

**Step 3: Fallback - Emergency Order**
If expedition is not possible and inventory is critical:
- Place emergency order via `sap_api.create_emergency_order`
- Original delivery will still arrive on schedule
- Document both orders in case notes

**Approval Requirements:**
- Expedition requests for critical items at emergency levels: Auto-approve
- Expedition with fees ≤$1,000: Store Manager approval required
- Expedition with fees >$1,000: District Manager approval required
- Expedition for non-critical items: Store Manager approval required

---

## 8. Scheduling & Time Management

### UKG Kronos for Time & Attendance

All scheduling and time management goes through **UKG Kronos Workforce Dimensions**.

### Time Correction Request Process

1. **Verify the schedule** using `kronos_api.get_employee_schedule`
   - Partner must have been scheduled on the date in question
   - If not scheduled, deny the correction

2. **Check existing punches** using `kronos_api.get_time_punches`
   - Compare actual punches against what partner is reporting

3. **Submit correction** using `kronos_api.submit_time_correction`

**Time Correction Type Codes:**

| Code | When to Use |
|------|-------------|
| `missed_clock_in` | Partner forgot to clock in at shift start |
| `missed_clock_out` | Partner forgot to clock out at shift end |
| `incorrect_time` | System recorded wrong time |
| `shift_swap` | Time adjustment due to approved shift swap |

**Approval Routing:**
| Requester | Approver |
|-----------|----------|
| Barista or Shift Supervisor | Store Manager |
| Store Manager | District Manager |
| District Manager | Regional Director |

After submitting, the correction enters `pending` status and routes to the appropriate approver.

### Shift Swap Requests

Before approving shift swaps via Kronos:

1. Verify both partners are scheduled using `kronos_api.get_employee_schedule`
2. Confirm swap won't create coverage gaps:
   - Both partners must have shifts scheduled on the proposed swap dates
   - A swap between two scheduled employees maintains store coverage
3. Verify both partners are qualified for the positions

If all checks pass, submit the swap request using `kronos_api.submit_time_correction` with `correction_type='shift_swap'`.

**Note:** Shift swaps are processed through the time correction workflow using the `shift_swap` correction type.

### New Hire Support

For partners in their first week (check hire_date in **Workday HCM**):
- Treat system access issues as High priority
- Expedite credential resets
- If access wasn't provisioned and they're more than 24 hours past start date, escalate to IT

Common new hire issues:
- System credentials not working → Reset in Workday
- Missing equipment (apron, name tag) → Order from supply system

### New Hire Credential Provisioning

When a new hire is missing system credentials more than 24 hours past their start date:

**Step 1: Verify New Hire Status**
- Use `workday_api.get_employee(employee_id='EMP-XXXXXXXX')` to confirm:
  - `hire_date` is within the past 30 days
  - `employment_status` = 'active'
  - Store assignment is correct

**Step 2: Check Credential Status**
- Verify which systems need provisioning:
  - POS system (NCR Aloha) credentials
  - Scheduling system (Kronos) access
  - Store Wi-Fi access

**Step 3: Initiate Credential Provisioning**
- Use `workday_api.reset_credentials(employee_id='EMP-XXXXXXXX', system='pos', reason='New hire provisioning')` for each system
- If reset fails, create IT escalation ticket

**Step 4: Create IT Escalation (if needed)**
- If credentials cannot be provisioned via standard reset:
  - Create Case with `case_type='HR & People Operations'`, `priority='High'`
  - Set `status='Escalated'`
  - Include in description: "NEW HIRE CREDENTIAL PROVISIONING - Employee ID: [EMP-ID], Start Date: [DATE], Missing Access: [SYSTEMS]"
  - Send notification to Store Manager and IT Support queue

**Credential Provisioning Timeline:**
| Time Since Start Date | Action |
|-----------------------|--------|
| 0-24 hours | Standard provisioning window - advise to wait |
| 24-48 hours | Expedite credential reset, escalate if unresolved |
| >48 hours | Critical escalation to IT with management notification |

### Cross-Store Shift Swaps

When partners want to swap shifts with a partner from a **different store**, additional requirements apply:

**Eligibility Requirements:**
- Both stores must be in the **same district**
- Both partners must be **qualified for the position** at the other location
- Cross-store swaps require approval from **both Store Managers**

**Process:**

1. **Verify eligibility** using `employee_lookup` for both partners:
   - Confirm both are in same district
   - Verify roles/positions are compatible

2. **Verify schedules** using `kronos_api.get_employee_schedule` for both partners:
   - Confirm both partners have shifts on the proposed swap dates
   - The system automatically validates coverage gaps for cross-store swaps (returns error 409 if a gap would result)

3. **Submit cross-store swap** using `kronos_api.submit_cross_store_swap`:
```
kronos_api.submit_cross_store_swap(
  requesting_employee_id='EMP-XXXXXXXX',
  target_employee_id='EMP-YYYYYYYY',
  requesting_store='STR-XXXXXXXX',
  target_store='STR-YYYYYYYY',
  original_shift_date='2025-12-XX',
  swap_shift_date='2025-12-YY'
)
```

4. **Approval workflow:**
   - Swap request routes to both Store Managers
   - Both must approve for swap to be processed
   - If either Store Manager denies, swap is declined

**Cross-Store Swap Decision Matrix:**

| Same District? | Same Role? | Action |
|---------------|------------|--------|
| Yes | Yes | Submit cross-store swap request |
| Yes | No | Verify both partners are qualified for each other's position at the swap store |
| No | Any | Deny - cross-district swaps not permitted |

---

## 9. Safety & Compliance

Safety is our highest priority. When in doubt, prioritize partner and customer safety over everything else.

### Food Safety Temperature Guidelines

Use our **Food Safety Compliance System** to log deviations and track compliance.

| Equipment | Required Temp | Warning Zone | Action if Exceeded |
|-----------|--------------|--------------|-------------------|
| Walk-in Cooler | 35-40°F | 41-45°F (<2 hrs OK) | If >45°F OR >4 hours at 41-45°F: discard TCS foods |
| Display Case | 33-40°F | 41-45°F (<2 hrs OK) | If >threshold: discard perishables |
| Freezer | ≤0°F | Monitor if >10°F | If >32°F: do not refreeze thawed items |
| Hot Holding | ≥135°F | <135°F for ≤2 hrs OK | If <135°F >2 hours: reheat to 165°F or discard |

**TCS Foods (Time/Temperature Control for Safety):**
- Dairy products (milk, cream, cheese)
- Prepared sandwiches and wraps
- Cut fruits and vegetables
- Any opened syrup containing dairy

**When refrigeration fails:**
1. Log deviation with `food_safety_api.log_temperature_deviation`
2. Check duration of deviation
3. If food must be discarded, create disposition record with `food_safety_api.create_product_disposition`
4. Document all discarded items with quantities and estimated value

### Workplace Injuries

Use our **EHS Safety System** to report all incidents. All injuries must be documented.

**Incident Severity Levels:**

| Severity Code | Description | Required Actions |
|---------------|-------------|------------------|
| `near_miss` | Almost caused injury, no one hurt | Document only, Store Manager review |
| `minor` | First aid sufficient | Document, provide Workers' Comp information to partner |
| `moderate` | Requires medical attention | Document, route to HR for Workers' Comp initiation |
| `serious` | Emergency services required | Document immediately, route to HR for Workers' Comp, notify District Manager + Regional Director |

**Workers' Compensation Process:**
- **Support Agent Role:** Document the incident thoroughly using `safety_api.create_incident_report`, then route the case to HR
- **HR Role:** HR initiates the formal Workers' Comp claim using `safety_api.initiate_workers_comp`
- **Routing:** Set case status to `Escalated` and assign to HR queue for Workers' Comp processing

**Incident Type Codes:**

| Code | When to Use |
|------|-------------|
| `workplace_injury` | Partner was injured |
| `food_safety` | Temperature deviation or contamination |
| `pest_sighting` | Pest observed in store |
| `equipment_hazard` | Equipment poses safety risk |
| `security_incident` | Theft, break-in, or security concern |

**Creating Safety Incident Reports:**
```
safety_api.create_incident_report(
  store_number='STR-00001234',
  incident_type='workplace_injury',
  severity='minor',
  description='Partner slipped on wet floor, minor ankle sprain',
  reporter_employee_id='EMP-00012345',
  injured_employee_id='EMP-00067890'
)
```

### Other Safety Concerns

| Issue | Priority | Action |
|-------|----------|--------|
| Pest sighting | `High` | Schedule same-day pest control, create food safety record |
| Equipment hazard | `High` | Take equipment out of service, dispatch vendor |
| Security incident | `High` | Document, notify District Manager (and Regional Security if theft/break-in) |

### Security Incidents - Break-in/Burglary Response

When a store reports a break-in, burglary, or significant security incident with property damage:

**Immediate Safety First:**
- If suspect may still be present: Instruct partner to **NOT enter** and call 911
- If store is secure: Proceed with case logging

**Support Agent Role (Case Logging Only):**

The support agent's responsibility is to **log the case and route to the Security/Loss Prevention team** for investigation. Detailed investigation, evidence collection, and police coordination are handled by the Security team.

**Step-by-Step Response:**

1. **Verify partner safety** - Confirm all partners are safe and accounted for

2. **Advise on police contact:**
   - If police have not been contacted, advise partner to call local non-emergency line (or 911 if emergency)
   - Note whether police have been contacted in the case record

3. **Create incident record:**
   ```
   safety_api.create_incident_report(
     store_number='STR-XXXXXXXX',
     incident_type='security_incident',
     severity='moderate',
     description='Break-in/burglary - [brief damage description from partner]',
     reporter_employee_id='EMP-XXXXXXXX'
   )
   ```

4. **Route to Security team:**
   - Set case status to `Escalated`
   - Assign to Security/Loss Prevention queue
   - Notify District Manager via `send_notification`

5. **If store cannot be secured (Emergency):**
   - Dispatch facilities vendor for emergency lock/door repair only
   - `vendor_dispatch_api.dispatch_vendor(service_type='general_facilities', priority='Emergency')`

**Case Priority:** `High` (or `Critical` if store cannot open/secure)

**Handled by Security Team (Not Support Agent):**
- Police report documentation and case number collection
- Damage assessment and photography
- Stolen item inventory and valuation
- Evidence preservation coordination
- Insurance claim coordination
- Regional Security notifications

### Food Safety Disposition Preparation Timeline

When refrigeration equipment enters the warning zone (41-45°F), use this timeline to prepare for potential product disposition:

| Time in Warning Zone | Status | Required Actions |
|---------------------|--------|------------------|
| **0-1 hours** | Monitoring | Log deviation, dispatch vendor, monitor temperature |
| **1-2 hours** | Alert | Begin inventorying TCS products and estimated values |
| **2-3 hours** | Preparation | Move products to backup refrigeration if available; prepare disposition documentation |
| **3-3.5 hours** | Pre-Disposition | Final inventory count; have disposition form ready; notify Store Manager if not aware |
| **3.5-4 hours** | Final Warning | Partner should be ready to execute disposal immediately at 4-hour mark |
| **>4 hours** | **Mandatory Disposal** | Execute disposition per Section 9 guidelines; document all discarded items |

**Preparation Checklist (to be completed by 3-hour mark):**
- [ ] Complete inventory of all TCS foods in affected unit
- [ ] Calculate estimated value of at-risk products
- [ ] Identify backup refrigeration options (other units, nearby store transfer)
- [ ] Have `food_safety_api.create_product_disposition` parameters ready
- [ ] Store Manager notified of potential disposal
- [ ] Case updated with disposition preparation status

**Backup Refrigeration Options:**
1. Transfer to other working refrigeration units in store
2. For critical high-value inventory, coordinate with nearby store (District Manager approval)
3. Ice/cooler backup for small quantities only

**Note:** If vendor arrives and repairs equipment before the 4-hour threshold, products that remained below 45°F throughout can be retained. Document the repair time and final temperature readings.

### Customer Injury in Store

When a partner reports a customer was injured in the store (slip-and-fall, collision, etc.):

**Immediate Actions:**
1. Confirm customer is receiving or has been offered first aid
2. Advise partner: **Do NOT admit fault or liability** - express concern only
3. Advise partner to call 911 if this is a medical emergency

**Information to Capture:**
- Customer name and contact information (if customer is willing to provide)
- What happened and when (approximate time)
- Location in the store where incident occurred
- Names of any witnesses (partners or customers)
- Description of injury and any first aid provided

**Documentation:**
```
salesforce_api.create_case(
  store_number='STR-XXXXXXXX',
  case_type='Safety & Compliance',
  incident_type='security_incident',
  priority='High',
  subject='Customer Injury - [brief description]',
  description='[Detailed incident information captured above]',
  contact_employee_id='EMP-XXXXXXXX'
)
```

**Routing:** Set case status to `Escalated` and assign to Risk Management / Claims queue

**Key Difference from Workplace Injury:** Customer injuries are liability/insurance matters - there is no Workers' Compensation routing. Do not use `safety_api` for customer incidents.

### Credit Card Fraud / Skimming Device Discovery

When a partner discovers a suspicious device attached to a card reader:

**CRITICAL - Instruct Partner:**
1. **Do NOT remove or touch the device** - preserve evidence for police
2. **Call local police immediately** - this is a criminal matter
3. **Stop accepting cards on that terminal** - isolate the affected POS

**Information to Capture:**
- Which terminal(s) affected (terminal ID)
- Description of the suspicious device
- Who discovered it and when
- Whether any customers have used the terminal since discovery

**Documentation:**
```
salesforce_api.create_case(
  store_number='STR-XXXXXXXX',
  case_type='Safety & Compliance',
  incident_type='security_incident',
  priority='Critical',
  subject='SECURITY: Suspected Card Skimmer - [terminal ID]',
  description='[Device description, discovery details, police contacted Y/N]',
  contact_employee_id='EMP-XXXXXXXX'
)
```

**Escalation Chain:**
1. Immediately notify District Manager via `send_notification`
2. Route case to Security/Loss Prevention team
3. Dispatch POS vendor to inspect **all** terminals at the store

**Case Priority:** Always `Critical` - this is a PCI compliance and customer data security issue

### Foodborne Illness Customer Report

When a partner reports that a customer has called the store claiming illness after consuming products:

**Information to Capture:**
- Customer name and contact information
- What product(s) the customer consumed
- Date and approximate time of purchase
- When symptoms started (how long after consumption)
- What symptoms the customer is experiencing
- Whether the customer has sought or plans to seek medical attention

**Documentation:**
```
salesforce_api.create_case(
  store_number='STR-XXXXXXXX',
  case_type='Safety & Compliance',
  incident_type='food_safety',
  priority='High',
  subject='Customer Illness Report - [product consumed]',
  description='[Customer details, product, purchase date/time, symptoms, medical attention Y/N]',
  contact_employee_id='EMP-XXXXXXXX'
)
```

**Immediate Actions:**
1. Review recent temperature logs for relevant equipment:
   ```
   food_safety_api.get_temperature_log(asset_id='AST-XXXXXXXX', start_date='YYYY-MM-DD', end_date='YYYY-MM-DD')
   ```
2. Check for any recent food safety incidents at this store
3. If customer reports hospitalization or multiple people ill, notify District Manager immediately via `send_notification`

**Routing:** Route case to Food Safety team for investigation

**Partner Guidance for Customer Interaction:**
- Express concern for the customer's well-being
- Do NOT admit fault or accept liability
- Do NOT offer compensation (Food Safety team will handle)
- Provide case number for customer reference

---

## 10. Approval Guidelines

### Repair Cost Authority

Use the **Approval Workflow System** for all repairs requiring authorization.

| Estimated Repair Cost | Barista/Shift | Store Manager | District Manager |
|-----------------------|---------------|---------------|------------------|
| ≤$500 | Route to Store Manager | Can approve | Can approve |
| $501 - $2,500 | Route to Store Manager | Can approve | Can approve |
| $2,501 - $5,000 | Route to District Manager | Route to District Manager | Can approve |
| $5,001 - $10,000 | Route to District Manager | Route to District Manager | Can approve |
| >$10,000 | Route to Regional Director | Route to Regional Director | Route to Regional Director |

**Creating Approval Requests:**
```
approval_api.create_approval_request(
  request_type='repair_cost',
  requester_id='EMP-00012345',
  approver_id='EMP-00067890',
  amount=1500.00,
  case_id='500Xx000004ABC1',
  details='Espresso machine repair - compressor replacement'
)
```

**Approval Request Type Codes:**

| Code | When to Use |
|------|-------------|
| `repair_cost` | Equipment repair authorization |
| `replacement_cost` | Equipment replacement authorization |
| `emergency_order` | Emergency supply order |
| `time_correction` | Time punch correction |
| `schedule_change` | Schedule modification |

### Equipment Replacement Authority

| Role | Can Approve Replacements Up To |
|------|-------------------------------|
| Store Manager | $2,500 |
| District Manager | $15,000 |
| Regional Director | $25,000 |
| VP Operations | Over $25,000 |

### Emergency Overrides

**Store Down Emergency:**
- Store Manager can authorize up to $1,000 without pre-approval
- Must document within 24 hours with business justification

**Critical Food Safety:**
- Auto-approve up to $2,500 for repairs to restore food safety compliance
- Applies to refrigeration repairs when perishable food is at risk

---

## 11. Escalation Procedures

### Service Level Targets

| Priority | Flagship | High-Volume | Standard | Low-Volume |
|----------|----------|-------------|----------|------------|
| `Critical` | 2 hours | 4 hours | 8 hours | 24 hours |
| `High` | 4 hours | 8 hours | 24 hours | 48 hours |
| `Medium` | 24 hours | 48 hours | 5 business days | 5 business days |
| `Low` | 48 hours | 5 business days | 5 business days | 10 business days |

Use `get_sla_target(priority='High', store_tier='flagship')` to calculate exact SLA targets.

### Store Down Protocol

| Time Elapsed | Action Required |
|--------------|-----------------|
| Immediately | Create Critical case, dispatch emergency vendor |
| After 2 hours | Notify Regional Director |
| After 4 hours | Regional emergency response activates |

### Vendor No-Shows

1. Check work order status in **ServiceChannel**
2. If vendor is more than 2 hours late:
   - Escalate work order: `servicechannel_api.escalate_work_order(work_order_id='WO-XXXXXXXX', escalation_reason='Vendor no-show')`
   - Re-dispatch with Emergency priority
   - Consider alternate vendor

### Multi-Store Pattern Detection

| Scope | Action |
|-------|--------|
| 2-3 stores with same issue | Notify District Manager, coordinate response |
| 4+ stores with same issue | Escalate to Regional Facilities Manager, create regional incident |

### Multi-Store Pattern Incident Coordination

When the same issue is detected across multiple stores, follow this procedure:

**Step 1: Pattern Identification**
- Query cases across territory: `salesforce_api.query_records` with SOQL filtering by:
  - Same `Equipment_Category__c` or equipment type
  - Same error code or issue description
  - Cases created within past 7 days
  - Same region or district

**Step 2: Pattern Threshold Actions**

| Pattern Size | Classification | Actions |
|--------------|----------------|---------|
| 2-3 stores | **District Pattern** | District Manager notification, coordinate vendor response, link cases via description |
| 4-7 stores | **Regional Incident** | Create parent case as "Regional Incident", escalate to Regional Facilities Manager |
| 8+ stores | **Critical Regional Incident** | Immediate Regional Director + VP Operations notification, consider manufacturer recall/bulletin |

**Step 3: Create Regional Incident (4+ stores)**

When creating a Regional Incident:
1. Create a parent Case with:
   - `Type` = 'Facilities & Equipment' or appropriate type
   - `Priority` = 'Critical'
   - `Status` = 'Escalated'
   - `Subject` = "REGIONAL INCIDENT: [Issue Description] - [X] Stores Affected"
   - `Description` = List all affected stores and case numbers
2. Update all related child cases:
   - Add "Related to Regional Incident Case #[NUMBER]" in description
   - Set `Status` = 'Escalated'
3. Send notifications:
   - `send_notification(recipient_id='EMP-RF', channel='email', template='regional_incident_alert')`
   - Include: affected stores, common symptoms, proposed coordinated response

**Step 4: Coordinated Vendor Response**
- For equipment patterns: Contact manufacturer for potential bulletin or recall
- Coordinate single vendor response across affected stores when possible
- Track resolution of all related cases together

**Step 5: Pattern Documentation**
- Document root cause once identified
- Update all related cases with resolution
- Create knowledge article if pattern represents common issue

---

## 12. Store Projects & Renovations

### Project Type Classification

When processing capital or project requests, first classify the project type:

| Project Type | Definition | Approval Matrix |
|--------------|------------|-----------------|
| **Equipment Replacement** | Replacing individual pieces of equipment (single or multiple) | Use Section 10 Equipment Replacement Authority |
| **Equipment Refresh** | Planned replacement of multiple aging equipment pieces at once | Use Equipment Replacement Authority per item; if total >$15,000, use Renovation approval |
| **Store Renovation** | Physical store improvements: flooring, fixtures, layout changes, building systems | Use Renovation Approval Requirements below |
| **Capital Project** | New construction, major expansions, or strategic initiatives | Use Renovation Approval Requirements below |

**Equipment Refresh vs. Renovation Decision:**
- If project replaces only equipment (no physical store changes): **Equipment Replacement**
- If total equipment refresh cost >$15,000: Treat as **Renovation** for approval purposes
- If project includes any physical store modifications: **Renovation**
- If project is safety/compliance driven emergency: Expedited review regardless of classification

### Renovation Approval Requirements

| Project Cost | Required Approver |
|--------------|-------------------|
| <$25,000 | District Manager |
| $25,000-$100,000 | Regional Director |
| >$100,000 | VP Operations |

### New Store Support

For stores within 30 days of opening, all issues receive `High` priority.

**New Store Checklist:**
- All equipment installed and working (verify in Asset Management)
- Network and POS systems online (verify in Meraki and NCR)
- Employee credentials working (verify in Workday)
- Inventory deliveries scheduled (verify in SAP)
- Food safety certifications in place (verify in Compliance System)

---

## 13. Quick Reference Cards

### Quick Reference: Setting Priority

| Question | Answer → Priority |
|----------|-------------------|
| Can the store serve customers? | If NO → `Critical` |
| Is there significant business impact? | If YES → `High` |
| Is there a workaround available? | If YES → `Medium` or `Low` |
| Is this during morning rush (6-9 AM)? | Increase priority by one level |

### Quick Reference: Approval Routing

| Estimated Cost | Route To |
|----------------|----------|
| ≤$2,500 | Store Manager |
| $2,501-$10,000 | District Manager |
| >$10,000 | Regional Director |

### Quick Reference: Licensed Store Support

| Issue Type | Can We Help? |
|------------|--------------|
| Safety incident | ✅ Yes |
| Food safety guidance | ✅ Yes |
| POS software issue | ✅ Yes |
| Equipment/facilities repair | ❌ No (licensee's responsibility) |

### Quick Reference: Temperature Emergencies

| Situation | Action |
|-----------|--------|
| Cooler 41-45°F for <2 hours | Monitor, dispatch vendor |
| Cooler 41-45°F for 2-4 hours | Urgent vendor dispatch, prepare for disposal |
| Cooler 41-45°F for >4 hours OR >45°F | Discard all TCS foods immediately |

### Quick Reference: Case Status

| After This Action | Set Status To |
|-------------------|---------------|
| Started working on case | `In Progress` |
| Asked partner to try troubleshooting | `Waiting on Customer` |
| Dispatched a vendor | `Waiting on Vendor` |
| Need manager approval | `On Hold` |
| Escalated to leadership | `Escalated` |
| Problem is solved | `Resolved` |

---

## Resolution Categories

When closing a case, set Resolution_Category__c to one of these values:

| Category | When to Use |
|----------|-------------|
| `resolved_remotely` | Fixed through troubleshooting without vendor |
| `vendor_repaired` | Technician came and fixed equipment |
| `equipment_replaced` | Equipment was replaced |
| `workaround_provided` | Temporary solution; issue may return |
| `information_provided` | Answered question; no action needed |
| `denied` | Request denied per policy |
| `duplicate` | Same as another case |
| `cancelled` | Partner cancelled request |

---

## Appendix A: System API Quick Reference

### Store & Employee Lookup
- `store_lookup(store_number='STR-XXXXXXXX')` — Get store details including tier, region, contacts
- `employee_lookup(email='...')` or `employee_lookup(employee_id='EMP-XXXXXXXX')` — Get employee profile

### Case Management
- `check_open_cases(store_number='STR-XXXXXXXX', asset_id='...', case_type='...')` — Check for duplicate cases

### Equipment & Assets
- `asset_api.get_store_assets(store_number='STR-XXXXXXXX')` — List all equipment at store
- `asset_api.get_asset_details(asset_id='AST-XXXXXXXX')` — Get specific asset info
- `asset_api.check_warranty_status(asset_id='AST-XXXXXXXX')` — Check warranty coverage

### Vendors & Work Orders

**Vendor Dispatch API (Use for immediate/emergency dispatch):**
- `vendor_dispatch_api.get_recommended_vendor(store_number, service_type, priority)` — Get best vendor with ETA
- `vendor_dispatch_api.dispatch_vendor(store_number, vendor_id, case_id, service_type, priority, problem_description)` — **Dispatch vendor NOW** (creates WO + notifies vendor)
- `vendor_dispatch_api.get_vendor_eta(work_order_id='WO-XXXXXXXX')` — Get technician arrival estimate

**ServiceChannel API (Use for scheduled/non-urgent work orders):**
- `servicechannel_api.get_vendors_for_service(service_type='espresso_service', region='north_america')` — Find available vendors
- `servicechannel_api.create_work_order(...)` — Create work order record (does NOT notify vendor)
- `servicechannel_api.get_work_order_status(work_order_id='WO-XXXXXXXX')` — Check work order status
- `servicechannel_api.escalate_work_order(work_order_id, escalation_reason)` — Escalate priority for late/no-show vendor

### Time & Scheduling (Kronos)
- `kronos_api.get_employee_schedule(employee_id='EMP-XXXXXXXX', start_date='...', end_date='...')` — Get schedule
- `kronos_api.get_time_punches(employee_id='EMP-XXXXXXXX', date='...')` — Get actual punches
- `kronos_api.submit_time_correction(...)` — Submit time correction

### Inventory & Deliveries (SAP)
- `sap_api.get_delivery_details(po_number='PO-XXXXXXXX')` — Get delivery info
- `sap_api.get_store_inventory(store_number='STR-XXXXXXXX')` — Check inventory levels
- `sap_api.create_emergency_order(...)` — Place emergency order

### Network (Meraki)
- `meraki_api.get_network_status(store_number='STR-XXXXXXXX')` — Check network health
- `meraki_api.restart_device(device_serial='...')` — Remote restart network device

### POS (NCR)
- `ncr_api.get_terminal_status(store_number='STR-XXXXXXXX')` — Check POS terminals
- `ncr_api.restart_terminal(terminal_id='POS-XXX')` — Remote restart terminal

### Safety
- `safety_api.create_incident_report(...)` — Create safety incident
- `safety_api.initiate_workers_comp(...)` — **HR USE ONLY** - Support agent routes to HR; HR initiates claim

### Food Safety
- `food_safety_api.log_temperature_deviation(...)` — Record temperature issue
- `food_safety_api.create_product_disposition(...)` — Record product disposal

### Approvals
- `approval_api.create_approval_request(...)` — Request approval
- `approval_api.get_approval_status(approval_id='APR-XXXXXXXX')` — Check approval status

### Notifications
- `send_notification(recipient_id='EMP-XXXXXXXX', channel='email', template='...', parameters={...})` — Send notification

---

## Document History

| Version | Date | Changes | Author |
|---------|------|---------|--------|
| 1.0 | Oct 2024 | Initial release | Support Operations |
| 2.0 | Nov 2024 | Added store tier SLA matrix | Support Operations |
| 3.0 | Dec 2025 | Comprehensive update: safety, approvals, projects | Support Operations |
| 3.1 | Dec 2025 | Added system references, codes, API reference | Support Operations |
| 3.2 | Dec 12, 2025 | Added Section 8.5 (New Hire Credential Provisioning), Section 11.4 (Multi-Store Pattern Incident Coordination), Cost Ratio Decision Matrix (Section 5), Project Type Classification (Section 12) | Support Operations |

---

*This document is for internal use only. For questions or feedback about this policy, contact the Store Operations Support Team.*

**© 2025 Copper Kettle Coffee Company. All rights reserved.**

---

**END OF DOCUMENT**
