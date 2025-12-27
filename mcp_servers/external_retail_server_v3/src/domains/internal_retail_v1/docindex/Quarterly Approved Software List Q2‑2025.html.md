# Hearthline Goods - Quarterly Approved Software List
**Version:** Q2-2025 | **Effective Date:** April 1, 2025

### Document Navigation
*   1. Introduction
*   2. Software Governance at Hearthline Goods
*   3. Approved Software Versions — Quarterly Listing
    *   3.1 MATLAB & Related Toolboxes
*   4. Unsupported and Deprecated Versions
*   5. Exception Request Process
*   6. Roles and Responsibilities
*   7. FAQ & Common Scenarios
*   8. Resources & References
*   9. Revision Log & Next Review Date
*   10. Appendix: Glossary

## 1. Introduction
Welcome to the Q2-2025 approved software list. The main goal here is to keep everyone on the same page about what tech we're using, why we're using it, and how to get it. Think of this as our single source of truth for enterprise software. It helps us keep things secure, stable, and makes sure all our systems can talk to each other without a fuss.

This document covers the major applications and platforms that power our operations, from supply chain to customer experience. We review this list quarterly to ensure it's up-to-date with the latest technology, while also phasing out older software that is past its prime. We will always provide advance notice before any major changes.

To find what you need, just use the navigation links up top. They'll jump you straight to the section you're after.

## 2. Software Governance at Hearthline Goods
All software deployed within the Hearthline Goods environment must be subjected to a formal review and approval process. This mandate ensures adherence to our corporate standards, which are designed to mitigate risk and maintain operational integrity. The approval criteria are non-negotiable and are categorized as follows:

1.  **Security:** The software must meet or exceed our internal security benchmarks, including vulnerability management, data encryption standards, and secure authentication protocols. All applications must support Multi-Factor Authentication (MFA) where applicable.
2.  **Compliance:** The software must be compliant with all relevant regulatory frameworks, including but not limited to the California Consumer Privacy Act (CCPA) (Cal. Civ. Code § 1798.100 et seq.) and Payment Card Industry Data Security Standard (PCI DSS). All data handling must align with our Data Privacy Policy.
3.  **Interoperability:** The software must integrate with our existing technology stack without introducing significant architectural complexity or data silos. Compatibility with our core Enterprise Resource Planning (ERP) and Customer Relationship Management (CRM) systems is paramount.
4.  **Supportability:** The software must be accompanied by a clear support agreement from the vendor, and our internal Technology teams must have the requisite expertise and resources to manage its lifecycle.

Departmental responsibilities for this process are strictly delineated. The Technology department, specifically the Security & Compliance and Platform & Integrations teams, leads the technical evaluation. The Data & Analytics team provides input on data-centric tools, while business units such as Sales and Operations Planning (S&OP) are required to provide a comprehensive business case for any new software requests. In the event of force majeure, emergency approvals may be granted by the CTO, but a retrospective review is mandatory.

> [CHART id='chart-gov-process'] *A horizontal flowchart illustrating the software review and approval process. Steps include: 1. Business Request (via ServiceNow), 2. Initial Triage (Platform Team), 3. Security & Compliance Review, 4. Interoperability Assessment, 5. FP&A Cost Review, 6. Executive Approval/Denial, 7. Procurement & Deployment.* [/CHART]

## 3. Approved Software Versions — Quarterly Listing
This section contains the lists of approved software. We've broken it down by software category to make it easy to find what you're looking for. Each entry specifies the version, its purpose, and the appropriate support contact. If a tool you need is not listed here, do not install it—refer to the Exception Request Process section first.

### 3.1 MATLAB & Related Toolboxes
This section details the approved versions of MATLAB and its associated toolboxes. These tools are primarily used by the Data & Analytics and Merchandising & Planning teams for advanced statistical analysis, demand forecasting, and inventory optimization modeling. The approval process for these specific tools is rigorous due to their computational intensity and licensing complexity.

Please refer to the table below for the current status. Note that "Approved" status indicates the version has passed all security, interoperability, and performance checks. "Not Approved" means the version is currently under review or has been rejected due to identified issues. Do not install or use versions marked as "Not Approved" on company assets.

| Software Name | Version | Approval Status | Approved Platforms | Main Use Cases | Departmental Users | Support Contact |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| MATLAB | R2024a | Not Approved | N/A | Under evaluation for new parallel computing features. | Data & Analytics (Pilot) | IT Helpdesk (Tier 1) |
| MATLAB | R2023b | Approved | Windows 11, macOS 14 (Sonoma) | Demand forecasting models, S&OP data simulation, customer segmentation analysis. | Data & Analytics, Merchandising & Planning | IT Helpdesk (Tier 1) |
| MATLAB | R2023a | Deprecated (End of Support: 09/30/2025) | Windows 10, macOS 13 (Ventura) | Legacy forecasting scripts. Migration to R2023b is mandatory. | Merchandising & Planning | IT Helpdesk (Tier 1) |
| Statistics and Machine Learning Toolbox | R2023b | Approved | Windows 11, macOS 14 (Sonoma) | Classification, regression, clustering, and feature engineering for customer behavior analysis. | Data & Analytics | Data & Analytics Team Lead |
| Optimization Toolbox | R2023b | Approved | Windows 11, macOS 14 (Sonoma) | Supply chain network optimization, freight cost minimization, DC inventory balancing. | Supply Chain, Data & Analytics | Data & Analytics Team Lead |
| Econometrics Toolbox | R2023b | Approved | Windows 11, macOS 14 (Sonoma) | Time-series analysis, pricing elasticity models, market basket analysis. | Merchandising & Planning, Finance | IT Helpdesk (Tier 1) |
| Deep Learning Toolbox | R2023b | Approved (By Exception Only) | Windows 11 (with approved NVIDIA GPU) | Experimental product recommendation engines, image recognition for quality control. | Data & Analytics (R&D) | Director, Data & Analytics |
| Financial Toolbox | R2023b | Not Approved | N/A | Awaiting business case validation from FP&A. | Finance | IT Helpdesk (Tier 1) |
| Image Processing Toolbox | R2023b | Approved | Windows 11, macOS 14 (Sonoma) | Automated quality inspection of product images, digital asset processing. | Ecommerce Operations, Merchandising | IT Helpdesk (Tier 1) |

In summary, the standard approved environment for Q2-2025 is the R2023b release train. All new projects should be initiated using this version. Existing projects on R2023a must be migrated before the end of Q3-2025.

> [CHART id='chart-matlab-usage'] *A stacked bar chart showing the departmental adoption of MATLAB and its toolboxes. The X-axis lists the software (MATLAB R2023b, Statistics Toolbox, Optimization Toolbox). The Y-axis shows the number of active licenses. Each bar is segmented by color, representing different departments: Blue for Data & Analytics, Green for Merchandising & Planning, Orange for Supply Chain.* [/CHART]

## 4. Unsupported and Deprecated Versions
The use of unsupported or deprecated software versions is strictly prohibited. Such versions are defined as those no longer receiving security patches, technical support, or critical updates from the vendor. The continued use of this software introduces unacceptable levels of risk to the organization's data, systems, and reputation (per Information Security Policy IS-POL-002).

Identification of unsupported software on company assets must be performed quarterly by departmental leads in conjunction with Technology asset management scans. Any identified instances must be reported immediately via a ServiceNow ticket for remediation planning. Lifecycle management is a shared responsibility; while the Technology department manages the master list and deployment tools, business units are accountable for planning and executing migrations for their specific applications.

All major software titles are subject to a defined lifecycle. This information is tracked and communicated to ensure adequate time for migration and training. The lifecycle phases are: Full Support, Warning (deprecation announced), Deprecated (migration required), and End-of-Life (use prohibited).

> [CHART id='chart-version-lifecycle'] *A timeline chart showing the lifecycle status for three major software platforms over the next 18 months. Each platform has a horizontal bar divided into colored sections: Green (Full Support), Yellow (Warning), Red (End-of-Life). Key dates for end-of-support are marked with vertical lines.* [/CHART]

## 5. Exception Request Process
If you require software that is not on the approved list, or a specialized toolbox for a project, there is a formal process. A valid business justification is required, and the request must be approved by the appropriate stakeholders. Following these steps ensures that all software is properly tracked and vetted for security and compatibility risks.

### Obligatory Exception Request for MATLAB Toolboxes
For specific, high-impact tools like MATLAB toolboxes not listed as "Approved" for general use, a formal exception request is required. This ensures that specialized, and often costly, software is deployed only where there is a clear, justifiable business need. The process is managed entirely through ServiceNow to ensure auditability and proper workflow.

Step-by-step instructions for submitting an exception via ServiceNow are as follows:

1.  **Navigate to the Service Catalog:** Log in to ServiceNow and go to the main Service Catalog.
2.  **Select the Correct Form:** Choose the "Request New Software or Exception" item. In the form that loads, select the catalog item: **Software Exception**.
3.  **Specify the Product:** In the "Product Name" field, enter: **MATLAB Toolbox**. You must specify which toolbox in the details section (e.g., "Deep Learning Toolbox" or "Financial Toolbox").
4.  **Complete Submission Details:** You must provide comprehensive information in the following fields:
    *   **Business Case:** A detailed explanation of the project or task requiring the toolbox. Describe the business problem and why standard approved tools are insufficient.
    *   **Data/Computation Justification:** Quantify the need. Explain the type and volume of data to be processed and the specific computational functions of the toolbox that are required.
    *   **Security Review:** Acknowledge that you have reviewed the vendor's security documentation. If the software handles sensitive data (e.g., PII or financial data), this must be explicitly stated.
    *   **Cost Center:** Provide the correct departmental cost center code for licensing and support costs. Accuracy in this field is critical as it directly impacts departmental budgets and financial reporting.
5.  **Submit for Approval:** Once the form is complete, submit the request. The approval flow is automatically routed. The request will first go to the **Director, Data & Analytics** for business case validation, followed by the **Security Architecture Lead** for risk assessment.

You can expect an initial response within 3-5 business days. The full approval process may take up to two weeks, depending on the complexity and risk associated with the request. You can track the status of your request at any time within the "My Requests" section of ServiceNow.

### Principles for Managing Exceptions
All granted exceptions shall be documented, time-bound, and subject to periodic review. The principle of least privilege must be applied, ensuring the software is deployed only to the specific users and systems for which the exception was approved. Any exception is considered a managed deviation from standard policy, and the associated risks are formally accepted by the requesting department's director. This acceptance must be recorded in the ServiceNow ticket for audit purposes (IAW CM-POL-004).

## 6. Roles and Responsibilities
The successful governance of enterprise software is contingent upon clearly defined roles. The responsibilities for the processes outlined in this document are assigned as follows. Please make sure all requests are directed to the appropriate contact point to ensure timely processing.

*   **Director, Data & Analytics:** Responsible for the final approval of business cases related to data analysis software, including specialized toolboxes and platforms. Verifies the strategic alignment and analytical justification for exception requests.
*   **Security Architecture Lead:** Accountable for conducting risk assessments on all new software and exception requests. This role provides the final sign-off on security and compliance before any software is approved for deployment.
*   **Technology/Business Unit Liaisons:** Designated points of contact within each department who assist with software lifecycle planning, coordinating upgrades, and providing initial support for department-specific applications.
*   **Finance (FP&A):** Responsible for the review and approval of the financial impact of new software acquisitions, including licensing, support, and implementation costs. All requests with a financial component must be routed through FP&A.

For general process support or technical queries regarding approved software, the initial point of contact should always be the IT Helpdesk via a ServiceNow ticket.

## 7. FAQ & Common Scenarios
**How do I check if the software I'm using is an approved version?**
Check the lists in Section 3 of this document. If it's not there, or your version is listed as deprecated, you'll need to plan an upgrade. If you're still not sure, log a ticket with the IT Helpdesk and they can check for you.

**The list says a new version of my software is approved, but my computer still has the old one. What do I do?**
We usually roll out major upgrades in waves to avoid disruption. Your department lead will be notified of the schedule. If you have an urgent need for the new version, you can request an expedited upgrade through ServiceNow, but you'll need to provide a reason why.

**I need a piece of software that isn't on this list at all. Can I just install it?**
Do not install unapproved software on your work machine, as this is a significant security risk. You must go through the Exception Request Process. This process is in place to protect the company and ensure all software is compatible with our environment.

**My team is planning a project that depends on a specific software version. How do we coordinate with Technology?**
It is best practice to contact your department's Technology Liaison early in the planning stage. They can help you check for any upcoming software changes, plan for necessary upgrades, and ensure you are not impacted by a version being deprecated during your project. Proactive planning can prevent significant delays later.

## 8. Resources & References
For additional information and support, please use the following internal resources. These links provide access to request forms, help articles, and the full text of related company policies.

*   **ServiceNow Portal:** [https://hearthline.service-now.com](https://hearthline.service-now.com) (For all software requests, exceptions, and IT support tickets)
*   **IT Helpdesk Knowledge Base:** [https://kb.hearthlinegoods.com/it](https://kb.hearthlinegoods.com/it) (For self-help guides and troubleshooting)
*   **Information Security Policy (IS-POL-002):** [Link to internal policy document]
*   **Software Procurement Policy (FIN-POL-007):** [Link to internal policy document]

For direct escalation, please contact the lead of the relevant team as defined in the Roles and Responsibilities section.

## 9. Revision Log & Next Review Date
This document is reviewed on a quarterly basis. The following table summarizes the key changes incorporated in the Q2-2025 revision.

| Change Description | Section(s) Affected | Date of Change |
| :--- | :--- | :--- |
| Approved MATLAB version updated to R2023b. R2023a moved to Deprecated status. | 3.1 | April 1, 2025 |
| Added several new approved MATLAB toolboxes (Optimization, Econometrics, Image Processing). | 3.1 | April 1, 2025 |
| Clarified cost center requirement in the exception request process. | 5 | April 1, 2025 |
| General updates to support contacts and links. | 3, 6, 8 | April 1, 2025 |

**Next Scheduled Review:** July 1, 2025

## 10. Appendix: Glossary
**Approval Status**
The current standing of a software version within Hearthline Goods. Statuses include: Approved, Not Approved, Deprecated, End-of-Life.

**CCPA**
California Consumer Privacy Act. A state statute intended to enhance privacy rights and consumer protection for residents of California.

**Deprecated**
A software version that is being phased out. It may still be in use but is no longer recommended for new projects, and a migration plan to a newer version is required.

**End-of-Life (EOL)**
A software version that is no longer supported by the vendor or Hearthline IT. Its use is prohibited due to security and operational risks.

**Exception**
A formal, documented, and time-bound approval to use a piece of software that is not on the standard approved list.

**MFA**
Multi-Factor Authentication. A security process that requires more than one method of authentication from independent categories of credentials to verify a user's identity.

**Platform**
The operating system on which a software application runs (e.g., Windows 11, macOS 14).

**ServiceNow**
Hearthline Goods' internal IT Service Management (ITSM) platform used for logging tickets, making requests, and managing IT workflows.

---
Hearthline Goods Internal Document | Confidential | Page 1