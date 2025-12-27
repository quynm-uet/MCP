# IT Hardware Lifecycle Management

**2025 Procedures & Standards**

G'day! This deck covers our end-to-end process for getting tech into our teammates' hands, from shipping and pickup to enrollment and support. Keeping this process smooth is key for our ops, so let's make sure we're all on the same page. Too easy!

*Authorship: Technology (Platform, Data, Security), Finance*

---
*Hearthline Goods | IT Hardware Lifecycle 2025 | January 15, 2025*
---

## Purpose and Applicability

This document establishes the authoritative procedures for the management of IT hardware assets throughout their lifecycle. Its purpose is to ensure operational consistency, safeguard company data, and maintain compliance with applicable regulations (e.g., CCPA).

**Intended Audience:**
- Internal IT Staff (All Tiers)
- Technology & Operations Department Managers
- Personnel involved in asset provisioning or deprovisioning

**Use Cases:**
- Standardizing new hire onboarding and device replacement.
- Guiding Return Merchandise Authorization (RMA) and asset recovery.
- Serving as a reference for audit and compliance verification.

## Hardware Lifecycle Stages: An Overview

Logically, the hardware lifecycle is a closed loop. The process initiates with a need (new hire, replacement) and concludes with the secure deprovisioning or reassignment of an asset. We manage two primary fulfillment flows: remote shipment and on-site pickup. The following chart illustrates these parallel processes.

> [CHART id='Chart-1-LifecycleFlows'] *A process flow chart illustrating both replacement/shipment and in-person pickup main flows. Two parallel swimlanes showing major lifecycle stages for both flows, with key decision points and transitions. Designed for clarity; use company color palette.* [/CHART]

## Process Flow: Shipment vs. On-Site Pickup

### Remote Shipment Flow
1.  Deprovision Old & Create RMA Ticket
2.  Pick, Pack & Record New Asset
3.  Ship via Carrier & Update Ticket
4.  Zero-Touch Enroll & Verify Compliance
5.  Closeout: Confirm Access & RMA Return

### On-Site Pickup Flow
1.  Verify Stock & Deprovision Old (if needed)
2.  Assign Asset in System
3.  Schedule Pickup & Notify User
4.  User Pickup & On-Site Enrollment
5.  Closeout: Confirm Access & Update Ticket

## Checklist: Replacement/Shipment Flow (1/2)

The following steps must be executed with precision to ensure asset security and maintain an accurate chain of custody. Deviation is not permitted without explicit approval from the Security & Compliance Lead.

**1. Deprovision lost/damaged device in MDM, disable in IdP, flag asset as RMA**
- The target device must be immediately isolated. This involves a remote wipe command via our Mobile Device Management (MDM) platform.
- The user's account associated with the device must be disabled in the Identity Provider (IdP) to prevent unauthorized access.
- The asset record must be updated to 'RMA-Pending' status in the asset management system.

**2. Create RMA ticket, generate return label, provide packaging instructions to user**
- A formal RMA ticket shall be created, linking the user, the old asset, and the new replacement asset (once identified).

## Checklist: Replacement/Shipment Flow (2/2)

**3. Pick and pack approved replacement model, include charger/dock/accessories, record asset tag and serial**
- Grab the right model from staging. Double-check it's the one approved in the ticket.
- Don't forget the power brick and any required dongles or docks. Nothing worse than a new laptop you can't charge.
- Scan the asset tag and serial number directly into the ticket. No typos, please! This is a big gotcha for our asset tracking.

**4. Ship via standard carrier, attach shipment tracking to ticket**

**5. Zero-touch enroll on first boot; verify MDM compliance, disk encryption, baseline apps**
- This is the magic part. The user just powers it on, connects to Wi-Fi, and signs in. Our system handles the rest.

**6. Closeout: confirm user login, VPN, and email access; mark original asset RMA received**
- Ping the user to make sure they can get into everything they need. Once they give the thumbs up and we get the old machine back, the ticket is done and dusted.

## Checklist: On-Site Pickup Flow

The on-site pickup flow is designed for efficiency and immediate verification. Follow these steps sequentially to ensure a successful deployment.

1.  Verify device record by serial; confirm status “staged”/“in stock” and not currently assigned
2.  If replacement: deprovision previous device in MDM, disable in IdP, flag as RMA
3.  Assign device to requester, record asset tag/serial, set device to “assigned”
4.  Schedule pickup: set window/location, instruct user to bring government photo ID, attach checklist link
5.  Zero-touch enrollment at/after pickup: power on, connect to network, sign-in with SSO, MDM/profile installs, baseline apps, compliance check
6.  Closeout: confirm user login, VPN, and email; update ticket with pickup/assignment confirmation

## Approved Device Models & Specifications (2025)

| Device / Peripheral | Key Specifications                 | Primary User Group      |
| ------------------- | ---------------------------------- | ----------------------- |
| MacBook Pro 14"     | M3, 16GB RAM, 512GB SSD            | Engineering/Analytics   |
| MacBook Air 13"     | M2, 16GB RAM, 256GB SSD            | General staff           |
| Dell Latitude 7440  | Intel Core i7, 16GB RAM, 512GB SSD | Windows users           |
| Monitor             | 27-inch 4K UHD (3840x2160)         | All users               |
| Docking Station     | USB-C with DP Alt-Mode, 100W PD    | All laptop users        |

- MacBook Pro 14" (M3, 16GB/512GB): Engineering/Analytics
- MacBook Air 13" (M2, 16GB/256GB): General staff
- Dell Latitude 7440 (i7, 16GB/512GB): Windows users
- Monitors: 27" 4K
- Docking: USB-C DP Alt-Mode

*Note: All hardware assets are capitalized and tracked in the General Ledger (GL). Please make sure assignments are updated within 24 hours to ensure accurate depreciation schedules.*

## Zero-Touch Enrollment Steps

Alright team, this is where the magic happens. Zero-touch means we do the prep work so the user has a super smooth setup experience. No worries, it's pretty straightforward.

**Prerequisites (The stuff we need to do first):**
- Device in Apple Business Manager (ABM) / Azure Autopilot
- User assignment complete
- Wi-Fi available at deployment location

**User-Facing Steps (What they'll see):**
1. Power on
2. Connect to network
3. Sign-in with company SSO
4. MDM profile installs
5. Baseline apps push
6. Compliance check

And that's it! If any of these steps fail, that's when a ticket should be raised. But 99% of the time, it's too easy.

## Lifecycle Data & Compliance Metrics (2024 Review)

**Analysis (S. Greer):**
Our 2024 data shows strong performance in automated processes, with a 98.5% success rate for first-time zero-touch enrollments. The primary area for improvement is in RMA completion time, which averaged 6.2 business days in Q4, slightly missing our 5-day target. This is likely attributable to carrier delays during the peak season.

> [CHART id='Chart-2-ComplianceMetrics'] *Bar or line chart visualizing annual compliance rates for device enrollment, RMA completion times, or device assignment efficiency. Chart with clear axis labels, annual or quarterly data, and annotations on key milestones.* [/CHART]

## Logistics and RMA Packaging Rules

Let's get the gear where it needs to go, safely and on time. A few simple rules help avoid headaches for us and for the person waiting for their machine.

**Shipping Cutoff Times**
- Daily ship cutoff: requests approved by 2:00 PM local time ship same business day; later ship next business day
- *Gotcha: 'Local time' means the time at the fulfillment DC (Nevada or Ohio). Keep that in mind for East Coast requests!*

**RMA Packaging**
- RMA packaging: use original box or double-wall carton, include anti-static sleeve, affix RMA label, remove personal stickers
- *Remind users to pack it well. If it arrives damaged, that creates a whole new ticket. We want the device, not a box of parts.*

## Reference Resources & Official Documentation

All personnel are required to use the most current version of documentation. The canonical source for all technology policies and checklists is the SharePoint Technology Policy Library.

**User-Facing Onboarding/Replacement Checklist:**
- Library: SharePoint Technology Policy Library
- Path: IT Hardware Lifecycle/Checklist — 2025.pdf
- Example URL: https://contoso.sharepoint.com/sites/tech-policy/Shared%20Documents/IT%20Hardware%20Lifecycle/Checklist%20—%202025.pdf

**Internal IT Process Documents:**
- Asset Management Standard Operating Procedure (SOP)
- MDM Enrollment & Deprovisioning Guide

## Hardware Fulfillment Trends (2023-2025)

**Trend Analysis (S. Greer):**
Quarterly data indicates a clear seasonal trend, with replacement volumes peaking in Q1 (post-holiday refresh) and Q3 (pre-peak season hiring). The volume of on-site pickups has remained relatively stable, correlating with hiring at our two main DC locations. The overall trend shows a slight year-over-year increase in total fulfillment actions, consistent with company growth.

> [CHART id='Chart-3-ProcessTrends'] *Trend chart illustrating volume of hardware replacements and pickups by quarter for 2023–2025. Line or stacked area chart showing quarterly counts, labeled for clarity, with annotations for observed peaks or changes.* [/CHART]

## Questions & Support

**For Process or Policy Questions:**
- Platform & Integrations: Piper Vaughan
- Security & Compliance: Miles Ortega
- Data & Asset Tracking: Sofia Greer
- Asset Accounting: Ivy Coleman

**For All Technical Support & Hardware Requests:**
Please submit a ticket through the IT Help Desk portal.

*In the event of force majeure, standard operating procedures may be superseded by directives from the Executive Team.*