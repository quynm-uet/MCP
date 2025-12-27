# Withholding Updates Tracker: Usage and Maintenance Guide

*Last Updated: 2024-06-28*

---

## I. Worksheet Structure Overview

Kindly note, this workbook is structured to facilitate the systematic tracking of employee state withholding modifications. As per the guidelines, the primary data repository is the worksheet named 'tblWithholdingUpdates'. This sheet is designed for continuous data entry and has been pre-configured to accommodate a significant volume of records, which is to say, more than 200 entries, and it can be extended as our operational needs grow over time.

*— Priya Nair, Vendor Performance Lead*

## II. Table Design and Field Specifications

The main data table, `tblWithholdingUpdates`, is structured with mandatory columns to ensure data integrity. Stepwise, here's the breakdown of each field:

*   **ID**: A unique, auto-incremented integer serving as the primary key for each entry. Ensures row-level uniqueness.
*   **EmployeeID**: The unique identifier from our Human Resources Information System (HRIS), Workday. Format is `HG-XXXXX`.
*   **OldState**: The employee's previous state of tax withholding. Must be a valid 2-letter US state abbreviation.
*   **NewState**: The employee's updated state of tax withholding. Also requires a valid 2-letter US state abbreviation.
*   **SubmittedDate**: A precise timestamp (MM/DD/YYYY HH:mm:ss) that must match the submission time recorded in Workday for audit trail purposes.
*   **Notes**: A free-text field for any relevant context, such as a Workday confirmation number or required follow-up actions.

*— Sofia Greer, Data Engineer*

## III. Data Entry Requirements and Validation

For purposes of maintaining an auditable record for payroll and tax compliance, it is required that all fields be populated for every entry. Null values are not permitted. It is imperative that all columns are completed for each record.

Field validation has been implemented for the `OldState` and `NewState` columns. Entries must conform to the official US 2-letter state code standard; any non-conforming entries will be rejected by the worksheet. Timestamps are to be maintained in the specified format to ensure consistency for reporting and FP&A analysis.

*— Ivy Coleman, Senior Accountant*

## IV. Process Integration and Usage Guidance

The established workflow for this tracker is initiated subsequent to an employee updating their state withholding information within the Workday platform (specifically, via the path Pay → Withholding Elections). The designated HR personnel are then responsible for transcribing this change into the log and validating the accuracy of the data entered. This process ensures that we maintain a parallel, verifiable log that supports our periodic payroll audits and statutory reporting obligations.

*— Priya Nair, Vendor Performance Lead*

## V. Document Maintenance and Security

1.  Access to this document is restricted under the principle of least privilege (PoLP). Only authorized personnel within the HR and Payroll functions are permitted access. Role-Based Access Control (RBAC) policies must be enforced via the document storage platform (e.g., SharePoint).
2.  The data contained herein is classified as Personally Identifiable Information (PII) and is subject to data privacy regulations, including the California Consumer Privacy Act (CCPA). All handling, storage, and transmission of this document must comply with Hearthline Goods' Data Protection Policy (Doc ID: HG-POL-SEC-004).
3.  For version control, it is recommended that at the end of each fiscal year, the active worksheet be archived (e.g., renamed to 'tblWithholdingUpdates_2024') and a new, clean worksheet be created for the upcoming year.

In the event of force majeure, data recovery procedures are outlined in the Business Continuity Plan (BCP).

*— Miles Ortega, Security & Compliance Lead*

## VI. Guidance for Future Updates

To maintain the utility of this tracker, all future updates or additions must adhere to the established data schema. Therefore, do not add or remove columns without prior consultation with the Data & Analytics team. New team members should be directed to this 'Instructions' tab to ensure they follow standard entry practices. The visualization elements on the data and dashboard tabs are driven directly from the table, so data consistency is key to accurate reporting.

*— Sofia Greer, Data Engineer*

---

# Dashboard

> [!NOTE]
> **CHART: Monthly Withholding Change Submissions**
>
> *Line chart illustrating the trend of monthly withholding change submissions over time. The X-axis represents the months, and the Y-axis shows the number of submissions.*

---

# Data: tblWithholdingUpdates

This table tracks all employee state withholding modifications.

| ID | EmployeeID | OldState | NewState | SubmittedDate | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | HG-18361 | TX | CA | 04/11/2023 15:30:12 | Updated W-4 received and filed. |
| 2 | HG-11298 | FL | NY | 08/23/2023 09:05:45 | Employee relocation confirmed via HRBP. |
| 3 | HG-15042 | NV | OR | 01/02/2024 11:22:00 | Workday submission #48151 processed. |
| ... | ... | ... | ... | ... | ... |
| 235 | HG-19872 | OH | NJ | 06/27/2024 16:45:33 | System update verified in payroll preview. |

<br>

**Chart Requirements for this Data Set**

**Purpose:** Visualize the distribution of new state withholding elections across all entries to identify migration or change trends.
**Placement:** Place within the tblWithholdingUpdates worksheet below the data table, ensuring visibility during reporting cycles.
**Description:** Bar or column chart showing counts of NewState occurrences (Y-axis: count, X-axis: US state code).

> [!NOTE]
> **CHART: Distribution of New State Withholding Elections**
>
> *Bar chart showing the distribution of new state withholding elections by US state. The Y-axis lists the state codes, and the X-axis represents the number of employees.*