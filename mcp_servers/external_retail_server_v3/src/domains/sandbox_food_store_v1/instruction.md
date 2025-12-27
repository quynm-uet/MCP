# COPPER KETTLE COFFEE COMPANY

---

# Partner Support Operations Manual
## Internal Store Operations Support Policy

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

## Knowledge Resources

### Policy Knowledge Base
Access detailed operational policies through search_policy tool when you need business logic about handling specific workflows / requests, you need information about business rules, etc.

