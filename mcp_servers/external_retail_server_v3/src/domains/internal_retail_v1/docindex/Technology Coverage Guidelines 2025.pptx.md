# Technology Coverage Guidelines 2025

## Coverage Standards for Data & Analytics

This document outlines the standards for Paid Time Off (PTO) concurrency, system access requests, and license management within the Data & Analytics team. The purpose is to ensure business continuity and maintain operational integrity. For PTO, the maximum concurrent leave is up to 3 Individual Contributors and 1 Manager concurrently; minimum coverage requires at least 1 Data Engineer and 1 Analyst to remain available during business hours.

*Department: Technology*
*Audience: Data & Analytics, Technology Leadership, HR/Operations*

---

# PTO Concurrency Standards

## *Data & Analytics Roles and Limits*

| Role | Max Concurrent PTO | Minimum On-Duty Coverage | Expected Coverage % | Business Hours |
| :--- | :---: | :---: | :---: | :---: |
| Data Engineer (IC) | 2 | 1 Engineer | >= 33% | 9AM-5PM PST |
| Data Analyst (IC) | 2 | 1 Analyst | >= 33% | 9AM-5PM EST |
| BI Developer (IC) | 1 | 1 Developer | >= 50% | 9AM-5PM CST |
| Manager | 1 | 1 Manager (or delegate) | >= 50% | 9AM-5PM PST |

Summary: Maximum concurrent PTO is up to 3 Individual Contributors and 1 Manager; coverage must retain at least 1 Data Engineer and 1 Analyst available during business hours.

---

# Key PTO Concurrency Policies & Edge Cases

**Standard Limits & Notice**
- Limits are defined per role (see Slide 2) to ensure operational readiness.
- Exceptions for seasonal demand (e.g., Black Friday, Cyber Monday) require Director approval and must be submitted 60 days in advance.
- Minimum notice period for PTO requests is 14 calendar days. Shorter notice requires manager approval.

**Coverage Monitoring Responsibility**
- Managers are responsible for monitoring the team's shared PTO calendar weekly.
- Any changes to approved PTO must be communicated to the manager immediately.
- Managers must maintain a record of exception approvals for audit purposes.

**Response to Concurrency Limit Breaches**
- If a new request breaches the limit, it will be denied with a reference to this policy.
- In case of accidental breach, the manager will work with the team members involved to reschedule, prioritizing the request submitted first.
- Escalation Protocol: Unresolved conflicts are escalated to the Director, Data & Analytics.

*Notes: See Slide 4 for the Exception Workflow and Manager Notification procedures.*

---

# PTO Exception & Manager Review

> [CHART: Simple flowchart with boxes for Request Initiation (1. Employee submits request with justification), Manager Review (2. Manager reviews for business impact), a decision diamond (Meets Criteria?), Director Approval (3. Director, D&A final approval), and Notifications (4. Approved & Notified / Denied & Notified); includes conditional arrows for exception handling paths.]

Managers must perform a weekly review of the shared PTO calendar. The following table outlines the required notification steps.

| Coverage Scenario | Required Notification Steps |
| :--- | :--- |
| Coverage within limits | No action required. Monitor for changes. |
| Coverage limits exceeded | 1. Identify conflicting requests.<br>2. Contact employees to find resolution.<br>3. If unresolved, escalate to Director. |

*Notes on Outlook-based notification template: When coverage limits are exceeded, notify the manager via Outlook email with a coverage summary and include the exception approver.*

---

# Endpoint/Admin Exception Workflow

## *Approval and Documentation Requirements*

All requests for elevated privileges must adhere to the principle of least privilege (NIST SP 800-53, AC-6). The process is as follows:
- Request type: Change request (Endpoint/Admin)
- Approvals required: Director, Data & Analytics; Security Architecture Lead
- Required justification: Must be tied to business need or deliverables, specify tools requiring elevation, state a time-bounded access window, and define a mandatory rollback plan.

> [CHART: Swimlane diagram with lanes for Requestor, Director, and Security Architecture Lead. The process steps flow from Requestor (Initiate & Document) to Director (Approve) to Security Architecture Lead (Approve), back to Requestor (Implement), and finally to Security Architecture Lead (Rollback/Audit).]

---

# BI Workspace Access Workflow

**Azure AD and Jira Ticket Requirements**

Stepwise, the process for granting standard BI workspace access is automated for efficiency and auditability. Follow these steps precisely:
- Grant access by adding user to Azure AD group BI-Contributor. This provides read/write access to standard workspaces.
- Log a standard change ticket in Jira when access is granted. The ticket must reference the user, the AD group, and the requestor.
- For high-privileged roles (BI-Admin/Owner), Director, Data & Analytics approval is required prior to assignment. This must be documented in the Jira ticket as a comment from the approver.

**High-Privilege Role Assignment:**
- Submit a Jira Service Desk request under 'High-Privilege Access'.
- The ticket will automatically route to the Director, Data & Analytics for approval.
- Upon approval, the Data Engineering team will execute the change and update the ticket.

---

# BI Group Access Review & Remediation

## *Periodic Review Steps*

Quarterly reviews of BI group entitlements are mandatory. The process is as follows:
- Validate entitlement against the role→group matrix maintained in Confluence.
- If user is over-privileged: remove BI-Admin membership, add BI-Contributor.
- Log a standard change ticket in Jira for every modification.
- Notify the user by email regarding the correction, referencing the Jira ticket number.

> [CHART: Bar chart titled 'Monthly BI Group Access Reviews & Remediations'. The x-axis shows months (Oct 2024 to Jan 2025) and the y-axis shows the count of actions. Bars are color-coded for action types: 'Reviews Conducted', 'Access Added', and 'Access Removed'.]

---

# License Seat Pool Management

This section outlines the management of our finite license pool for key software (e.g., Tableau, dbt). Effective management is crucial to control costs and ensure efficient use of resources.

**Tracking Process:**
- The Tech Ops team tracks allocations in our central license tracker spreadsheet.
- Managers should review their team's active seats monthly.
- Important: When a team member departs, a Jira ticket must be filed promptly to de-provision their licenses and prevent unused seats.

**Quarterly Review:**
- A full audit will be conducted each quarter to reclaim unused licenses (inactive for >90 days).
- Before submitting a purchase request for a new license, employees must first check for availability in the central license pool.

---

# Compliance, Audit Considerations & Key Contacts

## *Ensuring Policy Alignment and Points of Escalation*

**Compliance Checklist:**
- All access changes must be logged in Jira to provide a clear audit trail (CCPA § 1798.100).
- Privilege escalation requires documented, time-bound business justification.
- PTO exception records must be retained for a minimum of 12 months.

**General Escalation Pathway:**
1. Direct Manager
2. Department Director
3. Relevant Chief Officer (CTO, COO)
*In the event of force majeure, security incidents must be escalated to the Security Lead immediately.*

| Area of Concern | Primary Contact | Escalation Point |
| :--- | :--- | :--- |
| PTO Concurrency Conflict | Direct Manager | Director, Data & Analytics |
| Endpoint Admin Request | Security Architecture Lead (M. Ortega) | CTO |
| BI Access/Audit Inquiry | Data Engineering Lead (S. Greer) | Director, Data & Analytics |

---
Hearthline Goods | Confidential | January 15, 2025