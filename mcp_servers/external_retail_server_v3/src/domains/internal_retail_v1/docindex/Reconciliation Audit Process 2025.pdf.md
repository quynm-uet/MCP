# Reconciliation Audit Process

## 1. Introduction
This document provides a comprehensive and systematic guide to the corporate card reconciliation audit process at Hearthline Goods for the fiscal year 2025. The primary objective of this process is to ensure that all corporate card transactions are accurately recorded, properly substantiated, and fully compliant with company policy and external regulations. This procedure is designed to maintain the integrity of our financial records, mitigate risk, and provide a clear, auditable trail for all expenditures. Adherence to these guidelines is mandatory for all personnel involved in the financial reconciliation workflow.

The scope of this document applies to all personnel within the Finance department who are engaged in audit, reconciliation, or the management of related documentation. This includes, but is not limited to, staff accountants, financial analysts, and members of the Financial Planning & Analysis (FP&A) team. The procedures outlined herein are also relevant for cross-functional stakeholders in Operations and Merchandising who may be required to provide supporting documentation or clarification for transactions. The process detailed ensures a standardized approach across the organization, which is critical for consistency and efficiency in our financial operations.

> [IMAGE id='IMG-01'] *Illustrative banner image depicting team collaboration on finance documentation. Should show diverse colleagues discussing documents over a shared workspace. The setting is a modern office, and the documents include charts and spreadsheets.* [/IMAGE]

The key compliance drivers for this process are rooted in both internal control objectives and external regulatory requirements. Completeness and accuracy of financial reporting are paramount (Sarbanes-Oxley Act, Section 302). Furthermore, proper documentation and record retention are mandated to ensure compliance with data privacy regulations such as the California Consumer Privacy Act (CCPA) where transactional data may contain personal information. This process is designed to produce verifiable evidence that all expenditures are legitimate, authorized, and correctly categorized, thereby satisfying the requirements of both internal and external auditors. All records must be maintained in a state of audit-readiness at all times.

## 2. Corporate Card Reconciliation Overview
The corporate card program is designed to facilitate necessary business expenditures while maintaining strict financial controls. The reconciliation workflow begins the moment a transaction is posted by the card provider and flows through our expense management system, Concur, before final posting to the General Ledger (GL). It is the responsibility of the cardholder to submit a timely expense report with all required receipts and business justifications. The Finance team's role is to audit these submissions for policy compliance, verify the accuracy of the coding, and reconcile the statement totals. All personnel must understand that any deviation from this flow must be documented as an exception.

Roles and responsibilities are clearly delineated. The cardholder is the primary owner of their transactions. Their direct manager is responsible for the initial review and approval. The Accounting team performs the detailed audit and reconciliation. The FP&A team may be consulted for budget verification on large or unusual expenditures. Compliance provides oversight and guidance on regulatory matters. It is imperative that all stakeholders understand their role in maintaining the integrity of this process. Failure to retain evidence or log exceptions properly can result in significant findings during our annual external audit, which reflects poorly on the entire department's controls.

> [CHART id='CHT-01'] *A simple, clean flowchart showing the step-by-step reconciliation process. It starts with "Cardholder Transaction" and flows to "Manager Approval," "Finance Audit," and a decision point for "Policy Compliant?". If yes, it proceeds to "Post to GL." If no, it flows to "Log Exception" and "Resolution Workflow" before looping back.* [/CHART]

## 3. Audit Exceptions Logging and Workbook Management
This section details the specifics of the exceptions workbook. This is our single source of truth for any transaction that doesn't meet standard policy. To keep our data clean and actionable, we use a centralized Excel workbook hosted on SharePoint. This allows for real-time collaboration and version control. Access is managed via Role-Based Access Control (RBAC), so if you can't open the file, please submit a ticket to IT with your manager's approval. Do not create local copies or alternate versions of this workbook, as that compromises data integrity and creates reconciliation nightmares down the line.

> ### Explicit breakdown of the audit exceptions workbook:
> *   **File Location:** SharePoint Finance Policy Library → Audit → Reconciliation_Audit.xlsx
> *   **Worksheet and Table:** “Exceptions” worksheet, “ExceptionsTable”

Stepwise, updating the workbook is straightforward. First, navigate to the file location. Second, open the workbook in the desktop app for full functionality, especially for filtering and sorting the `ExceptionsTable`. Third, add a new row for each exception, ensuring every column is filled out correctly. Key fields include the transaction date, employee name, amount, a clear description of the issue, and the exception category (e.g., 'Missing Receipt', 'Exceeds Per-Diem', 'Late Submission'). The 'Status' column must be updated as the issue moves toward resolution. In summary, consistent and accurate data entry is critical for tracking and reporting.

### Example Audit Exception Entries
*(Note: This table is for illustrative purposes and may span multiple pages in a printed document.)*

| Exception ID | Transaction Date | Entry Date | Employee | Amount ($) | Category | Description | Status | Resolution Date | Days Outstanding |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| EXC-2025-0112 | 2025-01-08 | 2025-01-15 | Jameson, F. | 145.50 | Missing Receipt | Client dinner at "The Oak Room". Employee states receipt was lost. | Pending Follow-up | | =TODAY()-[Entry Date] |
| EXC-2025-0113 | 2025-01-10 | 2025-01-16 | Chen, L. | 320.00 | Policy Violation | Airfare booked outside of company travel portal (Egencia). Price difference not justified. | Resolved | 2025-01-20 | 4 |
| EXC-2025-0114 | 2025-01-11 | 2025-01-18 | Garcia, M. | 88.15 | Late Submission | Expense report submitted 45 days after transaction date (policy is 30 days). | Closed - Warning Issued | 2025-01-19 | 1 |
| EXC-2025-0201 | 2025-02-03 | 2025-02-10 | Patel, S. | 25.00 | Uncategorized | ATM cash withdrawal without pre-approval for a cash advance. | Pending Manager Approval | | =TODAY()-[Entry Date] |
| EXC-2025-0202 | 2025-02-05 | 2025-02-12 | Williams, T. | 650.78 | Missing Receipt | Hotel folio for stay at "Hotel Eclipse" for vendor summit. Employee is searching for e-receipt. | Pending Follow-up | | =TODAY()-[Entry Date] |

## 4. Receipts Repository: Structure, Path, and Naming Conventions
The management of digital receipts is a critical component of a successful audit. A standardized repository structure ensures that supporting documentation can be located efficiently by any member of the audit team. All receipts must be digitized (scanned or saved as a digital file) and stored in the designated SharePoint library. It is not permissible to store receipts on local drives or in personal cloud storage accounts, as this creates version control issues and violates our data security policies. The structure is hierarchical and must be followed precisely to maintain order.

> ### Stepwise guidance on storing, naming, and retrieving receipts:
> *   **Repository Location:** SharePoint Finance Policy Library/Receipts/<Category>/<requester_user_id>/<yyyy-MM>
> *   **Category definitions:**
>     *   **Lodging:** Hotel folios, Airbnb receipts.
>     *   **Airfare:** Airline ticket confirmations and receipts.
>     *   **Rideshare:** Receipts from services like Uber or Lyft.
>     *   **CashAdvances:** ATM withdrawal receipts or other proof of cash expenditure.
> *   **File naming conventions for key document types:**
>     *   Hotel Folios: `folio_yyyyMMdd_[HotelName].pdf` (e.g., `folio_20250205_HotelEclipse.pdf`)
>     *   Airfare: `airfare_yyyyMMdd_[Airline]_[Confirmation#].pdf` (e.g., `airfare_20250110_Delta_X3B4Z5.pdf`)
>     *   General Receipts: `[VendorName]_yyyyMMdd_[Amount].png` (e.g., `TheOakRoom_20250108_145.50.png`)
>     *   ATM Receipts: `atm_yyyyMMdd_[Amount].jpg` (e.g., `atm_20250203_25.00.jpg`)
> *   **Authorized access and retention:** Access is restricted to Finance and Audit personnel. All records must be retained for a period of 7 years from the end of the fiscal year.

> [IMAGE id='IMG-02'] *Screenshot mockup of a structured SharePoint receipts directory tree. It shows the main "Receipts" folder, with subfolders for "Airfare," "Lodging," etc. Inside "Lodging," there are folders for user IDs like "chenl" and "williams_t". Inside "williams_t" is a folder named "2025-02".* [/IMAGE]

> [IMAGE id='IMG-03'] *An enlarged example of a digital receipt file with a filename overlay. The image is a clear photo of a hotel folio. The overlay text box shows the correct filename: "folio_20250205_HotelEclipse.pdf".* [/IMAGE]

### Procedure for Receipt Submission and Storage
The following steps must be followed for every transaction requiring a receipt:

1.  **Obtain a Digital Copy:** Immediately after a transaction, secure a digital version of the receipt. If a paper receipt is provided, use a scanner or a mobile scanning application (e.g., Microsoft Lens) to create a clear, legible PDF or PNG file. Ensure the entire receipt is captured, including vendor name, date, itemized list, and total amount.
2.  **Name the File Correctly:** Before uploading, rename the digital file according to the precise naming convention outlined above. This step is not optional. Incorrectly named files are difficult to locate and may be treated as missing documentation during an audit. For example, a rideshare receipt from Lyft on January 20, 2025, for $34.10 should be named `Lyft_20250120_34.10.pdf`.
3.  **Navigate to the Correct Folder:** Open the SharePoint Finance Policy Library and navigate to the `Receipts` directory. Select the appropriate category folder (e.g., `Lodging`). Then, find or create a folder with your unique `requester_user_id` (e.g., `zieglerh`). Finally, select the correct year-month folder (e.g., `2025-01`). If a folder for the current month does not exist, you must create it.
4.  **Upload the File:** Upload the correctly named receipt file into the designated `yyyy-MM` folder. Double-check that the upload was successful and the file is visible in the directory.
5.  **Link in Expense Report:** When completing your expense report in Concur, attach the receipt as required by the system. In the description or comment field for the line item, it is best practice to note that the original digital receipt has been archived in SharePoint. This provides a secondary reference point for auditors.
6.  **Retrieval for Audit:** To retrieve a receipt, an auditor will navigate to the same structured path. Using the transaction details from the exceptions workbook or Concur, they can quickly locate the correct folder by category, user, and date, then find the file using the standardized naming convention. This systematic approach eliminates ambiguity and significantly accelerates the audit process.

## 5. Exception Documentation and Evidence Management
After an exception is logged and the corresponding receipt is stored, the next critical step is linking them. We need a clear, unbreakable chain of evidence between the problem logged in the `ExceptionsTable` and the supporting documents in SharePoint. This is best accomplished using hyperlinks. Within the `ExceptionsTable` in the `Reconciliation_Audit.xlsx` workbook, there is a column named 'EvidenceLink'. In this cell, you will paste the direct SharePoint link to the relevant receipt or any other supporting documentation (like an email approval). To get the link, navigate to the file in SharePoint, click the three dots (...) next to the filename, and select 'Copy link'.

This practice is non-negotiable. It allows anyone reviewing the exception log to navigate directly to the evidence with a single click, which is highly efficient. It also serves as our primary control for ensuring that all documented exceptions are substantiated. If an exception is logged without a corresponding, valid link to evidence, it will be flagged for immediate follow-up by the audit lead. Periodic reviews of the workbook will include a check for broken or missing links. Think of it as building an API between our log and our document store—the connection has to be stable and reliable.

> [CHART id='CHT-02'] *A vertical bar chart summarizing annual exception rates for the past three years (2022, 2023, 2024). Each year has two bars: one for "Total Exceptions" (e.g., 450, 510, 480) and one for "Unresolved > 30 Days" (e.g., 35, 25, 15). The Y-axis is "Number of Exceptions" and the X-axis is "Year". The chart shows a trend of decreasing unresolved exceptions.* [/CHART]

> [IMAGE id='IMG-04'] *An annotated screenshot. It shows the Excel `ExceptionsTable` on the left. An arrow points from the 'EvidenceLink' cell for EXC-2025-0202 to a pop-up or browser window on the right, which displays the SharePoint folder containing the file `folio_20250205_HotelEclipse.pdf`. A callout box says: "Paste direct SharePoint link here."* [/IMAGE]

## 6. Audit Compliance and Review Procedures
Internal controls are established to ensure the integrity and reliability of our financial auditing processes. All reconciliation activities must be conducted with objectivity and professional skepticism. The principle of segregation of duties shall be observed; the individual responsible for reconciling a set of transactions cannot be the same individual who approved them. All findings, exceptions, and resolutions must be documented contemporaneously within the official workbook. These controls are subject to periodic testing by the internal audit function, and adherence is mandatory for all Finance personnel (COSO Framework, Principle 12).

Periodic audits of corporate card reconciliations are conducted on a quarterly basis, with a full annual review at the close of the fiscal year. The methodology involves a combination of random sampling and risk-based selection of transactions for detailed review. The Finance team is responsible for performing the initial reconciliation and audit, while the internal audit team (or their designate) performs the independent verification. Unresolved exceptions older than thirty (30) days must be reported to the Controller and the Director of Finance. This escalation process is a critical control to ensure timely resolution and prevent the accumulation of outstanding issues.

> [IMAGE id='IMG-05'] *An image of a completed compliance checklist on a computer screen. The checklist has items like "Receipts stored in correct SharePoint location," "Exceptions linked to evidence," and "Segregation of duties maintained." Each item has a green check mark next to it.* [/IMAGE]

Compliance verification steps include, but are not limited to: confirming that all high-value transactions have corresponding receipts, verifying that exceptions are logged accurately and have a clear path to resolution, and ensuring that record retention policies are being followed (7-year retention). Any identified control deficiencies must be documented and accompanied by a remediation plan. In the event of force majeure or other unforeseen circumstances preventing adherence to these procedures, the Security & Compliance Lead must be notified immediately. All personnel are reminded that failure to comply with these procedures may result in disciplinary action, up to and including termination.

> [IMAGE id='IMG-06'] *A visual diagram of the audit escalation process. It's a flowchart starting with "Exception Identified." An arrow leads to "30 Days - No Resolution," which points to "Automatic Notification to Controller." Another arrow from there leads to "60 Days - No Resolution," which points to "Review by CFO & Head of Audit." The final step is "Corrective Action Plan."* [/IMAGE]

## 7. Reference and Contact Information
For additional details, please consult the following official Hearthline Goods policies, which are available in the SharePoint Finance Policy Library:

*   FIN-POL-001: Travel and Expense Policy
*   FIN-POL-004: Corporate Card Usage and Responsibility
*   IT-POL-015: Data Retention and Archiving

### Points of Contact
To ensure questions are directed to the correct individual, please use the following guide:

*   **For policy questions or clarification on expense eligibility:** Ivy Coleman, Senior Accountant (Finance - Accounting)
*   **For technical issues with SharePoint or the exceptions workbook:** Sofia Greer, Data Engineer (Technology - Data & Analytics)
*   **For questions regarding compliance, data security, or audit escalation:** Miles Ortega, Security & Compliance Lead (Technology)
*   **For general questions about this document or training resources:** Hanna Ziegler, Knowledge Management Lead (Customer Experience)

> [IMAGE id='IMG-07'] *An infographic-style contact card. It shows professional headshots for Ivy Coleman, Sofia Greer, Miles Ortega, and Hanna Ziegler. Below each photo is their name, title, department, and email address. The design is clean and uses Hearthline Goods branding.* [/IMAGE]

## Appendices
### Appendix A: Quick-Reference Checklists
#### Exception Logging Checklist:
*   [ ] Navigate to the correct workbook and worksheet.
*   [ ] Create a new row in the `ExceptionsTable`.
*   [ ] Fill in all required fields (Date, Employee, Amount, etc.).
*   [ ] Select the correct category for the exception.
*   [ ] Write a clear, concise description of the issue.
*   [ ] Set the initial status to 'Pending Follow-up'.
*   [ ] Obtain and paste the SharePoint link to evidence in the 'EvidenceLink' column.

#### Receipts Repository Checklist:
*   [ ] Obtain a clear digital copy of the receipt (PDF, PNG, JPG).
*   [ ] Rename the file using the standard naming convention.
*   [ ] Navigate to the correct SharePoint path: `/Receipts/[Category]/[user_id]/[yyyy-MM]`.
*   [ ] Create month folder if it does not exist.
*   [ ] Upload the file to the correct folder.
*   [ ] Verify the upload was successful.

### Appendix B: Sample Templates and Visuals
For full-page examples of the workbook and repository structure, please refer to the images embedded throughout this document:

*   SharePoint Directory Structure: See [IMAGE id='IMG-02']
*   Correct File Naming Example: See [IMAGE id='IMG-03']
*   Linking Evidence to Workbook: See [IMAGE id='IMG-04']
*   Compliance Checklist Example: See [IMAGE id='IMG-05']

### Appendix C: Additional Resources
The following training materials are available on the company intranet:

*   Video Tutorial: "Navigating the Receipts SharePoint Site"
*   Interactive Module: "Corporate Card Policy Refresher"
*   FAQ: "Common Reconciliation Exceptions and How to Solve Them"

> [CHART id='CHT-03'] *A pie chart visualizing the proportions of exception types from the previous fiscal year (2024). The slices are labeled: "Missing Receipts" (45%), "Policy Violations (e.g., unapproved vendors)" (25%), "Late Submissions" (20%), and "Other (e.g., coding errors)" (10%).* [/CHART]