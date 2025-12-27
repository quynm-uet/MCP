# Reconciliation Audit

This document is a simplified replica of the `Reconciliation_Audit.xlsx` workbook.

---

# Exceptions

> **Note from Priya Sharma:** Please ensure 'ReviewStatus' is updated promptly as exceptions are actioned. This field drives our reporting dashboard.

| ExceptionID | UserEmail | UserId | TxnId | TxnPostDate | Merchant | Amount | Category | ExceptionType | RequiredDocs | PolicyRef | EvidenceLink | LoggedAt | LoggedBy | Reviewer | ReviewStatus | ReviewNotes | ClosedAt |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| a1b2c3d4-... | john.doe@hearthlinegoods.com | 12345 | ch_abc123... | 03/15/2025 | Delta Airlines | $785.50 | Airfare | PolicyThreshold | E-ticket/itinerary showing passenger, fare, and dates | T&E Policy 2025 - Sec 5.2 (Airfare) | https://hearthline.sharepoint.com/.../1a2b3c4d | 03/17/2025 11:45:10 | ConcurSync | Priya Sharma | Closed | Approved by manager. Policy exception noted. | 03/22/2025 09:30:00 |
| e5f6g7h8-... | jane.smith@hearthlinegoods.com | 67890 | ch_def456... | 04/01/2025 | Starbucks | $12.30 | Meals | MissingReceipt | Summary acceptable with card statement | T&E Policy 2025 - Sec 4.2 (Small Expenses) | https://hearthline.sharepoint.com/.../5e6f7g8h | 04/03/2025 08:22:05 | ConcurSync | David Chen | In Progress | Awaiting user response for receipt. | |
| i9j0k1l2-... | sam.jones@hearthlinegoods.com | 54321 | ch_ghi789... | 04/10/2025 | Marriott Hotels | $350.00 | Lodging | WrongCategory | Itemized hotel folio | T&E Policy 2025 - Sec 5.1 (Lodging) | https://hearthline.sharepoint.com/.../9i0j1k2l | 04/12/2025 16:05:40 | P.Sharma | System.Audit | Open | | |

<br>

### Exception Status Summary:
- **Open:** Count of exceptions with "Open" status
- **In Progress:** Count of exceptions with "In Progress" status
- **Closed:** Count of exceptions with "Closed" status

---

# Exception Reporting

## Exception Summary by Status
| Status | Count |
| :--- | :--- |
| Closed | 158 |
| Open | 45 |
| In Progress | 22 |

## Exception Summary by Category
| Category | Count |
| :--- | :--- |
| Meals | 25 |
| Office Supplies | 24 |
| Airfare | 23 |
| Lodging | 22 |
| ... | ... |

## Visualizations

> **[CHART: Chart-EXC-Status]**
>
> *Visualizes the count of exceptions by ReviewStatus (e.g., Open, In Progress, Closed). This chart helps quickly assess resolution progress.*

> **[CHART: Chart-EXC-Category]**
>
> *Depicts the proportion of exceptions by Category (e.g., Meals, Lodging, etc.), assisting in identifying high-frequency exception types.*

---

# Reference

## Field Definitions

| Field Name | Purpose | Format / Validation Rule |
| :--- | :--- | :--- |
| **ExceptionID** | Unique identifier for the exception record. | GUID (e.g., a1b2c3d4-...). System-generated, read-only. |
| **UserEmail** | Email of the employee who submitted the expense. | Standard email format (user@hearthlinegoods.com). |
| **UserId** | Employee's unique ID in the Concur system. | Numeric string. Used for system cross-referencing. |
| **TxnId** | Unique ID from the corporate card transaction feed. | Alphanumeric string provided by the card issuer. |
| **TxnPostDate** | Date the transaction was officially posted. | MM/DD/YYYY format. |
| **Merchant** | Vendor or merchant name from the transaction. | Text string. |
| **Amount** | Transaction value in USD. | Currency format ($#,##0.00). |
| **Category** | Expense category selected by the user. | Dropdown list mapped from T&E Policy. |
| **ExceptionType** | Reason the transaction was flagged. | Dropdown list (e.g., MissingReceipt, PolicyThreshold). |
| **RequiredDocs** | Documentation needed for compliance. | Text field describing required items (e.g., 'Itemized receipt'). |
| **PolicyRef** | Specific section of the policy that applies. | Text citation (e.g., 'T&E Policy 2025 - Receipt thresholds'). |
| **EvidenceLink** | Link to supporting documents. | Validated hyperlink to SharePoint location. |
| **LoggedAt** | Timestamp when the exception was created. | MM/DD/YYYY HH:MM:SS format. System-generated. |
| **LoggedBy** | System or user that created the record. | Text identifier (e.g., 'ConcurSync'). |
| **Reviewer** | Finance team member assigned to review. | Text (Name or Email). |
| **ReviewStatus** | Current state of the review workflow. | Dropdown list: Open, In Progress, Closed. |
| **ReviewNotes** | Comments from the reviewer on actions taken. | Free-text field for audit trail purposes. |
| **ClosedAt** | Timestamp when the status was set to 'Closed'. | MM/DD/YYYY HH:MM:SS format. System-generated. |

## Maintenance & Archival Procedures

1.  **Quarterly Archival:** At the end of each fiscal quarter, a snapshot of this workbook must be taken.
2.  **Naming Convention:** Save the archived file as 'Reconciliation_Audit_YYYY_QX.xlsx' (e.g., 'Reconciliation_Audit_2025_Q1.xlsx').
3.  **Storage Location:** Upload the archived file to the 'Finance > Audit Archives' SharePoint document library.
4.  **Data Purge:** After archival, all 'Closed' exceptions older than 90 days should be moved from this active workbook to the archive file to maintain performance.
5.  **Data Retention:** All archived audit files must be retained for a minimum of 7 years per the corporate data retention policy.

## References

All procedures and policies referenced in this document are maintained in the corporate SharePoint.

1.  [Reconciliation Audit Process 2025.pdf](https://hearthline.sharepoint.com/sites/Finance/Policies/Reconciliation_Audit_Process_2025.pdf)
2.  [T&E Policy 2025.html](https://hearthline.sharepoint.com/sites/Finance/Policies/T&E_Policy_2025.html)