# Software Entitlements Catalog 2025: Introduction

## Purpose of the Catalog
This document provides an authoritative mapping of software license entitlements and corresponding administrative rights for all job roles within Hearthline Goods. The primary objective is to ensure consistent, secure, and compliant software provisioning across the organization.

The catalog is applicable to all full-time and part-time employees across every department, including:
*   Ecommerce Operations
*   Supply Chain & Fulfillment
*   Merchandising & Planning
*   Customer Experience
*   Technology
*   Finance
*   People & Talent

## Usage Instructions
Stepwise, this catalog should be used by managers, People & Talent, and Technology administrators for the following core processes:
1.  **Onboarding:** To provision standard software for new hires based on their job title and department.
2.  **Auditing:** To perform periodic reviews of software access, ensuring alignment with current roles and the principle of least privilege.
3.  **Provisioning:** To fulfill requests for new software or changes to existing entitlements, including exception handling.

Key definitions are provided below:
*   **Named User:** A license assigned to a specific, unique individual.
*   **Concurrent Pool:** A set of licenses shared among a larger group of users, with a limit on simultaneous use.
*   **Application Role/Group:** A predefined set of permissions within a specific application (e.g., Viewer, Contributor).
*   **Installation Method:** The approved procedure for deploying software, such as via the corporate Software Center using a Mobile Device Management (MDM) solution.
*   **Exception Handling:** The formal process for requesting access that deviates from the standard entitlements defined herein.

## Reference Table of Contents

| Worksheet | Description |
| :--- | :--- |
| Role-to-Software Matrix | The primary matrix mapping all job titles to their standard software entitlements. |
| Departmental Software Catalogs | A filtered view of software entitlements, organized by business function. |
| License Capacity Overview 2025 | Tracks total license counts, current utilization, and capacity alerts. |
| Exception and Request Tracker | A template for submitting and tracking non-standard software requests. |
| Definitions & Policies | A glossary of terms and links to governing corporate policies. |
| Change Log | A record of all modifications made to this catalog for the 2025 cycle. |

> [CHART: CHART-001 - Horizontal bar chart illustrating the number of entries per worksheet/tab, providing a visual reference for users to understand data distribution across catalog sections.]

# Role-to-Software Entitlement Matrix
> Hey team, this is the source of truth for who gets what. Use the filters on the headers to find what you need. If something looks off or you need an exception, don't just guess—use the 'Exception and Request Tracker' tab. Too easy! - Piper V.

> [CHART: CHART-002 - Stacked column chart representing the count of software entitlements assigned per department, broken down by application role/group (e.g., BI-Contributor vs. other roles).]

| Department | Job Title | Application (software/platform) | License Type | Application Role/Group | Installation Method | Exception Request Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Ecommerce Operations | Order Orchestration Specialist | Microsoft 365 E3 | Named User | User | Software Center/MDM | |
| Ecommerce Operations | Order Orchestration Specialist | Slack | Named User | User | Software Center/MDM | |
| Ecommerce Operations | Order Orchestration Specialist | Salesforce Commerce Cloud | Named User | Contributor | IT Provisioned | |
| Merchandising & Planning | Category Manager | Microsoft 365 E3 | Named User | User | Software Center/MDM | |
| Merchandising & Planning | Category Manager | Oracle NetSuite | Named User | Manager | IT Provisioned | |
| Merchandising & Planning | Category Manager | Looker | Concurrent | Analyst | Web Access | |
| Technology | Data Scientist | MATLAB | Named User (Creator/Full) | Creator | via software center/MDM; no admin rights required | |
| Technology | Data Scientist | MATLAB Toolboxes | Statistics and Machine Learning Toolbox | Entitled | via software center/MDM; no admin rights required | |
| Technology | Data Scientist | MATLAB Toolboxes | Other MATLAB toolboxes | By Exception Only | IT Provisioned | Requires justification and manager approval. |
| Technology | Platform Engineer | GitHub Enterprise | Named User | Developer | IT Provisioned | |
| Technology | Platform Engineer | Datadog | Named User | Contributor | Web Access | |
| Finance | FP&A Analyst | Oracle NetSuite | Named User | Analyst | IT Provisioned | |
| Finance | FP&A Analyst | Coupa | Concurrent | User | Web Access | |
| ... | ... | ... | ... | ... | ... | ... |

# Departmental Software Catalogs
This section provides a summary of standard software bundles for key departments. For a complete, role-specific list, please reference the 'Role-to-Software Matrix' worksheet.

## Technology - Data Science Roles
Standard entitlements for Data Scientist roles are provisioned to support advanced analytics and model development. The core toolset is outlined below.

**MATLAB:**
*   **License Type:** Named User (Creator/Full) — entitled
*   **Included Toolboxes:**
    *   Statistics and Machine Learning Toolbox — entitled
    *   Other MATLAB toolboxes — by exception only, requiring business justification.
*   **Installation Method:** Provisioned via the corporate software center/MDM solution. Note that no admin rights are required for installation or use.

**Other Key Software:**
*   **Tableau Desktop:** Named User (Creator)
*   **GitHub Enterprise:** Named User (Developer)
*   **AWS Management Console:** Role-based access (IAM) to specific services (e.g., SageMaker, S3).

Escalation Pathway for Exceptions: Submit a request via the 'Exception and Request Tracker' tab. All requests are reviewed by the Data & Analytics lead and require VP approval.

## Technology - Platform & Integrations
Platform and Integrations folks get the usual kit for keeping the lights on. No surprises here.

**Core Stack:**
*   **GitHub Enterprise:** Your home for all things code.
*   **AWS Management Console:** IAM-based access, obviously. Don't go spinning up random EC2 instances, yeah?
*   **Datadog:** For keeping an eye on performance.
*   **PagerDuty:** For when things go pear-shaped.
*   **Okta:** For managing access.

Gotcha: If you need access to a new AWS service, it's not an exception request here. It's a standard access request ticket in Jira, but you'll need to justify it for security review. No worries.

## Finance - Accounting & FP&A
Finance team entitlements are provisioned to ensure segregation of duties and support for financial reporting and analysis. Please make sure y'all adhere to these standards.

**Primary Systems:**
*   **Oracle NetSuite:** Role-based access is strictly enforced (e.g., A/P Clerk, GL Accountant, FP&A Analyst).
*   **ADP Workforce Now:** Access is limited to roles with payroll responsibilities.
*   **Coupa:** For procurement and expense management.
*   **Tableau:** Primarily 'Viewer' licenses for accessing standard dashboards. 'Creator' licenses require specific approval from the Controller.

Escalation for access changes must be formally documented and approved by the department head. All changes are subject to quarterly audit.

# License Capacity Overview 2025
This worksheet tracks the allocation and utilization of pooled and high-cost software licenses for the 2025 fiscal year. Utilization percentages are calculated automatically. It is the responsibility of the designated Escalation Contact to initiate a procurement review when utilization exceeds the defined alert threshold.

| Software/Platform | License Type | Total Allocation | Assigned Count | Utilization % | Alert Threshold % | Status | Escalation Contact |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Microsoft 365 E3 | Named User | 400 | 350 | 87.5% | 90% | OK | Piper Vaughan |
| Salesforce Commerce Cloud | Named User | 50 | 48 | 96.0% | 90% | Review Required | Piper Vaughan |
| Zendesk Suite Enterprise | Named User (Agent) | 75 | 65 | 86.7% | 85% | Review Required | Piper Vaughan |
| Looker | Concurrent (Viewer) | 100 | 88 | 88.0% | 90% | OK | Sofia Greer |
| Tableau Desktop | Named User (Creator) | 40 | 31 | 77.5% | 85% | OK | Sofia Greer |
| Adobe Creative Cloud | Named User | 30 | 22 | 73.3% | 80% | OK | Piper Vaughan |
| *MATLAB* | *Named User Seats* | *25* | *22* | *88.0%* | *85%* | *Review Required* | *Sofia Greer* |
| Statistics and Machine Learning Toolbox | Concurrent Pool | 10 | 9 | 90.0% | 90% | Exception Process Required | Sofia Greer |
| Oracle NetSuite | Named User | 150 | 125 | 83.3% | 90% | OK | Ivy Coleman |
| Manhattan WMS | Device | 200 | 180 | 90.0% | 95% | OK | Piper Vaughan |
| GitHub Enterprise | Named User | 50 | 35 | 70.0% | 80% | OK | Piper Vaughan |

*Note: The MATLAB entry is highlighted for special attention.*

# Exception and Entitlement Request Tracker
This form must be completed for any software entitlement request that deviates from the standards established in the 'Role-to-Software Matrix'. All submissions are logged for audit purposes (ref. SOC 2, CC-7.1). Incomplete submissions will be rejected without review.

| Request ID | Submission Date | Requestor Name | Department | Job Title | Requested Application/Tool | Business Rationale | Review Status | Approver | Approval Date | Resolution Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| | | | | | | | *Select Status* | | | |
| | | | | | | | *Select Status* | | | |

*Note: The "Review Status" column provides a dropdown list of options: Pending Review, Approved, Rejected, More Information Required.*

# Definitions & Governing Policies

## Glossary of Terms
**Application Role/Group**
A predefined set of permissions within a software application that dictates a user's ability to view, create, or modify data. These roles are foundational to implementing Role-Based Access Control (RBAC).

**Entitlement**
The right to access a specific software application or system feature, as granted by the company based on an employee's job function.

**Least Privilege, Principle of**
A security concept requiring that users are granted access only to the data and software essential to perform their job duties. (ref. NIST SP 800-53, AC-6).

**Named User License**
A software license that is assigned to a single, unique individual and cannot be shared. This is the most common license type and is required for compliance with most vendor agreements.

**Concurrent License Pool**
A licensing model where a limited number of licenses are shared among a larger group of users. Access is granted on a first-come, first-served basis up to the pool limit.

**Provisioning**
The process of creating, maintaining, and deactivating user accounts and their associated access rights to software and systems.

**Role-Based Access Control (RBAC)**
A method of restricting network access based on the roles of individual users within an enterprise. RBAC ensures employees can only access information they need to do their jobs and prevents them from accessing information that doesn't pertain to them.

## Governing Policies
All software access and entitlement management at Hearthline Goods is governed by the following corporate policies. It is incumbent upon all employees and managers to be familiar with these documents.

*   **HG-POL-SEC-001: Information Security Policy:** Establishes the framework for protecting the confidentiality, integrity, and availability of company data.
*   **HG-POL-SEC-004: Access Control Policy:** Details the requirements for user provisioning, de-provisioning, and periodic access reviews (ref. ISO/IEC 27001: A.9).
*   **HG-POL-COMP-002: Data Privacy Policy:** Outlines the company's commitment to protecting personal information in accordance with regulations such as the California Consumer Privacy Act (CCPA).
*   **HG-POL-IT-007: Acceptable Use Policy:** Defines the rules for the use of all company-provided technology resources, including software.

In the event of force majeure, business continuity plans may temporarily supersede standard provisioning protocols, but all such actions must be documented and reconciled post-event. - Miles Ortega

# Document Change Log - 2025

| Date | Change Description | Author | Approval Reference |
| :--- | :--- | :--- | :--- |
| 2025-01-15 | Initial publication of the 2025 Software Entitlements Catalog. | Miles Ortega | IT-CR-2024-118 |
| 2025-02-01 | Updated license counts for Zendesk and Tableau based on Q4 2024 procurement. | Ivy Coleman | FIN-CR-2025-003 |
| 2025-02-20 | Added 'Data Scientist' role and associated MATLAB entitlements to the matrix and departmental catalog. | Sofia Greer | TECH-CR-2025-015 |
| 2025-03-05 | Clarified installation method for Adobe Creative Cloud to 'IT Provisioned' for Merchandising roles. | Piper Vaughan | Jira Ticket MKTG-8812 |
| 2025-04-10 | Adjusted alert threshold for Manhattan WMS from 90% to 95% to reflect operational needs. | Ivy Coleman | SC-CR-2025-009 |