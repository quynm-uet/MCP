# Internal Reference: Usage Guide for Employment Verification Letter (EV-INC-2025)

## 1. Document Purpose and Scope
### Employment Verification Overview
G'day team. This doc is your go-to guide for the EV-INC-2025 template. Think of it as the official playbook for when an employee needs us to verify their employment and income, usually for a loan or something similar. The whole point is to have one standard way of doing this, so we're all on the same page and providing consistent, accurate information. We'll be using the official Hearthline Goods letterhead to make it legit, which is automatically applied when using the template from the shared drive. It's super important we stick to the script here, not just for consistency, but to keep us right with data privacy rules like the California Consumer Privacy Act (CCPA). No worries, it's all pretty straightforward once you get the hang of it. We've built this guide to make sure we're protecting our employees' sensitive info while still giving lenders what they need in a timely manner.

*(Note from Miles Ortega: Authors are required to periodically review applicable privacy regulations as part of template upkeep. This isn't a set-and-forget job.)*

## 2. Conditions for Use and Data Disclosure
The issuance of an Employment Verification Letter (EV-INC-2025) is contingent upon the strict fulfillment of the following prerequisites. Deviation from these protocols is not permitted and may constitute a compliance violation. The integrity of this process is paramount to safeguarding employee data and mitigating corporate liability. Each step must be documented within the corresponding system of record to ensure a complete audit trail is available upon request from internal audit or external regulatory bodies. Failure to adhere to these conditions will result in process review and potential revocation of access.

1. Verified Employee Consent: A written and signed consent form from the employee must be on file prior to any data disclosure. The consent must explicitly authorize the release of employment and income information to the specified third party.
2. Legitimate Third-Party Request: The request must originate from a verifiable financial institution, lender, or government agency. All requests must be documented and tracked within the designated HR system.
3. Data Disclosure Limitations: The scope of disclosed information is strictly limited. Only the employee's base salary and other explicitly documented, non-variable compensation components may be included. Under no circumstances shall personal identifiers such as Social Security Numbers (SSN), dates of birth, or personal bank account details be released. Unverified variable pay, including but not to limited to performance bonuses or commissions not yet paid out, must be excluded. All pages of the final document must be numbered to ensure document integrity.

## 3. Required Merge Fields: Employment Verification Letter (EV-INC-2025)
To ensure data integrity and successful document generation, the EV-INC-2025 template relies on a specific set of merge fields populated from our Human Resources Information System (HRIS). Stepwise, the process requires careful mapping and validation of these fields. The following list details the required data points, their structure, and expected values. Incorrectly formatted data will cause merge failures, so precision is key. The HRIS is the single source of truth; any data discrepancies identified during this process must be corrected at the source before proceeding with letter generation. This preventative measure is critical for maintaining data consistency across all corporate reporting and external communications.

- Main merge fields:
  - Employee Information Block
    - <<Employee_FullName>>: The employee's full legal name.
      *Validation: Must match the legal name in the HRIS. Do not use nicknames or preferred names unless legally changed.*
      *Example: "Jane A. Doe"*
    - <<Employee_JobTitle>>: The employee's official job title.
      *Validation: Must match the current, approved title in the organizational chart. Avoid internal or working titles.*
      *Example: "Senior Supply Chain Analyst"*
    - <<Employee_StartDate>>: The employee's original hire date.
      *Validation: Format must be Month Day, Year (e.g., "June 1, 2021").*
      *Example: "October 26, 2022"*
  - Employment Status Block
    - <<Employment_Status>>: The current employment classification.
      *Validation: Must be one of the predefined values.*
      *Nested Fields/Values:*
      - Full-time: Indicates a standard work schedule of 40 hours per week.
      - Part-time: Indicates a work schedule of fewer than 40 hours per week.
      - Terminated: To be used only for verification requests received post-employment. Requires inclusion of <<Employment_EndDate>>.
    - <<Employment_EndDate>>: (Conditional) The employee's last day of employment.
      *Validation: Only populated if <<Employment_Status>> is "Terminated". Format must be Month Day, Year.*
  - Pay Details Block
    - <<Pay_BaseAmount>>: The employee's base salary or wage.
      *Validation: Must be a numerical value, formatted as currency (e.g., "$XX,XXX.XX"). This field should not include bonuses, commissions, or other variable pay.*
      *Example: "$75,000.00"*
    - <<Pay_Frequency>>: The cadence at which the base pay is calculated or paid.
      *Validation: Must be one of the predefined values.*
      *Nested Fields/Values:*
      - Annual: For salaried, exempt employees. The <<Pay_BaseAmount>> reflects the total yearly salary.
      - Monthly: Can be used for specific salaried roles.
      - Biweekly: For salaried, non-exempt employees paid every two weeks.
      - Hourly: For non-exempt employees. The <<Pay_BaseAmount>> should reflect the hourly rate.

In summary, each field must be populated with clean, validated data from the source system. Any discrepancies should be resolved by the People & Talent team before generating the letter to ensure accuracy and compliance.

## 4. Merge Fields Distribution Chart
Alright, so you've got the list of fields from Sofia. Now, where do they actually go in the letter? Too easy. We've mapped it all out in a flowchart to make it crystal clear. This should help you see the flow from the header right down to the signature block. It shows how the data moves from the HRIS, through the merge tool, and into the final document sections. Have a squiz at the chart below to get your bearings before you start your first one.

> [CHART id='CH-01'] *A flowchart visually mapping where each merge field appears in the template, starting from header fields (like date and lender address) to the main body (employee name, job title), salary details (base amount, frequency), and closing (HR representative name). Use clear node shapes, arrows, and concise labels; colors should be corporate-compliant.* [/CHART]

Basically, it's all about putting the right info in the right spot. If you're ever in a jam and just need a quick reminder of what fields are in play, here's the cheat sheet.

- Merge fields overview (reference): The merge fields referenced for the Income-Included Employment Verification Letter (EV‑INC‑2025) include employee name, job title, employment start date, employment status, base salary amount, and pay frequency (e.g., annual, monthly, biweekly). These fields are essential for proper document population and validation, aligning with both corporate and lender requirements.

A quick gotcha: make sure you double-check the pay frequency. If you select 'Annual' for an hourly employee, the numbers are going to look pretty wild to the lender. So, just give it a once-over before you send it off. It'll save you a headache later.

## 5. Template Usage Guidelines
The process for utilizing the EV-INC-2025 template must be followed with precision to ensure audit readiness and operational consistency. Y'all need to adhere to the following workflow for every request. This isn't just about getting the letter out the door; it's about creating a defensible record of our actions. Each step is a control point designed to prevent errors and unauthorized disclosures. Diligence in this process is not optional, as it directly impacts our financial and regulatory compliance posture. Please treat each verification as you would a formal financial report.

1. Request Intake & Consent Verification: Log the incoming request from the lender and locate the employee's signed consent form in their digital file. No action is to be taken without a valid, unexpired consent form.
2. Merge Field Population: The authorized HR representative will populate the EV-INC-2025 template using the approved merge tool connected to the HRIS. Manual data entry is strongly discouraged to prevent transcription errors. All figures must tie back to the official payroll general ledger (GL) entries.
3. Review and Approval: A second authorized individual must review the generated letter for accuracy against the source data. This two-person review process is mandatory.
4. Secure Issuance: The final, approved letter is to be converted to a password-protected PDF and transmitted to the lender via a secure, encrypted channel. A copy of the final letter and transmission record must be saved to the employee's file.

For version control, please make sure the filename of the saved copy includes the date of issuance (e.g., EV-INC-2025_JDoe_20250115.pdf). This ensures a clear audit trail.

> [CHART id='CH-02'] *A simple swimlane or process diagram showing sequential steps for creating, reviewing, approving, and issuing the employment verification letter. Lanes for 'Requestor', 'HR Admin', and 'HR Manager'. Clearly mark responsibilities and hand-off points for 'Verify Consent', 'Populate Template', 'Review & Approve', and 'Securely Transmit'.* [/CHART]

## 6. Privacy, Compliance, and Limitations
The release of any employee data is governed by both external regulations and internal Hearthline Goods information governance policies. All personnel involved in the employment verification process are obligated to uphold these standards. The California Consumer Privacy Act (CCPA) grants consumers specific rights regarding their personal information, and our processes are designed to be fully compliant (Cal. Civ. Code § 1798.100 et seq.). Therefore, the principle of data minimization must be applied at all times; only the data explicitly required for the verification purpose shall be disclosed. This is a non-negotiable tenet of our data handling protocol.

This means there is a strict exclusion of any non-required data. As previously stated, this includes sensitive personal identifiers, but also extends to performance reviews, disciplinary actions, or any other subjective or non-financial information. The inclusion of any prohibited content, as outlined in other corporate documentation, is grounds for immediate corrective action. The chart below provides a clear visual demarcation between permitted and prohibited data categories to eliminate ambiguity.

> [CHART id='CH-03'] *A bar or pie chart illustrating the types of employment data permitted versus those strictly prohibited. The 'Permitted' section (larger) includes 'Job Title', 'Start Date', 'Employment Status', and 'Base Salary'. The 'Prohibited' section (smaller) includes 'SSN', 'Date of Birth', 'Performance Data', 'Bank Details', and 'Variable/Unearned Pay'. The chart should reference common regulatory guidelines like CCPA.* [/CHART]

In the event of force majeure or a data security incident, established protocols must be followed. All verification activities must be authorized, traceable, and auditable to withstand regulatory scrutiny. It is the responsibility of the issuing department to ensure these conditions are met for every single transaction.

## 7. Appendix: Frequently Asked Questions
**Q: What if a lender asks for information not included in the template, like projected bonuses?**
A (Ivy Coleman): That request must be politely declined. Our policy, for both accounting and compliance reasons, is to only verify income that has been earned and is documented in our payroll system. Please make sure you use the standard response: 'Hearthline Goods can only verify base salary and does not comment on prospective or variable compensation.' This protects both the company and the employee from misrepresentation.

**Q: The merge field for job title is pulling an old title. How do I fix it?**
A (Sofia Greer): This indicates a data synchronization issue between the HRIS and the employee's current role. Do not manually override the title in the letter. Instead, you must submit a data correction ticket to the People & Talent team. Once the source data in the HRIS is corrected, you can re-run the merge process. This ensures data integrity across all systems.

**Q: I'm getting an error when I try to generate the PDF. What's the deal?**
A (Piper Vaughan): No worries, that happens sometimes. First, check that all the merge fields are filled in—a blank required field can sometimes throw a wobbly. If that's all good, it might be a network permissions thing with the secure folder. Try saving it to your desktop first, then moving it. If you're still stuck, just shoot a message over to the Tech support channel, and we'll get it sorted for you. Too easy.

**Q: An employee has requested a letter for a non-lender, like a landlord or for an immigration application. Can I use this template?**
A (Miles Ortega): A nuanced question. While the template can be adapted, the data disclosure must be re-evaluated based on the principle of least privilege. For a landlord, income verification is relevant. For an immigration application, only employment status and duration may be required. The employee's consent form must be specific to the recipient and the data being shared. Each non-standard request must be reviewed by the Security & Compliance Lead before issuance to ensure it aligns with our data privacy obligations.