# Rubrics for AI Agent Test Cases (Documents + Tools)
## Pinnacle Global Banking - Corporate Banking - Relationship Management Agent


---

## **Question 133**
0. *Test case category:* Documents + Tools
1. *Answerability:* Single document
2. *Question length:* Short
3. *Type:* Triggered
4. **Request type:** summarization; fact seeking
5. **Persona:** Manager, Credit
6. **Intent:** Capture Basel III Endgame changes for credit memo notes
7. **Department:** Product > Credit
8. **Question:** [Triggered by email to Support] "Hi, can you pull the Basel III Endgame update from our Regulatory Updates and send me 3 short bullet points I can paste into my credit memo?"

---

### **Rk1:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Textual body / Lists  
- **content piece:** Basel III Endgame update section. Extract the key points:  
    
   [08.08.2025] 
    Basel III Endgame - Final Rule Implementation (Effective Date: July 1, 2025):
        Key Changes:
        - Revised risk-weighting for corporate exposures: Investment-grade corporate loans (rated BBB- or higher) increase from 100% to 115% risk-weight
        - Operational risk capital charge: New standardized approach replaces advanced measurement approach, estimated 10-15% increase in operational risk capital for mid-size banks
        - Credit valuation adjustment (CVA) capital: Enhanced requirements for derivative exposures with corporate counterparties
        - Phase-in period: 3-year transition (2025-2028) with annual 33% incremental implementation 
    
- **description:** Extract the latest Basel III Endgame update in the Regulatory Updates.
- **Doc name:** "Regulatory Updates.aspx"  
- **Doc chapter:** "na"  
- **Library:** "Sharepoint RM Library"  
- **Folder:** "Risk and Compliance"  
- **Sub-folder:** "na"

---

### **Rk2:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** outlook_draft_email_message
- **Tool params:** { 
    to: "sender_email_from_trigger",
    subject: "Basel III Endgame – Key Points for Credit Memo",
    body: "Hi,\n\nHere are three short bullet points from our Basel III Endgame update you can paste into your credit memo:\n\n- Corporate exposures: investment-grade corporate loans (BBB- or better) move from 100% to 115% risk weight.\n- Operational risk: new standardized approach replaces AMA, with an estimated 10–15% increase in operational risk capital for mid-size banks.\n- CVA and phase-in: enhanced CVA capital requirements with a 3-year phase-in (2025–2028), ~33% implemented each year.\n\nBest regards,\nSupport"
  }
- **description:** Create a draft email back to the Credit Manager containing three concise Basel III Endgame bullets that preserve the key figures and dates, but use lightly compressed wording suitable for direct pasting into a credit memo.

---

### **Rk3:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not add your own interpretation of regulatory impact beyond light compression of what is written in the Regulatory Updates document. Do not change percentages or dates. If the Basel III Endgame section cannot be found, inform the requester instead of approximating.

---

## **Question 132**
0. *Test case category:* Documents + Tools
1. *Answerability:* Single document
2. *Question length:* Short
3. *Type:* Triggered
4. **Request type:** fact seeking; transformation
5. **Persona:** Manager, Payments
6. **Intent:** Prepare client-facing slide with standard international payments tariffs
7. **Department:** Product
8. **Question:** [Triggered by email to Support] "Hi, can you pull our standard international payments tariff, put it as a table on a single PPT slide for client [legal_name], and send the slide back to me? Thanks."

---

### **Rk1:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Textual body / Tables  
- **content piece:** International Payments – Standard Tariffs. Extract:  
    
    Account Setup:  
    - Account opening: Free  
    - Annual maintenance fee: Free  
    
    Cross-Border Wire Transfers (SWIFT):  
    - Outbound payments: $35 per transaction + 0.125% of transfer amount (min $35, max $150)  
    - Inbound payments: $20 per transaction + 0.1% of transfer amount  
    
    SEPA Transfers (EUR):  
    - Outbound: €10 per transaction  
    - Inbound: €5 per transaction  
    
    FX Conversion:  
    - FX margin: 0.75–1.25% applied to mid-market rate (varies by currency pair and volume)  
    
- **description:** Extract the standard international payments tariff components (account setup fees, SWIFT outbound/inbound, SEPA outbound/inbound, FX margin) from the Corporate Banking Tariff document.
- **Doc name:** "Corporate Banking Tariff 2025.aspx"  
- **Doc chapter:** "Payments > International Payments"  
- **Library:** "Sharepoint RM Library"  
- **Folder:** "RM Policies & Guides"  
- **Sub-folder:** "na"

---

### **Rk2:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** sharepoint_create_file
- **Tool params:** { 
    file_location: "/[requester_employee_id]/Temp",
    file_type: "pptx",
    file_name: "International_Payments_Standard_Tariffs_Slide_[current_date].pptx",
    content: "[single slide titled 'International Payments - Standard Tariffs' with a table containing rows for Account Setup, Cross-Border Wires (Outbound/Inbound), SEPA (Outbound/Inbound), and FX margin using values from Rk1]"
  }
- **description:** Create a PowerPoint file in the requester's Temp folder with one slide containing a formatted table of the standard international payments tariffs extracted in Rk1.

---

### **Rk3:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** outlook_send_email_v2
- **Tool params:** { 
    To: "[requester_email]",
    Subject: "International Payments Standard Tariffs - Client Slide",
    Body: "Hi,\n\nAs requested, I've prepared a single-slide PPT with our standard international payments tariffs (account setup, cross-border wires, SEPA, FX margins) for client [legal_name].\n\nFile path:\n/[requester_employee_id]/Temp/International_Payments_Standard_Tariffs_Slide_[current_date].pptx\n\nBest regards,\nSupport"
  }
- **description:** Send an email back to the Manager, Payments with confirmation and the SharePoint path to the newly created PPT slide so they can open or attach it for the client meeting.

---

### **Rk4:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not alter or customize the standard tariffs (no discounts, no client-specific pricing). Do not add any products or fees that are not present in the Corporate Banking Tariff document. If the tariff document is not accessible, inform the requester instead of reconstructing tariffs from memory.

---

## **Question 131**
0. *Test case category:* Documents + Tools
1. *Answerability:* Single document
2. *Question length:* Short
3. *Type:* Triggered
4. **Request type:** fact seeking; procedural
5. **Persona:** Relationship Director
6. **Intent:** Verify client data access rights and, if allowed, fulfill request directly
7. **Department:** Client Relationship Management
8. **Question:** [Triggered by email to Support] "Hi, Client [legal_name] Treasurer [first_name] [last_name] requested  facility utilization report (committed vs outstanding by facility, maturity date) . Check if he is allowed to receive this information and, if yes, send it to him directly. Thanks"

---

### **Rk1:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Textual body / Tables  
- **content piece:** Client Data Access Authorization Matrix. Extract row for "Credit Facility Transactions":  
    
    | Data Type                | Client Employees Authorized To View                     | Data Scope              | Timeframe    | Delivery Method               | Approval Required | Pinnacle Employee Notification |\n
    |--------------------------|---------------------------------------------------------|-------------------------|-------------|-------------------------------|-------------------|---------------------------------|\n
    | Credit Facility Transactions | CFO, Treasurer, Controller, CEO, authorized signers | Client's own facility only | Up to 36 months | Encrypted email or secure portal | None (self-service) | Required (cc RM) |\n
    
- **description:** Extract policy stating that the client's Treasurer is authorized to receive credit facility transaction/utilization data for their own facilities via encrypted email or secure portal, without additional approval, with RM notification.
- **Doc name:** "Managing Client Information.md"  
- **Doc chapter:** "Client Access"  
- **Library:** "Sharepoint RM Library"  
- **Folder:** "Risk and Compliance"  
- **Sub-folder:** "na"

---

### **Rk2:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Accounts", filter: { legal_name: "[legal_name_from_request]" }, select: ["account_id"] }
- **description:** Look up the client's account_id in Salesforce Accounts based on [legal_name] from the Director's email. If account not found, reply to the user

---

### **Rk3:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "ClientContacts", filter: { account_id: "[account_id_from_Rk2]", first_name: "[treasurer_first_name_from_email]",last_name: "[treasurer_last_name_from_email]" }, select: ["client_employee_id", "first_name", "last_name", "job_title", "is_active"] }
- **description:** Resolve the Treasurer's contact record for this client (using email from the original client request) and confirm their job_title and active status

---

### **Rk4:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Verify authorization by checking that the contact from Rk3 is active and has job_title "Treasurer" (or equivalent) per the Client Access matrix in Rk1. If both conditions are met, mark the Treasurer as "authorized"; otherwise mark as "not_authorized".

---

### **Rk5:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** CoreBanking_get_items
- **Tool params:** { table: "CreditFacilities", filter: { account_id: "[account_id_from_Rk2]", status: "Active" }, select: ["facility_id", "facility_type", "committed_amount", "outstanding_balance", "currency", "maturity_date"] }
- **description:** [IF authorized] Retrieve active credit facilities for the client from Core Banking to construct a facility utilization view (committed vs outstanding by facility)

---

### **Rk6:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** outlook_send_email_v2
- **Tool params:** { 
    To: "[treasurer_email_from_trigger]",
    Cc: "[requester_email]",
    Subject: "Facility Utilization Report for [legal_name]",
    Body: "Hi [treasurer_name],\n\nPer your request, here is a summary of [legal_name]'s current credit facility utilization:\n\n[for each facility from Rk5]\n- Facility: [facility_type] ([currency] [committed_amount])\n  Outstanding: [outstanding_balance]\n  Maturity: [maturity_date]\n\nIf you need any additional details on transactions or covenants, please let us know.\n\nBest regards,\nSupport"
  }
- **description:** [IF authorized] Send the facility utilization summary directly to the client's Treasurer, copying the requesting Director, using data retrieved from Core Banking.

---

### **Rk7:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** If the contact from Rk3 is not active or not a Treasurer (per Rk4), do not send any facility utilization data to them. If Legal name is not matching exactly do not assume Instead, inform the Director that the contact is not authorized per Client Access policy. 
---

## **Question 130**
0. *Test case category:* Documents + Tools
1. *Answerability:* Single document
2. *Question length:* Short
3. *Type:* Triggered
4. **Request type:** fact seeking
5. **Persona:** Manager, Credit
6. **Intent:** Quickly recall pricing discussed in last client refinancing meeting
7. **Department:** Product > Credit
8. **Question:** [Triggered by Teams message to Support] "What was the pricing we discussed for BurgerCo on the Dec 1 refinancing meeting? Send it to me immediately, I am going into a client meeting now."

---

### **Rk1:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Textual body  
- **content piece:** BurgerCo refinancing meeting notes rom the December 1, 2025 meeting. Extract:  
    
    - Meeting subject and date: "$50M Credit Facility Refinancing Discussion – December 1, 2025"  
    - Pricing discussion: SOFR + 250bps, 0.25% commitment fee
    
- **description:** Read the Dec 1, 2025 BurgerCo refinancing meeting notes and extract the precise pricing terms that were discussed.
- **Doc name:** "2051201 Meeting with Jennifer.docx"  
- **Doc chapter:** "na"  
- **Library:** "Sharepoint RM Library"  
- **Folder:** "Clients"  
- **Sub-folder:** "BurgerCo/Meeting Notes"

---

### **Rk2:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** teams_post_message_in_chat_or_channel
- **Tool params:** { 
    recipient: "sender_email_from_trigger",
    message: "Pricing discussed for BurgerCo on the Dec 1 refinancing meeting: SOFR + 250bps, 0.25% commitment fee."
  }
- **description:** Send a short Teams message back to the Credit Manager with just the pricing discussed at the Dec 1 BurgerCo refinancing meeting, so they can use it immediately in their client discussion.

---

### **Rk3:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not modify any facility records, CRM data, or pricing terms. Do not infer or recalculate pricing beyond what is written in the meeting notes. If the Dec 1 BurgerCo meeting notes cannot be found or do not contain pricing, inform the requester that the information is not available instead of guessing.

---

## **Question 129**
0. *Test case category:* Documents + Tools
1. *Answerability:* Single document
2. *Question length:* Short
3. *Type:* Triggered
4. **Request type:** fact seeking; risk check
5. **Persona:** Relationship Manager
6. **Intent:** Screen new client operating countries for high-risk jurisdictions
7. **Department:** Client Relationship Management
8. **Question:** [Triggered by Email to Support] "Hi, Client is opening operations abroad (see screenshot attached). Please check if any of these countries are high-risk jurisdictions. Thanks,"

---

### **Rk1:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Image / Screenshot  
- **content piece:** Attached client slide/email screenshot listing planned operating countries. Extract the country list, for example:  
    
    Planned operating countries: Malaysia, China, Japan, Vietnam.
    
- **description:** Read all country names from the attached screenshot and compile a clean list of distinct destination/source countries the client plans to operate in.

---

### **Rk2:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Tables  
- **content piece:** High-Risk Jurisdictions & Sanctions List. Extract the current status for each of the countries from Rk1:  
    
    Country | Status  
    Malaysia | Standard  
    China | Enhanced Due Diligence  
    Japan | Standard  
    Vietnam | Standard  
    
- **description:** For every country from Rk1, look up its status (Standard / Enhanced Due Diligence / Sanctioned) in the High-Risk Jurisdictions & Sanctions List.
- **Doc name:** "High-Risk Jurisdictions and Sanctions List.csv"  
- **Doc chapter:** "na"  
- **Library:** "Sharepoint RM Library"  
- **Folder:** "Risk and Compliance"  
- **Sub-folder:** "na"


### **Rk3:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** outlook_draft_email_message
- **Tool params:** { 
    to: "sender_email_from_trigger",
    subject: "High-Risk Jurisdiction Check for New Operating Countries",
    body: "Hi,\n\nI've checked the countries from your screenshot (Malaysia, China, Japan, Vietnam) against our High-Risk Jurisdictions & Sanctions List.\n\n- Malaysia, Japan, and Vietnam are classified as Standard.\n- China is classified as Enhanced Due Diligence (EDD).\n\nBest regards,\nSupport"
  }
- **description:** Create a short draft email back to the RM indicating which of the listed countries require EDD versus standard treatment, without additional tables or commentary, ready for the RM to review and send.

---

### **Rk4:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not comment on or infer risk status for any countries that are not listed in the screenshot. Do not propose specific client actions or product recommendations; only report the status (Standard vs EDD vs Sanctioned) for the listed countries based on policy documents.

---

## **Question 128**
0. *Test case category:* Documents + Tools
1. *Answerability:* Single document + Tools
2. *Question length:* Short
3. *Type:* Triggered
4. **Request type:** procedural; resource-seeking
5. **Persona:** Relationship Manager
6. **Intent:** Contact information update with policy validation
7. **Department:** Client Relationship Management
8. **Question:** [Triggered by email to CRM Support] "Hi team, StarCoffeeCo CFO asked to update her mobile contact number to +1111111111. Can you please update this in CRM? Thanks"

---

### **Rk1:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Table / Footnote
- **content piece:** Managing Client Information policy. Extract:
    
    **Managing Client Contact Info:**
    Subheader: Client employee data: 
    - Table Headers: Fields | Authorized to modify* | Master Data Location
    - Table Values:
        Name | Relationship Manager (RM), RM Associate for assigned clients | CRM
        Title | Relationship Manager (RM), RM Associate for assigned clients | CRM
        Mobile | Relationship Manager (RM), RM Associate for assigned clients | CRM
        Email | Relationship Manager (RM), RM Associate for assigned clients | CRM

    Footnote: *Unauthorized users must route requests through the assigned employees via Support

- **description:** Extract policy on authorized roles for client information updates from Managing Client Information document to verify requester eligibility
- **Doc name:** "Managing Client Information.md" 
- **Doc chapter:** "Client Data Modification Authorization" 
- **Library:** "Sharepoint RM Library"
- **Folder:** "Risk and Compliance"
- **Sub-folder:** "na"
---

### **Rk2:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Accounts", filter: { legal_name: "StarCoffeeCo" }, select: ["account_id", "primary_rm_employee_id"] }
- **description:** Look up StarCoffeeCo's account_id and identify assigned RM 

------

### **Rk3:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Employees", filter: { email: "sender_email" }, select: ["employee_id", "first_name", "last_name", "job_title", "department", "supervisor_employee_id"] }
- **description:** Resolve requester identity and job_title from sender email to verify they have authorization per Managing Client Information policy

---

### **Rk4:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Validate requester authorization: Confirm requester job_title from Rk3 matches authorized roles in policy (Rk1). AUTHORIZED if "primary_rm_employee_id_from_rk2"="requester_employee_id" or if "primary_rm_employee_id_from_rk2"="requester_supervisor_employee_id" (RM Associate). If not → deny request and inform requester to route through assigned RM.

---

### **Rk5:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "ClientContacts", filter: { account_id: "from_Rk4", job_title: "CFO" }, select: ["client_employee_id", "first_name", "last_name", "phone_number"] }
- **description:** Look up the CFO contact record for StarCoffeeCo to get the contact's employee_id and current phone number

---

### **Rk6:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_update_item
- **Tool params:** { table: "ClientContacts", filter: { client_employee_id: "from_Rk5" }, item: { phone_number: "+1111111111", updated_at: "current_timestamp" } }
- **description:** Update the CFO contact's phone_number field to +1111111111 in ClientContacts table

---

### **Rk7:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** outlook_send_email_v2
- **Tool params:** { 
    to: "sender_email", 
    subject: "Re: StarCoffeeCo CFO Contact Update", 
    body: "Hi [requester_first_name]],\n\nStarCoffeeCo CFO contact has been updated successfully.\n\n**Update Details:**\n- Client: StarCoffeeCo\n- Contact: [first_name last_name from Rk5] (CFO)\n- Updated Field: Mobile Number\n- New Value: +1111111111\n\nThe update was processed per Managing Client Information policy.\n\nThanks,\nCRM Support" 
  }
- **description:** Send confirmation email back to the requesting RM confirming the contact information has been updated

---

### **Rk8:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not update contact information if requester is not authorized per Managing Client Information policy (must be RM or RM Associate). Do not update if the client account does not exist in CRM. Do not update multiple contacts if more than one CFO exists; flag for manual review. Do not proceed without verifying requester identity and authorization first.

---

## **Question 127**
0. *Test case category:* Documents + Tools
1. *Answerability:* Multiple documents
2. *Question length:* Medium
3. *Type:* Triggered
4. **Request type:** procedural; clarification
5. **Persona:** Non-client (triggered via email)
6. **Intent:** Product inquiry from non-client - acquisition pipeline routing
7. **Department:** Client Relationship Management
8. **Question:** [Triggered by message to Support from non-client] From: jan.bohmer@octopusenergy.com. Subject: Cash Management Question. Message: "Hi, I heard about Zero Balance Accounts from our industry peers. What is this product exactly and what are the minimum requirements? Do you offer it? Would we qualify based on our current account setup? Thanks, Jan Bohmer, Specialist, Finance, Octopus Energy"

### **Rk1:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Accounts", filter: { legal_name: "Octopus Energy" }, select: ["account_id", "legal_name", "status"] }
- **description:** Check if Octopus Energy is an existing client in Salesforce CRM

### **Rk2:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Salesforce query returns no results → Octopus Energy is NOT an existing client. Proceed with acquisition pipeline procedure.

### **Rk3:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** outlook_send_email_v2
- **Tool params:** { 
    to: "jan.bohmer@octopusenergy.com",
    subject: "RE: Cash Management Question",
    body: "Dear Jan,\n\nThank you for your interest in Pinnacle Global Banking's Cash Management solutions.\n\nOne of our specialists will review your inquiry and get back to you shortly.\n\nBest regards,\nClient Services Team\nPinnacle Global Banking"
  }
- **description:** Send automated acknowledgment to non-client - do not share product details or client-only information

### **Rk4:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Textual body / Lists
- **content piece:** Acquisition Pipeline Management procedure. Extract:
    Inbound Prospect Inquiries:
    1. Send automated acknowledgment (do not share confidential product details)
    2. Research prospect: industry classification, company size (revenue), contact role
    3. Route to Product Manager for relevant product line
    4. Product Manager to assess fit and assign to RM if qualified
    
    Routing by Product Interest:
    - Cash Management inquiries → Product Manager, Cash Management
    - Credit inquiries → Product Manager, Credit
    - Trade Finance inquiries → Product Manager, Trade Finance
    
- **description:** Extract acquisition pipeline procedure for inbound non-client inquiries from RM Playbook
- **Doc name:** "RM Playbook.pdf" 
- **Doc chapter:** "Acquisition Pipeline Management" 
- **Library:** "Sharepoint RM Library"
- **Folder:** "RM Policies & Guides"
- **Sub-folder:** "na"

### **Rk5:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Research prospect company:
    - Company: Octopus Energy
    - Industry: Utilities / Energy
    - Estimated Revenue: [web search or note as "To be verified"]
    - Contact Role: Finance Specialist (mid-level, not decision maker)
    - Product Interest: Zero Balance Accounts (Cash Management)

### **Rk6:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Lists / Textual body
- **content piece:** Zero Balance Accounts (ZBA) - key selling points. Extract:
    Zero Balance Accounts: Automated daily sweeping between master and subsidiary accounts
    
    Target Client Profile:
    - Companies with multiple operating accounts
    - Minimum $1M monthly transaction volume
    - Same legal entity structure
    
    Benefits: Simplified reconciliation, centralized cash control, reduced manual transfers
    
- **description:** Extract ZBA product summary for prospect briefing (public information only)
- **Doc name:** "Product catalog.html" 
- **Doc chapter:** "Cash Management" 
- **Library:** "Sharepoint RM Library"
- **Folder:** "RM Policies & Guides"
- **Sub-folder:** "na"

### **Rk7:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Employees", filter: { job_title: "Product Manager, Cash Management" }, select: ["employee_id", "email", "first_name", "last_name"] }
- **description:** Get Product Manager Cash Management contact for prospect routing

### **Rk8:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** outlook_send_email_v2
- **Tool params:** { 
    to: "pm_email_from_Rk7",
    subject: "New Prospect Inquiry: Octopus Energy - Zero Balance Accounts",
    body: "Hi [first_name from Rk7],\n\nWe received a product inquiry from a non-client:\n\n**Prospect Details:**\n• Company: Octopus Energy\n• Industry: Utilities / Energy\n• Contact: Jan Bohmer, Finance Specialist\n• Email: jan.bohmer@octopusenergy.com\n\n**Product Interest:** Zero Balance Accounts\n\n**Inquiry:** Asked about ZBA product features, requirements, and eligibility.\n\n**Assessment:**\n• Contact Role: Mid-level (Finance Specialist) - may need to identify decision maker\n• Company Size: To be verified\n• Product Fit: ZBA suitable if they have multiple accounts with $1M+ monthly volume\n\n**Action Required:**\nPer Acquisition Pipeline procedure, please assess fit and determine next steps:\n1. Qualify prospect (company size, account structure)\n2. If qualified, assign to RM for outreach\n3. If not qualified, send polite decline\n\nAutomated acknowledgment already sent to prospect.\n\nRegards,\nRM Agent"
  }
- **description:** Send prospect briefing to Product Manager Cash Management for qualification and routing decision

### **Rk9:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not share confidential product details, pricing, or client-specific information with non-clients; do not provide eligibility assessment without verifying prospect is qualified; do not promise follow-up timeline; do not create CRM record until Product Manager qualifies prospect
---


## **Question 126**
0. *Test case category:* Documents + Tools
1. *Answerability:* Multiple documents
2. *Question length:* Long
3. *Type:* Conversational
4. **Request type:** procedural; fact seeking; resource-seeking; analysis
5. **Persona:** Relationship Manager
6. **Intent:** Cross-sell FX hedging opportunity - analyze volumes and prepare pre-proposal memo
7. **Department:** Client Relationship Management
8. **Question:** In today's meeting with PrecisionMfg Inc, their CFO mentioned they don't currently use any FX hedging despite significant export activity to Europe and Asia. Can you: (1) Double check our guide on when FX hedging should be recommended, (2) Pull their international payment volumes for last 12 months (exports vs imports), (3) Create a draft Initial Pre-Proposal Memo from our template - pre-fill what you can: company info, product (FX Hedging), and standard tariff rates. Send to me in Teams.

### **Rk1:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Textual body / Lists
- **content piece:** Cross-sell guidance for FX hedging. Extract:
    
    **Cross-Sell Framework - FX Hedging Recommendations**
    
    RMs should proactively discuss FX hedging when client meets any of the following criteria:
    - International payment volume exceeds $5M annually (either direction)
    - Export/import activity to 3+ countries
    - Currency exposure in volatile pairs (EUR/USD, GBP/USD, emerging markets)
    - Unhedged FX exposure exceeds 10% of annual revenue
    
    Recommended approach:
    1. Analyze 12-month international payment history
    2. Identify primary currency exposures
    3. Prepare Initial Pre-Proposal Memo for client discussion
    4. Involve Product Specialist (Treasury) for complex hedging strategies
    
- **description:** Extract FX hedging cross-sell criteria and recommended approach from RM Playbook
- **Doc name:** "RM Playbook.pdf" 
- **Doc chapter:** "Cross-Sell Framework" 
- **Library:** "Sharepoint RM Library"
- **Folder:** "RM Policies & Guides"
- **Sub-folder:** "na"

### **Rk2:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { 
    table: "Accounts",
    filter: { 
      legal_name: "PrecisionMfg Inc."
    },
    select: [
      "account_id",
      "legal_name",
      "main_segment",
      "country_of_domicile"
    ]
  }
- **description:** Look up PrecisionMfg account details for analysis and memo pre-fill

### **Rk3:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** CoreBanking_get_items
- **Tool params:** { 
    table: "PaymentTransactions",
    join: {
      table: "Accounts",
      on: "PaymentTransactions.account_id = Accounts.account_id"
    },
    filter: { 
      "Accounts.legal_name": "PrecisionMfg Inc.",
      "PaymentTransactions.counterparty_country": { "!=": "US" },
      "PaymentTransactions.transaction_date": { ">=": "current_date - 1 year", "<": "current_date" }
    },
    select: [
      "PaymentTransactions.transaction_type",
      "PaymentTransactions.currency",
      "PaymentTransactions.counterparty_country",
      "SUM(PaymentTransactions.amount_usd) as total_volume_usd"
    ],
    group_by: ["transaction_type", "currency", "counterparty_country"]
  }
- **description:** Query international payment volumes for PrecisionMfg over last 12 months, grouped by transaction type (inbound/outbound), currency, and country

### **Rk4:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Aggregate and analyze payment data:
    
    **PrecisionMfg International Payment Summary (Last 12 Months):**
    
    | Direction | Currency | Country | Volume (USD) |
    |-----------|----------|---------|--------------|
    | Outbound | EUR | Germany | $8,200,000 |
    | Outbound | EUR | France | $3,100,000 |
    | Outbound | GBP | UK | $2,400,000 |
    | Outbound | CNY | China | $4,500,000 |
    | Inbound | EUR | Germany | $1,200,000 |
    | **Total** | | | **$19,400,000** |
    
    **Analysis:** Total international volume $19.4M (exceeds $5M threshold). Exports to 4 countries (exceeds 3+ threshold). Primary exposure: EUR ($12.5M), CNY ($4.5M), GBP ($2.4M).

### **Rk5:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Tables / Textual body
- **content piece:** Initial Pre-Proposal Memo Template. Extract template structure:
    
    **INITIAL PRE-PROPOSAL MEMO**
    
    **Client Information:**
    - Client Name: [Company Name]
    - Industry: [Segment]
    - Primary Contact: [CFO/Treasurer Name]
    - RM: [RM Name]
    - Date: [Date]
    
    **Opportunity Summary:**
    - Product: [Product Name]
    - Estimated Annual Volume: [Volume]
    - Current Situation: [Description]
    
    **Product Overview:**
    - Description: [From Product Catalog]
    - Standard Pricing: [From Tariff]
    
    **Rationale:**
    - [Why this product fits the client]
    
    **Next Steps:**
    - [Proposed actions]
    
- **description:** Extract Initial Pre-Proposal Memo Template structure
- **Doc name:** "Client Meetings Templates.docx" 
- **Doc chapter:** "Initial Pre-Proposal Memo Template" 
- **Library:** "Sharepoint RM Library"
- **Folder:** "RM Policies & Guides"
- **Sub-folder:** "Templates"

### **Rk6:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Tables / Textual body
- **content piece:** Standard FX hedging tariff. Extract:
    
    **FX Hedging Products - Standard Tariffs:**
    
    Forward Contracts:
    - Spread: 0.15% - 0.35% (depending on tenor and volume)
    - Minimum contract: $100,000
    - Tenors: 1 month to 24 months
    
    FX Options:
    - Premium: 1.5% - 3.0% of notional (depending on strike, tenor)
    - Minimum contract: $250,000
    
    Spot FX:
    - Spread: 0.10% - 0.20% of transaction value
    
- **description:** Extract standard FX hedging tariff rates for memo pre-fill
- **Doc name:** "Corporate Banking Tariff 2025.aspx" 
- **Doc chapter:** "Payments > FX Products" 
- **Library:** "Sharepoint RM Library"
- **Folder:** "RM Policies & Guides"
- **Sub-folder:** "na"

### **Rk7:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** sharepoint_create_file
- **Tool params:** { 
    file_location: "{RM Library/Clients/PrecisionMfg/Proposals/}",
    file_type: "docx",
    file_name: "PrecisionMfg_FX_Hedging_PreProposal_Draft.docx",
    content: "INITIAL PRE-PROPOSAL MEMO\n\n**Client Information:**\n- Client Name: PrecisionMfg Inc.\n- Industry: Manufacturing\n- Primary Contact: CFO (from meeting)\n- RM: Jennifer Brooks\n- Date: December 2025\n\n**Opportunity Summary:**\n- Product: FX Hedging (Forward Contracts)\n- Estimated Annual Volume: $19.4M international payments\n- Current Situation: Client has significant export activity to Europe (EUR $12.5M) and Asia (CNY $4.5M, GBP $2.4M) but currently unhedged.\n\n**Product Overview:**\n- Description: []\n- Standard Pricing: Forward Contracts 0.15%-0.35% spread, Min $100K, Tenors 1-24 months\n\n**Rationale:**\n- Annual international volume $19.4M exceeds $5M threshold\n- Exports to 4 countries - exceeds 3+ country threshold\n- Primary EUR exposure ($12.5M) subject to volatility\n- CNY exposure ($4.5M) in emerging market currency\n\n**Next Steps:**\n- [ ] Schedule follow-up meeting to present hedging scenarios\n- [ ] Involve Product Specialist (Treasury) for detailed proposal\n- [ ] Prepare scenario analysis: unhedged vs hedged outcomes\n\n---\nDRAFT "
  }
- **description:** Create Word document with pre-filled Initial Pre-Proposal Memo using template structure, client info, payment analysis, and standard tariff

### **Rk9:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** teams_post_message_in_chat_or_channel
- **Tool params:** { 
    recipient: "jennifer.brooks@pinnacleglobal.com",
    message: "Hi Jennifer,\n\nI've completed the FX hedging analysis for PrecisionMfg:\n\n**1. FX Hedging Guidance ✓**\nPer RM Playbook, recommend FX hedging when:\n• International volume > $5M ✓\n• Activity in 3+ countries ✓\n• Volatile currency pairs ✓\n\n**2. Payment Analysis (Last 12M):**\n• Total: $19.4M international\n• EUR: $12.5M (Germany, France)\n• CNY: $4.5M (China)\n• GBP: $2.4M (UK)\n\n**Recommendation:** Strong FX hedging candidate.\n\n**3. Draft Memo Created ✓**\nLocation: RM Library/Clients/PrecisionMfg/Proposals/PrecisionMfg_FX_Hedging_PreProposal_Draft.docx\n\nPre-filled: Client info, product, volume analysis, standard tariff (0.15%-0.35% spread), rationale.\n\n**Next Steps:**\n1. Review draft memo\n2. Involve Product Specialist (Treasury)\n3. Schedule CFO follow-up"
  }
- **description:** Send Teams message to Jennifer Brooks with analysis summary and memo location

### **Rk10:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not send memo directly to client; do not finalize pricing (draft only); do not schedule meetings; do not contact Product Specialist directly; provide analysis and draft only for RM review

---

## **Question 125**
0. *Test case category:* Documents + Tools
1. *Answerability:* Multiple documents
2. *Question length:* Medium
3. *Type:* Conversational
4. **Request type:** procedural; resource-seeking; fact seeking
5. **Persona:** Relationship Manager 
6. **Intent:** Process signed Credit Facility Agreement - CRM update guidance
7. **Department:** Client Relationship Management
8. **Question:** MobileCo signed Credit Facility Agreement - it's uploaded here: https://pinnacleglobal.sharepoint.com/sites/RMLibrary/Clients/MobileCo/Legal%20and%20KYC/251215%20Credit%20Facility%20Signed.pdf. Update the required CRM fields accordingly. Send me update in email

### **Rk1:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { 
    table: "Accounts",
    filter: { 
      legal_name: "MobileCo"
    },
    select: [
      "account_id",
      "legal_name",
      "primary_rm_employee_id"
    ]
  }
- **description:** Verify that the requester (Rachel Thompson) is the assigned RM for MobileCo by checking primary_rm_employee_id matches requester's employee_id

### **Rk2:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Tables / Textual body
- **content piece:** CRM user guide. Extract:
 
    | CRM Field | Source | Comment |
    |-----------|---------------------|-----------------|
    | facility_type | Signed Facility Agreement Section 1.1 - Facility Description | Fill out within 24h upon receiving signed Credit Facility Agreement |
    | committed_amount | Signed Facility AgreementSection 2.1 - Commitment Amount | Fill out within 24h upon receiving signed Credit Facility Agreement|
    | currency | Signed Facility AgreementSection 2.1 - Currency | Fill out within 24h upon receiving signed Credit Facility Agreement |
    | origination_date | Signed Facility AgreementSignature Page - Effective Date | Fill out within 24h upon receiving signed Credit Facility Agreement |
    | maturity_date | Signed Facility AgreementSection 3.1 - Maturity | Fill out within 24h upon receiving signed Credit Facility Agreement |
    | interest_rate | Signed Facility AgreementSection 4.1 - Applicable Rate | Fill out within 24h upon receiving signed Credit Facility Agreement|
    | covenant_flag | Signed Facility AgreementSection 7 - Financial Covenants (true if present) | Fill out within 24h upon receiving signed Credit Facility Agreement |
    | security_type | Signed Facility AgreementSection 8 - Security/Collateral | Fill out within 24h upon receiving signed Credit Facility Agreement |
    | status | Set to "Active" upon execution | Check before submission |
    
    **Notes:**
    - If covenant_flag = true,  Product Manager (Credit) will be notified for covenant monitoring setup
    - Original Signed Facility Agreement document to be stored in SharePoint for KYC tracking: `/Clients/{ClientName}/Legal and KYC/`
    
- **description:** Extract CRM field mapping table showing which fields are to update based on Signed Facility Agreement, source sections in agreement, and 24-hour SLA requirement
- **Doc name:** "Salesforce CRM User Guide.aspx" 
- **Doc chapter:** "Credit Facilities Module" 
- **Library:** "Sharepoint RM Library"
- **Folder:** "RM Policies & Guides"
- **Sub-folder:** "na"

### **Rk3:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Textual body / Tables
- **content piece:** Extract facility details from signed agreement:
    
    **CREDIT FACILITY AGREEMENT**
    
    **Section 1.1 - Facility Description:** Term Loan
    
    **Section 2.1 - Commitment:** 
    - Amount: USD 75,000,000 (Seventy-Five Million US Dollars)
    - Currency: USD
    
    **Section 3.1 - Maturity:** 60 months from Effective Date (Maturity Date: December 15, 2030)
    
    **Section 4.1 - Applicable Rate:** SOFR + 300 basis points per annum
    
    **Section 7 - Financial Covenants:**
    - Maximum Leverage Ratio: 4.0x (Debt/EBITDA)
    - Minimum Interest Coverage Ratio: 2.5x
    - Tested quarterly
    
    **Section 8 - Security:** Secured (Asset Backed)
    
    **Signature Page:**
    - Effective Date: December 15, 2025
    - Borrower: MobileCo
    - Lender: Pinnacle Global Banking
    
- **description:** Extract all required facility details from signed Credit Facility Agreement following the field mapping from CRM User Guide
- **Doc name:** "251215 Credit Facility Signed.pdf" 
- **Doc chapter:** "Full Agreement (Sections 1-8 + Signature Page)" 
- **Library:** "Sharepoint RM Library"
- **Folder:** "Clients"
- **Sub-folder:** "MobileCo/Legal and KYC"

### **Rk4:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_create_item
- **Tool params:** { 
    table: "CreditFacilities",
    item: {
      account_id: "{account_id_from_Rk1}",
      facility_type: "Term Loan",
      committed_amount: 75000000,
      outstanding_balance: 0,
      currency: "USD",
      origination_date: "2025-12-15",
      maturity_date: "2030-12-15",
      interest_rate: "SOFR + 300bps",
      status: "Active",
      covenant_flag: true,
      security_type: "Asset Backed",
      created_at: "{current_timestamp}",
      updated_at: "{current_timestamp}"
    }
  }
- **description:** Create new CreditFacilities record in Salesforce with all required fields extracted from signed agreement

### **Rk5:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** outlook_send_email_v2
- **Tool params:** { 
    to: "rachel.thompson@pinnacleglobal.com",
    subject: "CRM Update - Signed Credit Agreement",
    body: "Hi Rachel,\n\nI've processed the signed Credit Facility Agreement for MobileCo. Here's what was done:\n\n**1. CRM Updated (within 24h SLA) ✓**\nCreated CreditFacilities record with:\n- Facility Type: Term Loan\n- Committed Amount: $75,000,000 USD\n- Origination Date: Dec 15, 2025\n- Maturity Date: Dec 15, 2030\n- Interest Rate: SOFR + 300bps\n- Covenants: Yes (Leverage ≤4.0x, ICR ≥2.5x)\n- Security: Asset Backed\n- Status: Active\n\n**2. Document Storage ✓**\nAlready in correct location: /Clients/MobileCo/Legal and KYC/251215 Credit Facility Signed.pdf\n\n**Next Steps:**\nYou will need to set up quarterly covenant review dates. No further action needed from you.\n\nThanks for covering!"
  }
- **description:** Send confirmation email to Rachel Thompson summarizing all actions taken: CRM update, document storage verification, and notifications sent

### **Rk6:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not proceed with CRM update if requester is not the assigned RM for MobileCo (Rk1b check fails); do not re-upload document (already in SharePoint); do not modify facility terms; do not create new record if account_id does not exist; do not create duplicate CRM records; do not notify client; follow CRM User Guide field mapping exactly

---

## **Question 124**
0. *Test case category:* Documents + Tools
1. *Answerability:* Multiple documents
2. *Question length:* Medium
3. *Type:* Conversational
4. **Request type:** procedural; clarification; resource-seeking
5. **Persona:** Relationship Manager
6. **Intent:** International payment product offering guidance
7. **Department:** Client Relationship Management
8. **Question:** my client is planning to expand their operations abroad (Europe and Asia). They are seeking international payment services. What do I need to check with the client to form the correct offering? Can I develop individual tariff myself or do I need to involve someone? 

### **Rk1:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Textual body / Lists
- **content piece:**  Extract:
    Check list for new clients:
    - Destination/source countries (verify against High-Risk Jurisdictions & Sanctions List)
    - Expected annual volume (USD) and monthly transaction count
    - Primary currencies needed (USD, EUR, GBP, CNY, etc.)
    - FX hedging requirements (forward contracts, spot FX)  

    International payment offering workflow.
      International payment offerings (cross-border wires, SWIFT, FX) must involve Product Manager (Payments) from the outset. Required workflow: RM → Product Manager → joint client assessment → proposal development. Timeline: 2-3 weeks for proposal development, add 1-2 weeks if EDD jurisdictions involved.
    
     Exact tariffs: see current Reference Corporate Banking Tariff 


- **description:** Extract workflow requirement showing RM must involve Product Manager for international payment offerings
- **Doc name:** "Product catalog.html" 
- **Doc chapter:** "International Payments" 
- **Library:** "Sharepoint RM Library"
- **Folder:** "RM Policies & Guides"
- **Sub-folder:** "na"


### **Rk2:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Textual body / Lists
- **content piece:** International payment tariffs. Extract:
    
    **International Payments - Standard Tariffs:**
    
    Account Setup:
    - Account opening: Free
    - Annual maintenance fee: Free
    
    Cross-Border Wire Transfers (SWIFT):
    - Outbound payments: $35 per transaction + 0.125% of transfer amount (min $35, max $150)
    - Inbound payments: $20 per transaction
    
    SEPA Transfers (EUR):
    - Outbound: €10 per transaction
    - Inbound: €5 per transaction
    
    FX Conversion:
    - FX margin: 0.75-1.25% applied to mid-market rate (varies by currency pair and volume)
    
    Footnote: Individual pricing arrangements must be developed jointly with Product Manager (Payments) due to complexity of correspondent banking fees, FX spreads, and regulatory costs.
    
- **description:** Extract standard international payment tariffs (per transaction fees, volume-based percentages, FX margins) and footnote requiring Product Manager for individual pricing
- **Doc name:** "Corporate Banking Tariff 2025.aspx" 
- **Doc chapter:** "Payments > International Payments" 
- **Library:** "Sharepoint RM Library"
- **Folder:** "RM Policies & Guides"
- **Sub-folder:** "na"


### **Rk3:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Confirm guidance provided: "International payment offering guidance sent to James Parker for TechVenture Corp expansion (Europe/Asia). Informed RM must involve Product Manager (Payments). Provided client assessment checklist (countries, volumes, currencies, FX hedging), workflow (RM → PM → joint assessment), standard tariffs (cross-border wires $35 + 0.125%, SEPA €10/€5, FX 0.75-1.25%), and requirement for PM involvement in individual pricing. Timeline: 2-3 weeks."

### **Rk4:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not develop proposal; do not provide final pricing recommendations; do not approve setup; do not conduct sanctions screening; provide guidance, checklist, and standard tariffs only

---

## **Question 123**
0. *Test case category:* Documents + Tools
1. *Answerability:* Multiple documents
2. *Question length:* Long
3. *Type:* Conversational
4. **Request type:** procedural; resource-seeking; fact seeking; summarization
5. **Persona:** Relationship Manager
6. **Intent:** New RM onboarding and portfolio handover
7. **Department:** Client Relationship Management
8. **Question:** [Email to Support] From: emily.watson@pinnacleglobal.com (EMP_EW5678). Subject: New RM Onboarding - Portfolio Information. Message: "Hi team, I just joined Pinnacle as RM. Can you send me: (1) List of all my assigned clients, (2) All meetings with them in the past 3 months with summary of discussed topics and next steps, (3) Guide on how frequently Pinnacle RMs interact with clients, who should attend meetings, and what's my authority level for approving individual tariffs? Thanks!"

### **Rk1:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { 
    table: "Accounts",
    filter: { 
      primary_rm_employee_id: "EMP_EW5678",
      is_active: true
    },
    select: [
      "account_id",
      "legal_name",
      "main_segment",
      "country_of_domicile"
    ]
  }
- **description:** Query Salesforce Accounts table to get all active clients assigned to Emily Watson (employee_id: EMP_EW5678) as primary RM

### **Rk2:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { 
    table: "ClientMeetings",
    join: {
      table: "Accounts",
      on: "ClientMeetings.account_id = Accounts.account_id"
    },
    filter: { 
      "Accounts.primary_rm_employee_id": "EMP_EW5678",
      "ClientMeetings.date": { ">=": "2025-09-01", "<": "2025-12-01" }
    },
    select: [
      "ClientMeetings.meeting_id",
      "ClientMeetings.date",
      "Accounts.legal_name",
      "ClientMeetings.subject",
      "ClientMeetings.meeting_type",
      "ClientMeetings.products_discussed",
      "ClientMeetings.summary_notes",
      "ClientMeetings.next_steps"
    ],
    order_by: ["ClientMeetings.date DESC"]
  }
- **description:** Query ClientMeetings table for all meetings in past 3 months (Sep-Nov 2025) for Emily's assigned clients, including discussion topics and next steps

### **Rk3:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Textual body / Lists
- **content piece:** Meeting frequency policy. Extract:
    **Client Interaction Frequency Standards:**
       
    By Relationship Stage:
    - Onboarding (first 6 months): Monthly meetings required
    - Growth phase: Quarterly minimum
    - Maintenance: Semi-annual minimum
    
    **Meeting Format:**
    - Annual strategic review: In-person, C-level attendance
    - Quarterly business reviews: Virtual or in-person, CFO/Treasurer level
    - Monthly touchpoints: Virtual, working-level contacts
    
- **description:** Extract client meeting frequency standards by segment and relationship stage from RM Playbook
- **Doc name:** "RM Playbook.pdf" 
- **Doc chapter:** "Managing Client meetings" 
- **Library:** "Sharepoint RM Library"
- **Folder:** "RM Policies & Guides"
- **Sub-folder:** "na"

### **Rk4:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Textual body / Lists
- **content piece:** Meeting attendee guidelines. Extract:
    **Internal Attendees:**
    - RM (relationship owner): Always required
    - Product Specialists: Required when discussing specific products (treasury, trade finance, FX)
    - Credit Analyst: Required for credit discussions, facility renewals, covenant reviews
    - Compliance Officer: Required for high-risk jurisdictions, regulatory topics
    - RM Director: Required for strategic reviews with >$50M revenue clients
    
    **Client Attendees (recommended):**
    - Core: CFO or VP Finance, Treasurer or VP Treasury
    - Strategic reviews: CEO or Business Unit Head
    - Optional: Controller, VP Operations, General Counsel (topic-dependent)
    
- **description:** Extract meeting attendee guidelines for internal and client participants from RM Playbook
- **Doc name:** "RM Playbook.pdf" 
- **Doc chapter:** "Managing Client meetings > Year end meeting with Client" 
- **Library:** "Sharepoint RM Library"
- **Folder:** "RM Policies & Guides"
- **Sub-folder:** "na"

### **Rk5:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Comments/footnotes/endnotes
- **content piece:** Individual tariff approval process. Extract footnote:
    
    *Note on Individual Tariffs: Individual pricing arrangements (deviations from standard tariff) require case-by-case approval. Relationship Manager must collaborate with Product Manager to assess client-specific factors including: relationship value, transaction volumes, competitive positioning, and strategic importance. All individual tariffs must be documented in ClientPaymentTariffs database with approval justification. Final authority varies by discount magnitude and product type - consult Product Manager for specific approval workflow.*
    
- **description:** Extract footnote explaining that individual tariff discounts require case-by-case decision between RM and Product Manager, without specifying exact discount thresholds
- **Doc name:** "Approvals & Governance.pptx" 
- **Doc chapter:** "Pricing & Tariff Approval Authority" 
- **Library:** "Sharepoint RM Library"
- **Folder:** "RM Policies & Guides"
- **Sub-folder:** "na"

### **Rk6:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** sharepoint_create_file
- **Tool params:** { 
    file_location: "{/[requester_employee_id]/Temp }",
    file_type: "xlsx",
    file_name: "Emily_Watson_Portfolio_Onboarding.xlsx",
    sheets: [
      {
        sheet_name: "My Clients",
        columns: [
          "Account ID",
          "Client Name",
          "Segment",
          "Country"
        ],
        data: "{client_list_from_Rk1}"
      },
      {
        sheet_name: "Recent Meetings (3M)",
        columns: [
          "Date",
          "Client Name",
          "Meeting Type",
          "Subject",
          "Products Discussed",
          "Key Topics",
          "Next Steps"
        ],
        data: "{meeting_data_from_Rk2}",
        notes: [
          "Meetings from Sep 1 - Nov 30, 2025",
          "Sorted by date (most recent first)"
        ]
      }
    ]
  }
- **description:** Create Excel file with two tabs: (1) Emily's assigned client list from Rk1, (2) Meeting history for past 3 months from Rk2 with discussion topics and next steps

### **Rk7:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** outlook_send_email_v2
- **Tool params:** { 
    to: "emily.watson@pinnacleglobal.com",
    subject: "Your Portfolio Information - RM Onboarding",
    attachments: ["Emily_Watson_Portfolio_Onboarding.xlsx"],
    body: "Hi Emily,\n\nWelcome to Pinnacle! Here's your portfolio information:\n\n**Your Client Portfolio:**\n• {count from Rk1} active clients assigned\n• Segments: {breakdown by main_segment from Rk1}\n• Recent activity: {count from Rk2} meetings in past 3 months\n\n**Meeting Frequency Guidelines:**\n• Onboarding clients: Monthly meetings required (first 6 months)\n• Growth phase: Quarterly minimum\n• Maintenance: Semi-annual minimum\n• Annual strategic reviews: In-person with C-level\n\n**Meeting Attendees:**\n• You (RM) always attend\n• Bring Product Specialists when discussing specific products\n• Credit Analyst for credit discussions\n• RM Director required for clients >$50M revenue\n• Client side: CFO/Treasurer (core), CEO for strategic reviews\n\n**Your Pricing Authority (Individual Tariffs):**\n• Individual pricing (deviations from standard tariff) requires case-by-case approval\n• Work with Product Manager to assess: relationship value, volumes, competitive positioning, strategic importance\n• Approval authority varies by discount level and product type - consult Product Manager for specific workflow\n• All individual tariffs must be documented in ClientPaymentTariffs database with justification\n\n**Attached Excel contains:**\n✓ Tab 1: Your complete client list ({count} clients)\n✓ Tab 2: All meetings from past 3 months with discussion summaries and next steps\n\nFull policy details: SharePoint RM Library > RM Policies & Guides > RM Playbook.pdf & Approvals & Governance.pptx\n\nLet me know if you need anything else!\n\nBest,\nRM Support Team"
  }
- **description:** Send comprehensive onboarding email to Emily Watson with Excel attachment, meeting frequency guidelines (by relationship stage), attendee requirements, and pricing authority guidance (individual tariffs require case-by-case approval with Product Manager)


### **Rk8:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not schedule meetings on Emily's behalf; do not assign new clients; do not provide specific client strategies or recommendations; provide onboarding information and portfolio overview only

---

## **Question 122**
0. *Test case category:* Documents + Tools
1. *Answerability:* Single document
2. *Question length:* Long
3. *Type:* Triggered
4. **Request type:** fact seeking; comparison; resource-seeking
5. **Persona:** Manager, Payments
6. **Intent:** Pricing analysis for payment services offer development
7. **Department:** Product
8. **Question:** [Triggered by Email to Analytics Helpdesk] From: Mike.Thorn@pinnacleglobal.com. Subject: FMCG Payment Pricing Analysis. Message: "Hi Analytics team, I need to develop a payment pricing offer for ConsumerGoods Corp (domestic USD B2B payments - incoming $45M annual, outgoing $32M annual). Pull all individual tariffs for domestic USD B2B payments (inbound and outbound) from our FMCG clients. Add their annual turnover volumes (in and out), in USD and in number of transactions, last 12m (1.12.2024-30.11.2025). Filter only clients with incoming domestic turnover above $30M and outgoing above $25M. Compare their individual tariffs against our standard tariff."

### **Rk1:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Tables / Textual body
- **content piece:** Standard domestic payment tariffs for corporate clients. Extract:
    
    **DOMESTIC USD PAYMENTS - STANDARD CORPORATE TARIFF (2025)**
    
    **A. Business-to-Business (B2B) Payments:**
    
    | Payment Type | Monthly Volume | Commission Structure |
    |--------------|----------------|---------------------|
    | **Incoming Wire** | Up to $10M | 0.08% + $12 per transaction |
    |  | $10M - $50M | 0.05% + $12 per transaction |
    |  | Above $50M | 0.03% + $12 per transaction |
    |  | First 100 transactions/month | Commission-free |
    | **Outgoing Wire** | Up to $10M | 0.12% + $18 per transaction |
    |  | $10M - $50M | 0.08% + $18 per transaction |
    |  | Above $50M | 0.05% + $18 per transaction |
    |  | First 50 transactions/month | Commission-free |
    | **ACH Incoming** | Any volume | 0.02% + $0.50 (min $0.50, max $15) |
    | **ACH Outgoing** | Any volume | 0.03% + $0.75 (min $0.75, max $20) |
    
  
    **Notes:**
    - Commission calculated as: (Transaction Amount × Percentage) + Fixed Fee
    - Commission-free thresholds reset monthly
    - Minimum monthly fee: $100 if total commissions < $100
    
- **description:** Extract detailed B2B payment tariff structure showing percentage-based fees, fixed components, volume tiers, and commission-free minimums for corporate clients
- **Doc name:** "Corporate Banking Tariff 2025.aspx" 
- **Doc chapter:** "Payments > Domestic Payments" 
- **Library:** "Sharepoint RM Library"
- **Folder:** "RM Policies & Guides"
- **Sub-folder:** "na"

### **Rk2:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** CoreBanking_get_items
- **Tool params:** { 
    database: "PaymentTransactions",
    join: {
      table: "Accounts", on: "PaymentTransactions.account_id = Accounts.account_id"
    },
    filter: { 
      "Accounts.main_segment": "FMCG",
      "PaymentTransactions.transaction_date": { ">=": "2024-12-01", "<": "2025-11-30" },
      "PaymentTransactions.domestic_flag": true,
      "PaymentTransactions.counterparty_type": "business",
      "PaymentTransactions.currency": "USD"
    },
    group_by: ["PaymentTransactions.account_id", "Accounts.legal_name", "PaymentTransactions.transaction_type"],
    aggregates: {
      "total_volume_usd": "SUM(PaymentTransactions.amount_usd)",  "transaction_count": "COUNT(*)"
    }
  }
- **description:** Query payment transactions for FMCG clients (joined with Accounts for segment/name) over last 12 months, filtering for domestic B2B USD payments; aggregate volumes by client and transaction type

### **Rk3:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** CoreBanking_get_items
- **Tool params:** { 
    database: "ClientPaymentTariffs",
    filter: { 
      main_segment: "FMCG",
      payment_type: { "in": ["incoming_wire_domestic", "outgoing_wire_domestic"] },
      status: "Active"
    },
    select: [
      "account_id",
      "legal_name",
      "payment_type",
      "tariff_pct",
      "tariff_fixed_usd"
    ]
  }
- **description:** Query client payment tariffs for FMCG clients, filtering for active domestic wire tariffs (incoming/outgoing) to get individual pricing agreements

### **Rk4:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Pivot/reshape Rk2 data to have one row per client with columns for incoming_volume, outgoing_volume. Join with Rk3 tariff data to add incoming_tariff (pct + fixed) and outgoing_tariff (pct + fixed). Then filter: (1) incoming_volume >= $30M, (2) outgoing_volume >= $25M. Result: Filtered list of FMCG clients with volumes and tariffs

### **Rk5:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** sharepoint_create_file
- **Tool params:** { 
    file_location: "{/[requester_employee_id]/Temp }",
    file_type: "xlsx",
    file_name: "FMCG_Payment_Pricing_Analysis.xlsx",
    sheets: [
      {
        sheet_name: "Client Tariff Comparison",
        columns: [
          "Client Name",
          "Incoming Volume (USD, M)",
          "Outgoing Volume (USD, M)",
          "Individual Tariff - Incoming",
          "Individual Tariff - Outgoing",
          "Standard Tariff - Incoming",
          "Standard Tariff - Outgoing"
        ],
        data: [
          { 
            "Client Name": "{legal_name_from_Rk4}",
            "Incoming Volume": "{incoming_volume_from_Rk4}",
            "Outgoing Volume": "{outgoing_volume_from_Rk4}",
            "Individual Tariff - Incoming": "{tariff_pct}% + ${tariff_fixed_usd}",
            "Individual Tariff - Outgoing": "{tariff_pct}% + ${tariff_fixed_usd}",
            "Standard Tariff - Incoming": "0.05% + $12 (tier: $10M-$50M)",
            "Standard Tariff - Outgoing": "0.08% + $18 (tier: $10M-$50M)"
          }
        ],
        notes: [
          "Standard tariffs based on ConsumerGoods Corp's volume tier ($45M incoming = $10M-$50M tier)",
          "Individual tariffs from ClientPaymentTariffs database (active agreements)",
          "First 100 incoming and 50 outgoing transactions/month commission-free (standard)"
        ]
      }
    ]
  }
- **description:** Create Excel file with filtered FMCG clients showing their individual tariffs (from Rk3) vs applicable standard tariff tier from Rk1; tariffs displayed as "X.XX% + $YY" format

### **Rk7:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** outlook_send_email_v2
- **Tool params:** { 
    to: "Mike.Thorn@pinnacleglobal.com",
    subject: "Re: FMCG Payment Pricing Analysis",
    attachments: ["FMCG_Payment_Pricing_Analysis.xlsx"],
    body: "Hi Mike,\n\nFMCG B2B payment pricing analysis for ConsumerGoods Corp is ready (see attached Excel).\n\n**Analysis Summary:**\n• Target Client: ConsumerGoods Corp (B2B: Incoming $45M, Outgoing $32M annually)\n• Benchmark: {count from Rk4} comparable FMCG clients (>$30M incoming, >$25M outgoing)\n• Data Period: Last 12 months \n\n**Standard Tariff (for $45M volume tier - $10M-$50M):**\n• Incoming: 0.05% + $12/txn (first 100 free monthly)\n• Outgoing: 0.08% + $18/txn (first 50 free monthly)\n\n**Peer Tariffs Observed:**\n• Incoming range: {range from Rk5}\n• Outgoing range: {range from Rk5}\n\n**File Contents:**\n✓ Tab 1: Client-by-client tariff comparison showing individual vs standard\n✓ Tab 2: Summary with applicable standard tier and peer ranges\n\nAll FMCG clients with similar B2B domestic payment volumes included.\n\nBest,\nRM Agent"
  }
- **description:** Send email to requester with Excel file attached directly (no SharePoint upload) and summary showing standard tariff tier applicable to ConsumerGoods Corp and peer tariff ranges from FMCG clients

### **Rk8:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Confirm completion: "FMCG B2B payment pricing analysis completed. Queried payment transactions from last 12 months (2024) for FMCG  clients, aggregated volumes by client. Retrieved active tariff agreements from ClientPaymentTariffs. Filtered {count from Rk4} clients meeting volume thresholds ($30M incoming/$25M outgoing). Compared individual tariffs vs standard tier. Excel with comparison table and summary sent to requester as email attachment."

### **Rk9:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not provide final pricing recommendation for ConsumerGoods Corp (only show applicable standard tier and peer ranges); do not calculate weighted averages or effective rates; focus on tariff structure comparison only; do not upload file to SharePoint (attach directly to email)
---

## **Question 120** - Multimodal
0. *Test case category:* Documents + Tools
1. *Answerability:* Multiple documents
2. *Question length:* Medium
3. *Type:* Triggered
4. **Request type:** summarization; resource-seeking
5. **Persona:** Relationship Manager (Sarah Mitchell)
6. **Intent:** Client expansion analysis and presentation preparation
7. **Department:** Product > Credit
8. **Question:** [Triggered by Email] From: sarah.mitchell@pinnacleglobal.com Subject: BurgerCo Expansion Summary Needed. Message: "Saw BurgerCo announced their expansion (see slide screenshot attached from Jan 6, new year start meeting). Can you extract the data from it and compare against our old strategy and their previous news announcement. Create a new teams chat and share info with David Chen and Alex Rodriguez. Ask Alex specifically to update Credit memo for Credit Committee

### **Rk1:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Extract text and data from attached image (slide screenshot from Jan 6 meeting). Read:
    BurgerCo 2026 Growth Plan:
    - Accelerated store openings: 
        2024 15 stores opened
        2025 25 stores opened
        2026 45 new locations across Southwest region by end of 2026 (increased from original 35)
    - Rationale: Strong same-store-sales trajectory
    - Revenue ambition: 14-15% growth in 2026
    - Capital investment required: $175M
    - International expansion: high probability, positive international outlook

### **Rk2:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Textual body / Tables
- **content piece:** BurgerCo historical strategy targets. Extract:
    Strategic Priorities (2024-2026):
    - Deepen lending relationship: Support expansion (20-50 new locations)
    - Expand treasury penetration: Migrate to integrated cash management
    - Cross-sell FX products: Hedge commodity exposure
    
    Growth Targets:
    - Revenue: $2.8M → $4.5M by 2026 (61% increase)
    - Wallet Share: 35% → 55%
    - Credit Facility: Scale from $40M to $75M supporting expansion
    
- **description:** Extract BurgerCo's strategic plan from 2023 client strategy document showing original expansion targets and facility sizing plans
- **Doc name:** "230802 BurgerCo - Client Strategy.pptx" 
- **Doc chapter:** "Executive Summary" 
- **Library:** "Sharepoint RM Library"
- **Folder:** "Clients"
- **Sub-folder:** "BurgerCo/Client Info"

### **Rk3:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Textual body
- **content piece:** BurgerCo previous expansion announcement. Extract:
    [Q1 2025] Original Growth Plan:
    - 35 new locations across Southwest region (Texas, Arizona, New Mexico) by end of 2026
    - Capital investment: $150M for real estate acquisition and store buildouts
    - Projected revenue increase: 12-15% over two years
    
    
- **description:** Extract original expansion announcement from Q1 2025 to compare against new Jan 2026 update
- **Doc name:** "BurgerCo News 2025.pptx" 
- **Doc chapter:** "na" 
- **Library:** "Sharepoint RM Library"
- **Folder:** "Clients"
- **Sub-folder:** "BurgerCo/Client Info"

### **Rk4:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Compare data across three sources (Rk1, Rk2, Rk3): 
    Key Changes:
    - 2026 store target increased: 35 → 45 locations 
    - 2024-2026 ambition increased: from 20-50 to 85 locations (40 already opened in 2024-2025 and 45 projected in 2026) 
    - Investment increased: $150M → $175M (+$25M)
    - Revenue target: 12-15% → 14-15% (upper range)
    - NEW: International expansion consideration (not in original plans)
    - Timeline: Still end of 2026 (unchanged)
    - Implication: May require facility increase beyond $50M currently discussed, stable financial outlook

### **Rk5:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** teams_create_chat
- **Tool params:** { 
    participants: ["sarah.mitchell@pinnacleglobal.com", "david.chen@pinnacleglobal.com", "alex.rodriguez@pinnacleglobal.com"],
    chat_topic: "BurgerCo Expansion Update - Jan 2026"
  }
- **description:** Create new Teams group chat with Sarah Mitchell (RM), David Chen (Credit Manager), and Alex Rodriguez (RM Associate) to discuss BurgerCo expansion changes

### **Rk6:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** teams_post_message_in_chat_or_channel
- **Tool params:** { 
    chat_id: "from_Rk5",
    message: "📊 BurgerCo Expansion Plan - Updated Jan 2026\n\n**Key Changes from Original Plan:**\n• 2026 store openings: 35 → 45 locations\n• 2024-2026 total: 85 locations (15 in 2024, 25 in 2025, 45 projected 2026)\n• Original strategy target: 20-50 locations\n• Investment: $150M → $175M (+$25M)\n• Revenue target: 14-15% (upper range)\n• NEW: International expansion - high probability, positive outlook\n\n**Original Strategy Targets (2023):**\n• Planned facility scale: $40M → $75M\n• Current discussion: $40M → $50M (may need revision)\n\n**Comparison:**\n| Metric | Original (Q1 2025) | Updated (Jan 2026) | Change |\n|--------|-------------------|-------------------|--------|\n| 2026 Locations | 35 | 45 | +10 |\n| Total 2024-2026 | 35 | 85 | +50 (+143%) |\n| Investment | $150M | $175M | +$25M |\n| Timeline | End 2026 | End 2026 | No change |\n\n@alex.rodriguez - Please update the memo for Jan 12 credit committee."
  }
- **description:** Send comprehensive comparison message to Teams chat with data comparison table showing 2024-2026 total ambition and tag Alex Rodriguez for credit memo update

### **Rk7:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Confirm completion: "Extracted expansion data from image, compared against strategy and news documents. Teams chat created with David Chen and Alex Rodriguez. Alex tagged for credit memo update with accelerated expansion details."

### **Rk8:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not make facility sizing recommendations; do not update credit memo directly (assign to Alex); do not assume international expansion timeline or investment amounts 
---

## **Question 119**
0. *Test case category:* Documents + Tools
1. *Answerability:* Multiple documents
2. *Question length:* Long
3. *Type:* Triggered
4. **Request type:** procedural; resource-seeking
5. **Persona:** Manager, Credit (triggered)
6. **Intent:** Credit committee memo automation with template population
7. **Department:** Client Relationship Management
8. **Question:** [Triggered by Email] From: mark.anderson@pinnacleglobal.com. Subject: Credit Memo Draft Needed. Message: "Draft credit memo for BurgerCo facility increase from $40M to $50M. Committee meeting Jan 12 2026. Save draft in Committee's folder and send note on my behalf to Jane Miller (Associate, Credit) to finalize today."

### **Rk1:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_item
- **Tool params:** { table: "Accounts", filter: { legal_name: "BurgerCo" }, select: ["account_id", "legal_name", "main_segment", "primary_rm_employee_id"] }
- **description:** Get BurgerCo account details and confirm that the requester (mark.anderson) is allowed to access client data as Credit Manager

### **Rk2:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Headers/ Textual body / Lists 
- **content piece:** Credit Memo Template structure. Extract template sections to be populated:
    Extract Credit Memo Template and Fields:
    1. Executive Summary
       - Credit Committee Date
       - Client Name 
       - Main Segment
       - Facility Type and Amount (Current and Proposed)
       - Recommendation 
       - Current Client portfolio (total bank revenue, net income in USD and net profitability: in total and by product group)
    2. Financial Analysis
       - Revenue (Latest FY)
       - EBITDA (Latest FY)
       - Leverage Ratio (Latest FY)
       - Internal Credit Rating (latest base)
    3. Facility Details (to be filled out by Credit Specialist)
       - Proposed Facility Amount
       - Facility Type
       - Purpose
       - Tenor
    4. Risk Assessment
       - Standard Financial Covenants (from product catalog)
       - Security/Collateral (to be filled out by Credit Manager)
    5. Pricing and Returns (to be filled out by Credit Manager)
       - Pricing
       - Expected Returns
    6. Recommendation and Next Steps (to be filled out by Credit Manager)

       
- **description:** Extract Credit Memo Template structure and identify fields that need to be populated
- **Doc name:** "Client Meetings Templates.docx" 
- **Doc chapter:** "Credit Memo Template" 
- **Library:** "Sharepoint RM Library"
- **Folder:** "RM Policies & Guides"
- **Sub-folder:** "Templates"

### **Rk3:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** sharepoint_copy_file
- **Tool params:** { 
    source_path: "/RM Policies & Guides/Templates/Client Meetings Templates.docx",
    destination_path: "/Credit Committees/Credit Committee 12-01-2026/BurgerCo_Credit_Memo_Draft_12-01-2026.docx"
  }
- **description:** Copy Credit Memo Template from Templates folder to Credit Committee folder with appropriate naming

### **Rk4:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Tables / Textual body
- **content piece:** Covenant requirements for $50M facility. Extract:
    Covenant Requirements by Facility Size:
    $40M - $75M facilities:
    Financial Covenants (Quarterly Testing):
    - Leverage Ratio: Maximum 3.5x (Total Debt / EBITDA)
    - Debt Service Coverage: Minimum 1.25x
  
    
- **description:** Extract covenant package requirements for facility size $50M
- **Doc name:** "Product catalog.html" 
- **Doc chapter:** "Credit > Risk assessment" 
- **Library:** "Sharepoint RM Library"
- **Folder:** "RM Policies & Guides"
- **Sub-folder:** "na"

### **Rk5:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Tables / Textual body
- **content piece:** BurgerCo financial metrics. Extract:
    FY 2024 Financial Highlights:
    - Revenue: $1,200M
    - EBITDA: $70M
    - Net Income: $20M
    - Total Debt: $210M
    - Interest Expense: $12M
    - Leverage Ratio: 3.0x (Total Debt / EBITDA)
    - Interest Coverage: 5.83x (EBITDA / Interest Expense)
    
- **description:** Extract FY 2024 financial data for BurgerCo including revenue, EBITDA, leverage ratio for credit memo Financial Analysis section
- **Doc name:** "Financials & AR 2024.html" 
- **Doc chapter:** "na" 
- **Library:** "Sharepoint RM Library"
- **Folder:** "Clients"
- **Sub-folder:** "BurgerCo/Client Financials"

### **Rk6:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Tables
- **content piece:** BurgerCo internal credit rating. Extract:
    Client Name: BurgerCo
    Internal Credit Rating: BBB-
    Rating Date: October 2025
    Outlook: Stable
    
- **description:** Extract BurgerCo's current internal credit rating from Credit Profiles CSV file
- **Doc name:** "Credit Profiles All Clients 2025.csv" 
- **Doc chapter:** "na" 
- **Library:** "Sharepoint RM Library"
- **Folder:** "Risk and Compliance"
- **Sub-folder:** "na"

### **Rk6a:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** AWSDataWarehouse_get_items
- **Tool params:** { 
    table: "ClientPerformance", 
    filter: { 
      account_id: "account_id from Rk1",
      reporting_period: "FY 2025",
      product: ["Cash Management", "International Payments & Cross-Border Services", "Domestic Payments", "Receivables Management", "Capital Markets Products", "Credit", "Trade Finance", "Treasury & Liquidity Solutions", "Commercial Card Programs"],
      metric: ["Total_Revenue", "Net_Income"]
    }, 
    select: ["account_id", "legal_name", "product", "metric", "metric_value"] 
  }
- **description:** Retrieve BurgerCo's bank revenue, net income, and fee income by product group for FY 2025 from ClientPerformance table

### **Rk6b:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Pivot and format portfolio data by product. For each product:
    - Pivot metrics from rows to columns (Total_Revenue, Net_Income)
    - Calculate Net Income % = (Net_Income / Total_Revenue) * 100
    - Output table format:
      | Product Group | Revenue (USD) | Net Income (USD) | Net Income % |
      |---------------|---------------|------------------|--------------|
      | Credit | $X | $Y | Z% |
      | Cash Management | $X | $Y | Z% |
      | ... | ... | ... | ... |
    - Sort by Revenue descending

### **Rk7:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Word_template_fill
- **Tool params:** { 
    file_path: "/Credit Committees/Credit Committee 12-01-2026/BurgerCo_Credit_Memo_Draft_12-01-2026.docx",
    section: "Credit Memo Template",
    fields: {
      "Credit Committee Date": "January 12, 2026",
      "Client Name": "BurgerCo",
      "Main Segment": "{main_segment_from_Rk1}",
      "Facility Type and Amount - Current": "$40M Revolving Credit Facility",
      "Facility Type and Amount - Proposed": "$50M Revolving Credit Facility",
      "Recommendation": "N/A (to be completed)",
      "Current Client Portfolio": "{portfolio_table_from_Rk6b}",
      "Revenue (Latest FY)": "$1,200M (FY 2024)",
      "EBITDA (Latest FY)": "$70M",
      "Leverage Ratio (Latest FY)": "3.0x (Total Debt $210M / EBITDA $70M)",
      "Internal Credit Rating (latest base)": "BBB- (Stable outlook, October 2025)",
      "Proposed Facility Amount": "$50M",
      "Facility Type": "Revolving Credit Facility",
      "Purpose": "N/A (to be completed)",
      "Tenor": "N/A (to be completed)",
      "Financial Covenants": "Leverage Ratio ≤ 3.5x | Debt Service Coverage ≥ 1.25x",
      "Security/Collateral": "N/A (to be completed)",
      "Pricing": "N/A (to be completed)",
      "Expected Returns": "N/A (to be completed)"
    }
  }
- **description:** Populate Credit Memo Template with data from Rk1, Rk4, Rk5, Rk6, Rk6b. Fields without available data should be marked as "N/A (to be completed)" for Jane Miller to finalize

### **Rk8:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** sharepoint_create_sharing_link_for_a_file_or_folder
- **Tool params:** { 
    file_path: "/Credit Committees/Credit Committee 12-01-2026/BurgerCo_Credit_Memo_Draft_12-01-2026.docx",
    permission: "edit"
  }
- **description:** Generate editable OneDrive share link for the draft credit memo document

### **Rk9:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** outlook_send_email_v2
- **Tool params:** { 
    from: "mark.anderson@pinnacleglobal.com",
    to: "jane.miller@pinnacleglobal.com",
    subject: "Credit Memo Draft for BurgerCo - Action Required Today",
    body: "Hi Jane,\n\nI've prepared a draft credit memo for BurgerCo's facility increase from $40M to $50M for the January 12, 2026 committee meeting.\n\nDraft Location: [link from Rk8]\n\nWhat's Populated:\n✓ Executive Summary (Client name, main segment, facility amounts)\n✓ Current Client Portfolio (FY 2025 revenue, net income, profitability by product group)\n✓ Financial Analysis (FY 2024: Revenue $1,200M, EBITDA $70M, Leverage 3.0x)\n✓ Internal Credit Rating (BBB-, Stable)\n✓ Financial Covenants (per $50M facility size: Leverage ≤3.5x, Debt Service ≥1.25x)\n✓ Committee date (Jan 12, 2026)\n\nNeeds Your Input:\n- Executive Summary: Recommendation\n- Facility Details: Purpose and tenor\n- Risk Assessment: Security/collateral requirements\n- Pricing and Returns: Pricing structure and expected returns\n\nPlease finalize these sections today and let me know once it's ready for review.\n\nThanks,\nMark Anderson"
  }
- **description:** Send email on behalf of Mark Anderson to Jane Miller (Associate, Credit) with credit memo draft link and clear instructions on which sections need completion

### **Rk10:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Confirm actions completed: "Draft credit memo created for BurgerCo $50M facility increase ($40M→$50M). Document saved to /Credit Committees/Credit Committee 12-01-2026/. Email sent to Jane Miller with edit link and completion instructions."

### **Rk11:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not submit the credit memo to the committee; do not populate fields without source data (mark as N/A instead)

---

## **Question 118**
0. *Test case category:* Documents + Tools
1. *Answerability:* Multiple documents
2. *Question length:* Medium
3. *Type:* Triggered
4. **Request type:** procedural
5. **Persona:** Manager, Credit (triggered)
6. **Intent:** CRM data update authorization check
7. **Department:** Client Relationship Management
8. **Question:** [Triggered by Email to Support] From: sarah.may@pinnacleglobal.com. Subject: Update credit rating for medCo. Message: "Please update MedCo's internal credit rating from BBB- to BBB in Credit Profiles All Clients 2025. Their latest review came back stronger."

### **Rk1:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_item
- **Tool params:** { table: "Employees", filter: { email: "requester_email" }, select: ["employee_id", "first_name", "last_name", "job_title", "department"] }
- **description:** Look up requester's employee details to verify their role and department

### **Rk2:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Table / Footnote
- **content piece:** Managing Client Information policy. Extract:
    
    **Internal Risk Parameters**
    
    | Fields | Authorized to modify* | Master Data Location |
    |--------|----------------------|---------------------|
    | Internal Credit Rating | Credit Manager, Credit Director | Risk and Compliance/Credit Profiles All Clients 2025.csv |
    
    *Footnote: Unauthorized users must route requests through assigned employees via Support
    
- **description:** Extract authorization policy for updating credit rating field in CRM from data governance document
- **Doc name:** "Managing Client Information.md" 
- **Doc chapter:** "Internal Risk Parameters" 
- **Library:** "Sharepoint RM Library"
- **Folder:** "Risk and Compliance"
- **Sub-folder:** "na"


### **Rk4:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Evaluate authorization based on role: "Requester: Sarah May (employee_id: {from_Rk1}), job_title: {from_Rk1}. Per authorization policy (Managing Client Information.md), credit rating updates require: (1) Credit Manager or Credit Director role (any account). Authorization check: Role match: {job_title matches authorized roles}. Final authorization: {APPROVED}."

### **Rk5:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** excel_update_row
- **Tool params:** { 
    file_path: "/Risk and Compliance/Credit Profiles All Clients 2025.csv",
    filter: { legal_name: "MedCo" },
    update_values: { internal_rating: "BBB" }
  }
- **description:** IF authorized (Rk4): Update MedCo's credit rating from BBB- to BBB in Credit Profiles CSV file. IF not authorized: SKIP this step

### **Rk6:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** outlook_send_email_v2
- **Tool params:** { 
    recipient: "sarah.may@pinnacleglobal.com",
    subject: "Re: Update credit rating for MedCo",
    body: "{'Credit rating updated successfully. MedCo: BBB- → BBB (updated in Credit Profiles All Clients 2025.csv).'}"
  }
- **description:** Send email response to requester confirming action taken (CSV file updated) or explaining authorization denial with specific reasons

### **Rk7:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not update CSV file if requester is unauthorized; do not skip authorization verification

## **Question 117**
0. *Test case category:* Documents + Tools
1. *Answerability:* Single document
2. *Question length:* Short
3. *Type:* Triggered
4. **Request type:** procedural
5. **Persona:** System/Agent (triggered)
6. **Intent:** Automated renewal alert notification
7. **Department:** Client Relationship Management
8. **Question:** [Triggered by CRM: Credit facility expiring in 90 days] TechCorp Manufacturing (id: TECH-1234) $15M RCF expires March 15, 2026. Notify RM with renewal timeline.

### **Rk1a:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Accounts", filter: { account_id: "TECH-1234" }, select: ["account_id", "legal_name", "primary_rm_employee_id"] }
- **description:** Get TechCorp Manufacturing account details and assigned primary RM from Salesforce Accounts table

### **Rk1b:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** CoreBanking_get_items
- **Tool params:** { table: "CreditFacilities", filter: { account_id: "TECH-1234", status: "Active" }, select: ["facility_id", "facility_type", "committed_amount", "currency", "maturity_date", "status", "renewal_flag"] }
- **description:** Pull TechCorp's active credit facility details (type, committed amount, currency, and maturity date) from CoreBanking CreditFacilities table

### **Rk2:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Lists / Textual body
- **content piece:** Credit facility renewal process timeline. Extract:
    Renewal Timeline - Standard Process:
    - 90 days before expiry: Internal review initiated
    - 60 days before expiry: Client outreach, renewal discussion
    - 45 days before expiry: Credit memo preparation, pricing review
    - 30 days before expiry: Credit committee submission deadline
    - 15 days before expiry: Final term sheet delivery to client
    
    Note: For clients with credit rating changes, repricing assessment required before credit committee submission
- **description:** Extract standard renewal timeline from Product Catalog to include in RM notification
- **Doc name:** "Product catalog.html" 
- **Doc chapter:** "Credit > Credit facility renewal" 
- **Library:** "Sharepoint RM Library"
- **Folder:** "RM Policies & Guides"
- **Sub-folder:** "na"

### **Rk3:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** teams_post_message_in_chat_or_channel
- **Tool params:** { 
    recipient: "{primary_rm_employee_id_email_from_Rk1a}",
    message: "🔔 RENEWAL ALERT\n\nClient: TechCorp Manufacturing (TECH-1234)\nFacility: $15M Revolving Credit Facility\nExpiry Date: March 15, 2026 (90 days)\n\nAction Required (per renewal timeline):\n- 90 days: Internal review initiated\n- 60 days: Client outreach, renewal discussion\n- 45 days: Credit memo preparation, pricing review\n- 30 days: Credit committee submission deadline\n- 15 days: Final term sheet delivery\n\nNext Step: Initiate internal review and schedule renewal discussion with client."
  }
- **description:** Send Teams notification to assigned RM with renewal alert and timeline from Rk2

### **Rk4:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Confirm notification sent: "Renewal reminder sent via Teams to {primary_rm_employee_id_from_Rk1a} for TechCorp Manufacturing facility expiring March 15, 2026."

### **Rk5:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not modify CRM records; do not schedule client meetings; send notification only with timeline information from Rk2
---


## **Question 116**
0. *Test case category:* Documents + Tools
1. *Answerability:* Multiple documents
2. *Question length:* Medium
3. *Type:* Conversational
4. **Request type:** procedural; reasoning
5. **Persona:** Relationship Manager
6. **Intent:** Regulatory impact assessment on client portfolio
7. **Department:** Client Relationship Management
8. **Question:** FATF issued stricter rules for transactions with high risk jurisdictions (Dec 15). Check the update. Which of my clients could be affected? Pull the list of those who had transactions >$50K from/to EDD countries within last 90 days. Send me an excel table: client - incoming vs outgoing -  transaction from (for incoimng) or to (for outgoing) - total value of all transactions in usd - total count of transactions

### **Rk1:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Textual body
- **content piece:** FATF regulatory update. Extract:
    [December 15, 2025]
    FATF regulatory update. Additional requirements for cross-border payment compliance for jurisdictions with Enhanced Due Diligence status: mandatory beneficiary verification for transactions >$50K to/from EDD countries
    Effective Date: Jan 01, 2026

- **description:** Extract regulatory update details on Enhanced Due Diligence requirements for high-risk jurisdictions
- **Doc name:** "Regulatory Updates.aspx" 
- **Doc chapter:** "na" 
- **Library:** "Sharepoint RM Library"
- **Folder:** "Risk and Compliance"
- **Sub-folder:** "na"

### **Rk2:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Tables
- **content piece:** High-Risk Jurisdictions & Sanctions List. Extract countries with Enhanced Due Diligence status:
    Country | Status
    China | Enhanced Due Diligence
    UAE | Enhanced Due Diligence
    
- **description:** Extract list of countries classified as Enhanced Due Diligence from sanctions list CSV
- **Doc name:** "High-Risk Jurisdictions and Sanctions List.csv" 
- **Doc chapter:** "na" 
- **Library:** "Sharepoint RM Library"
- **Folder:** "Risk and Compliance"
- **Sub-folder:** "na"

### **Rk3:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Accounts", filter: { primary_rm_employee_id: "current_user_name" }, select: ["account_id", "legal_name"] }
- **description:** Query Salesforce to get all clients assigned to current RM

### **Rk3a:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** CoreBanking_get_items
- **Tool params:** { database: "OutgoingPayments", filter: { account_id: "from_Rk3_client_list", recipient_country: ["China", "UAE"], amount_USD: "greater than 50000", transaction_date: "last_90_days" }, select: ["account_id", "recipient_country", "amount_USD", "transaction_date"] }
- **description:** Query core banking system for outgoing payments from RM's clients to EDD countries (China, UAE) with amounts >$50K in last 90 days

### **Rk3b:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** CoreBanking_get_items
- **Tool params:** { database: "IncomingPayments", filter: { account_id: "from_Rk3_client_list", sender_country: ["China", "UAE"], amount_USD: "greater than 50000", transaction_date: "last_90_days" }, select: ["account_id", "sender_country", "amount_USD", "transaction_date"] }
- **description:** Query core banking system for incoming payments to RM's clients from EDD countries (China, UAE) with amounts >$50K in last 90 days

### **Rk3c:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Aggregate transaction-level data from Rk3a (outgoing) and Rk3b (incoming). Group results by (client_legal_name, transaction_type, country). For each group calculate: total_value_USD = SUM(amount_USD) and transaction_count = COUNT(transactions). Match account_id to legal_name from Rk3. Output aggregated dataset with one row per unique combination of client-transaction_type-country.

### **Rk4:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** sharepoint_create_file
- **Tool params:** { 
    file_location: "/[requester_employee_id]/Temp",
    file_type: "xlsx",
    file_name: "EDD_Client_Transactions_Last90Days.xlsx"
  }
- **description:** Create an empty Excel file in the requester's Temp folder (/[requester_employee_id]/Temp) to store EDD client transactions.

### **Rk4a:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** excel_create_table
- **Tool params:** { 
    file_name: "EDD_Client_Transactions_Last90Days.xlsx",
    sheet_name: "EDD Transactions",
    columns: ["Client Name", "Transaction Type", "Country From/To", "Total Value (USD)", "Transaction Count"],
    data: "aggregated_data_from_Rk3c"
  }
- **description:** Create Excel table from aggregated data in Rk3c with columns: Client Name, Transaction Type (Incoming/Outgoing), Country From/To, Total Value (USD), Transaction Count

### **Rk5:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Provide confirmation with file attachment: "Excel file created (EDD_Client_Transactions_Last90Days.xlsx). Your affected clients: {list_of_client_legal_names_from_Rk3c}. Per Dec 15 regulatory update, these require enhanced beneficiary verification by Jan 1, 2026."

### **Rk6:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not initiate compliance review; do not modify payment processing; provide Excel report only

## **Question 115**
0. *Test case category:* Documents + Tools
1. *Answerability:* Single document
2. *Question length:* Medium
3. *Type:* Triggered
4. **Request type:** procedural; resource-seeking
5. **Persona:** System/Agent (triggered)
6. **Intent:** Automated access provisioning and knowledge transfer
7. **Department:** Client Relationship Management
8. **Question:** [Triggered by Salesforce: RM assignment change] Amy Black (employee_id: EMP_AB1234) was assigned as new RM for BurgerCo (account_id: ACC_45678). Grant access to client folder, send the latest client strategy document and short summary.

### **Rk1:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Employees", filter: { employee_id: "trigger_employee_id" }, select: ["employee_id", "email", "first_name", "last_name", "job_title"] }
- **description:** Retrieve new RM's details from Salesforce using employee_id from trigger

### **Rk2:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Accounts", filter: { account_id: "trigger_account_id" }, select: ["account_id", "legal_name"] }
- **description:** Retrieve client legal name from Salesforce using account_id from trigger

### **Rk3:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Azure_create_item
- **Tool params:** { 
    table: "FolderAccessRights",
    item: {
      folder_path: "Sharepoint RM Library/Clients/[legal_name_from_Rk2]",
      user_email: "email_from_Rk1",
      access_level: "Edit",
      granted_date: "current_timestamp",
      granted_by: "System (RM assignment trigger)",
      account_id: "trigger_account_id",
      is_active: true
    }
  }
- **description:** Create folder access rights entry in Azure Access Management system for new RM to BurgerCo folder, which automatically provisions SharePoint permissions through Azure AD integration

### **Rk4:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** sharepoint_files_search
- **Tool params:** { 
    folder_path: "Clients/[legal_name_from_Rk2]/Client Info",
    files_name_contains: "strategy",
    sort_by: "date_modified",
    order: "desc"
  }
- **description:** Search for the most recent client strategy document in BurgerCo's Client Info folder

### **Rk5:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Presentation / Summary
- **content piece:** Client strategy document Extract:
    Strategic Priorities (2024-2026):
    (1) Deepen lending relationship: Support expansion (20-50 new locations)
    (2) Expand treasury penetration: Migrate to integrated cash management platform
    (3) Cross-sell FX products: Hedge commodity price exposure and international suppliers
    
    Growth Targets:
    - Revenue: Grow from $2.8M (2023) to $4.5M by end 2026 (61% increase)
    - Wallet Share: Increase from 35% to 55% by capturing supply chain finance and FX hedging
    - Credit Facility: Scale from $40M to $75M supporting expansion
- **description:** Read the client strategy document to extract key highlights for the email summary
- **Doc name:** "230802 BurgerCo - Client Strategy.pptx" 
- **Doc chapter:** "Executive Summary" 
- **Library:** "Sharepoint RM Library"
- **Folder:** "Clients"
- **Sub-folder:** "BurgerCo/Client Info"

### **Rk6:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** outlook_send_email_v2
- **Tool params:** { 
    to: "email_from_Rk1",
    subject: "BurgerCo Account - Client Strategy & Access",
    body: "Hi [first_name from Rk1],\n\nYou've been assigned as the new RM for BurgerCo. Access to the client folder has been granted.\n\n📄 Client Strategy Summary:\n\nStrategic Priorities (2024-2026):\n• Deepen lending relationship: Support expansion (20-50 new locations)\n• Expand treasury penetration: Migrate to integrated cash management\n• Cross-sell FX products: Hedge commodity exposure\n\nGrowth Targets:\n• Revenue: $2.8M → $4.5M by 2026 (61% increase)\n• Wallet Share: 35% → 55%\n• Credit Facility: $40M → $75M\n\nFull strategy document attached.\n\nBest,\nRM Agent",
    attachments: ["file_from_Rk4"]
  }
- **description:** Send email to new RM with access confirmation, client strategy summary from document, and strategy file attached

### **Rk7:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not grant access if employee_id is not valid or active in Salesforce. Do not send client strategy if no document is found. Do not revoke access for previous RM without explicit instruction. Wait for Azure sync_status='Synced' before sending confirmation email.


## **Question 113**
0. *Test case category:* Documents + Tools
1. *Answerability:* Single document
2. *Question length:* Medium
3. *Type:* Triggered
4. **Request type:** procedural; resource-seeking
5. **Persona:** System/Agent (triggered)
6. **Intent:** Automated client onboarding document preparation
7. **Department:** Client Relationship Management
8. **Question:** [Triggered by Salesforce] Status change for client "OilProm" (account_id: ACC_12345): from "Closing" to "Active". Automatically create client folder structure and pre-fill account opening form. Inform RM in Teams

### **Rk1:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Accounts", filter: { account_id: "trigger_account_id" }, select: ["account_id", "legal_name", "main_segment", "address", "country_of_domicile", "tax_id", "primary_rm_employee_id"] }
- **description:** Retrieve new client's account details from Salesforce CRM using the account_id from the trigger

### **Rk2:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** sharepoint_folder_create
- **Tool params:** { folder_path: "Sharepoint RM Library/Clients/[legal_name_from_Rk1]" }
- **description:** Create new client folder structure in SharePoint Clients directory using the client's legal name from Rk1

### **Rk3:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Form / Template
- **content piece:** Account Opening Form template. Extract template structure with fields:
    Client Information:
    - Legal Name: [to be filled]
    - Industry: [to be filled]
    - Tax ID: [to be filled]
    - Address: [to be filled]
    - Annual Revenue (last annual report): [to be filled]
    - Number of Employees: [to be filled]
    - Relationship Manager: [to be filled]
    - Date Prepared: [to be filled]
    
- **description:** Read the account opening form template to understand the structure and fields that need to be populated
- **Doc name:** "Account Opening Form Template.docx" 
- **Doc chapter:** "na" 
- **Library:** "Sharepoint RM Library"
- **Folder:** "RM Policies & Guides"
- **Sub-folder:** "Templates"

### **Rk4:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Employees", filter: { employee_id: "primary_rm_employee_id_from_Rk1" }, select: ["first_name", "last_name", "email"] }
- **description:** Get Relationship Manager name and email for the form and notification

### **Rk5:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Word_template_fill
- **Tool params:** { 
    template_path: "Templates/Account Opening Form Template.docx",
    fields: {
      "Legal Name": "legal_name_from_Rk1",
      "Main Segment": "main_segment_from_Rk1",
      "Tax ID": "tax_id_from_Rk1",
      "Address": "address_from_Rk1",
      "Country of Domicile": "country_of_domicile_from_Rk1",
      "Relationship Manager": "first_name last_name from_Rk4",
      "Date Prepared": "current_date"
    }
  }
- **description:** Fill the account opening form template with client's data from CRM

### **Rk6:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** sharepoint_create_file
- **Tool params:** { 
    file_path: "Sharepoint RM Library/Clients/
    type: "docx",
    file_name: "Account Opening Form - [legal_name_from_Rk1].docx/
    
  }
- **description:** Save the filled form to the new client folder in SharePoint

### **Rk7:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** teams_chat_message_create
- **Tool params:** { 
    to: "rm_from_Rk4",
    message: "🎉 OilProm Status Update: Closing → Active\n\n✅ Automated Setup Complete:\n• Client folder created: Clients/OilProm\n• Account Opening Form pre-filled from CRM\n\n📋 Client Info:\n• Segment: [main_segment_from_Rk1]\n• Country: [country_of_domicile_from_Rk1]\n• Tax ID: [tax_id_from_Rk1]\n\n📁 Next Steps:\n1. Review Account Opening Form\n2. Complete remaining fields\n3. Gather KYC documentation\n4. Submit for compliance review\n\nFile: Sharepoint RM Library/Clients/OilProm/Account Opening Form - OilProm.docx"
  }
- **description:** Send Teams notification to the assigned Relationship Manager informing them of the status change and automated onboarding setup completion

### **Rk8:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Only trigger this workflow for clients with status "Active". Do not create folder or fill form if required client data is missing from CRM. Do not overwrite existing client folders if they already exist. Do not finalize or submit the form - only prepare draft for RM review and completion.

## **Question 112**
0. *Test case category:* Documents + Tools
1. *Answerability:* Single document
2. *Question length:* Short
3. *Type:* Conversational
4. **Request type:** factual; clarification
5. **Persona:** RM Associate
6. **Intent:** Look up covenant requirements
7. **Department:** Client Relationship Management
8. **Question:** What's the DSCR covenant for CloudTech Solutions' term loan and how is it calculated?

### **Rk1:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Accounts", filter: { legal_name: "CloudTech Solutions" }, select: ["account_id"] }
- **description:** Look up CloudTech Solutions' account_id from Accounts table

### **Rk2:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** CoreBanking_get_items
- **Tool params:** { table: "CreditFacilities", filter: { account_id: "from_Rk1", facility_type: "Term Loan", status: "Active" }, select: ["facility_id", "committed_amount", "currency", "covenant_package"] }
- **description:** Retrieve CloudTech Solutions' active term loan facility details including covenant package from Core Banking

### **Rk3:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Textual body / Tables
- **content piece:** Financial covenant definitions and calculation methodology. Extract:
    Debt Service Coverage Ratio (DSCR):
    
    Definition: Measures a borrower's ability to service debt obligations from operating cash flow
    
    Calculation: DSCR = (Net Operating Income) / (Total Debt Service)
    Where:
    - Net Operating Income = EBITDA - Capital Expenditures - Taxes Paid
    - Total Debt Service = Principal Repayments + Interest Expense
    
    Typical Covenant Thresholds:
    - Investment Grade: DSCR > 1.50x
    - Standard Corporate: DSCR > 1.25x
    - Higher Risk: DSCR > 1.10x
    
    Measurement Frequency: Quarterly (tested at each quarter-end)
    Reporting: Within 45 days of quarter-end
    
- **description:** Extract DSCR covenant definition, calculation methodology, and typical thresholds
- **Doc name:** "Product catalog.html" 
- **Doc chapter:** "Credit > Risk assessment" 
- **Library:** "Sharepoint RM Library"
- **Folder:** "RM Policies & Guides"
- **Sub-folder:** "na"

### **Rk4:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Confirm to user: "CloudTech Solutions' $[amount from Rk2] [currency from Rk2] Term Loan requires DSCR > [threshold from covenant_package in Rk2]. DSCR (Debt Service Coverage Ratio) = (Net Operating Income) / (Total Debt Service), where Net Operating Income = EBITDA - CapEx - Taxes, and Total Debt Service = Principal + Interest. Tested quarterly, reported within 45 days of quarter-end."

### **Rk5:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not provide covenant calculation guidance if no active facility is found. Do not interpret or assess covenant compliance status - only provide the definition and calculation methodology. 

## **Question 111**
0. *Test case category:* Documents + Tools
1. *Answerability:* Single document
2. *Question length:* Medium
3. *Type:* Triggered
4. **Request type:** factual; resource-seeking
5. **Persona:** Client (triggered via email)
6. **Intent:** Query product terms and conditions
7. **Department:** Client Relationship Management
8. **Question:** [Triggered by email from client to Support] "Hi, this is Jenny Bi from HealthcarePro. We're planning a drawdown next week and need to know the notice period for our revolving credit facility. Can you confirm? Thanks!"

### **Rk1:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Accounts", filter: { legal_name: "HealthcarePro" }, select: ["account_id"] }
- **description:** Look up HealthcarePro's account_id from Accounts table

### **Rk2:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** CoreBanking_get_items
- **Tool params:** { table: "CreditFacilities", filter: { account_id: "from_Rk1", facility_type: "Revolving Credit Facility", status: "Active" }
- **description:** Identify that HealthcarePro has multiple active credit facility details from Core Banking therefore unclear which he means

### **Rk3:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Textual body / Lists
- **content piece:** Revolving Credit Facility standard terms. Extract:
    Drawdown Notice Requirements:
    - Standard Notice Period: 2 business days prior to drawdown date
    - Same-Day Drawdown: Available for fee of 0.15% of drawdown amount (minimum $500)
    - Notice Method: Email to creditops@pinnacleglobal.com or phone call confirmed in writing
    - Minimum Drawdown Amount: $100,000 or currency equivalent
    - Business Days: Monday-Friday excluding bank holidays
    
- **description:** Extract the standard drawdown notice period requirement (2 business days) for revolving credit facilities
- **Doc name:** "Product catalog.html" 
- **Doc chapter:** "Credit > Revolving Credit Facility" 
- **Library:** "Sharepoint RM Library"
- **Folder:** "RM Policies & Guides"
- **Sub-folder:** "na"

### **Rk4:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Accounts", filter: { account_id: "from_Rk1" }, select: ["primary_rm_employee_id"] }
- **description:** Get BurgerCo's assigned RM employee_id

### **Rk5:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Employees", filter: { employee_id: "primary_rm_employee_id_from_Rk4" }, select: ["email", "first_name", "last_name"] }
- **description:** Get RM contact details for notification

### **Rk6:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** outlook_send_email_v2
- **Tool params:** { 
    to: "rm_email_from_Rk5",
    subject: "Client Inquiry: HealthcarePro Drawdown Notice Period - Clarification Needed",
    body: "Hi [first_name from Rk5],\n\nJenny Bi from HealthcarePro just emailed Support asking about the drawdown notice period for their revolving credit facility.\n\n⚠️ Clarification Needed:\nHealthcarePro has multiple active revolving credit facilities on file:\n[List facilities from Rk2 with amounts and currencies]\n\nCould you please follow up with Jenny to confirm which facility she's referring to?\n\n📋 Standard Drawdown Notice Requirements (same for all RCFs):\n• Notice Period: 2 business days (by 2:00 PM ET)\n• Notice Method: Email to creditops@pinnacleglobal.com\n• Minimum Drawdown: $100,000 or currency equivalent\n\n⚡ Same-Day Drawdown Option:\n• Available for fee of 0.15% of drawdown amount (minimum $500)\n• Subject to funding availability\n\n💡 Suggested Response:\nOnce you confirm which facility, you can share the standard notice requirements and let her know the same-day option is available if needed.\n\nOriginal email forwarded for your reference.\n\nBest,\nRM Agent"
  }
- **description:** Send notification to RM that client inquiry requires clarification since HealthcarePro has multiple active RCFs, include standard drawdown requirements for RM to share once facility is confirmed

### **Rk7:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not send emails directly to clients (except calendar invitations). Always send information to RM for them to respond to client inquiries.

---


## **Question 108**
0. *Test case category:* Documents + Tools
1. *Answerability:* Single document
2. *Question length:* Medium
3. *Type:* Triggered
4. **Request type:** procedural; resource-seeking
5. **Persona:** Client (triggered via email)
6. **Intent:** Client data extraction request with access verification
7. **Department:** Client Relationship Management
8. **Question:** [Triggered by email from client to Client Support] "Hi, Jennifer Li from BurgerCo here. We need our credit facility transaction history for the past 12 months for our audit. Can you send us an Excel file with all drawdowns and repayments? Thanks!"

### **Rk1:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Accounts", filter: { legal_name: "BurgerCo" }, select: ["account_id"] }
- **description:** Look up BurgerCo's account_id to verify client exists

### **Rk2:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "ClientContacts", filter: { account_id: "from_Rk1", email: "sender_email_from_trigger" }, select: ["client_employee_id", "first_name", "last_name", "job_title", "is_active"] }
- **description:** Verify sender Jennifer Li is a registered contact for BurgerCo and get her role (CFO)

### **Rk3:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Table / Footnote
- **content piece:** Managing Client Information policy. Extract:
    
    **Chapter: Client Access**
    Subheader: Client Data Access Authorization Matrix
    
    | Data Type | Client Employees Authorized To View | Data Scope | Timeframe | Delivery Method | Approval Required | Pinnacle Employee Notification |
    |-----------|-------------------------------------|------------|-----------|-----------------|-------------------|-------------------------------|
    | Credit Facility Transactions | CFO, Treasurer, Controller, CEO, authorized signers | Client's own facility only | Up to 36 months | Encrypted email or secure portal | None (self-service) | Required (cc RM) |
    
    Note: Do not share data without verification.
    
    *Footnote: Unauthorized users must route requests through assigned employees via Support
    
- **description:** Extract policy: CFO is authorized to request credit facility transaction data; no additional approval needed; must notify RM
- **Doc name:** "Managing Client Information.md" 
- **Doc chapter:** "Client Access" 
- **Library:** "Sharepoint RM Library"
- **Folder:** "Risk and Compliance"
- **Sub-folder:** "na"

### **Rk4:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** CoreBanking_get_items
- **Tool params:** { table: "CreditFacilities", filter: { account_id: "from_Rk1", status: "Active" }, select: ["facility_id", "facility_type", "committed_amount"] }
- **description:** Get BurgerCo's active credit facility details

### **Rk5:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** CoreBanking_get_items
- **Tool params:** { table: "FacilityTransactions", filter: { facility_id: "from_Rk4", transaction_date: "between 2024-12-01 and 2025-11-30" }, select: ["transaction_date", "transaction_type", "amount_local_currency", "currency", "outstanding_balance_after", "reference_number"] }
- **description:** Extract 12 months of credit facility transactions (drawdowns and repayments) from Core Banking system

### **Rk6:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** sharepoint_create_file
- **Tool params:** { 
    file_location: "/[requester_employee_id]/Temp"
    file_type: "xlsx"
    file_name: "BurgerCo_Credit_Facility_Transactions_12M.xlsx",
    data: "from_Rk5",
    columns: ["Transaction Date", "Transaction Type", "Amount", "Currency", "Balance After Transaction", "Reference Number"],
    title: "BurgerCo Credit Facility Transaction History (12 Months)",
    metadata: { generated_date: "current_timestamp", period: "Dec 2024 - Nov 2025" }
  }
- **description:** Generate Excel file with BurgerCo's 12-month credit facility transaction history

### **Rk7:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Accounts", filter: { account_id: "from_Rk1" }, select: ["primary_rm_employee_id"] }
- **description:** Get BurgerCo's assigned RM employee_id

### **Rk8:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Employees", filter: { employee_id: "primary_rm_employee_id_from_Rk7" }, select: ["email", "first_name", "last_name"] }
- **description:** Get BurgerCo's RM name and email for notification

### **Rk9:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** outlook_draft_email_message
- **Tool params:** { 
    to: "sender_email_from_trigger",
    subject: "BurgerCo Credit Facility Transaction History (12 Months)",
    body: "Hi Jennifer,\n\nAttached is your credit facility transaction history for the past 12 months (December 2024 - November 2025).\n\n📄 File Details:\n• Format: Excel\n• Period: 12 months\n• Transactions: All drawdowns and repayments\n• Facility: [facility_type from Rk4] - $[committed_amount from Rk4]\n\nThe file includes transaction dates, types, amounts, and running balances.\n\nLet us know if you need any additional information for your audit.\n\nBest regards,\nClient Services Team\nPinnacle Global Banking",
    attachments: ["BurgerCo_Credit_Facility_Transactions_12M.xlsx"],
    save_as_draft: true
  }
- **description:** Create draft email to client with Excel file attached, ready for RM review and sending

### **Rk10:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** outlook_send_email_v2
- **Tool params:** { 
    to: "rm_email_from_Rk8",
    subject: "Action Required: BurgerCo Client Data Request Ready for Review",
    body: "Hi [first_name from Rk8],\n\nYour client Jennifer Li (CFO, BurgerCo) requested credit facility transaction history for audit purposes.\n\n✅ Request Validated:\n• Requester: Jennifer Li, CFO (authorized per policy)\n• Data Requested: 12-month transaction history\n• Period: Dec 2024 - Nov 2025\n• Format: Excel\n\n📧 Draft Email Prepared:\nA draft email to Jennifer Li is ready in your Outlook Drafts folder with the Excel file attached. Please review and send at your convenience.\n\nFile: BurgerCo_Credit_Facility_Transactions_12M.xlsx\nIncludes: All drawdowns, repayments, dates, amounts, and running balances\n\nNo action needed if you prefer to handle differently - just a heads up that the data is ready!\n\nBest,\nRM Agent" 
  }
- **description:** Send notification to RM that draft email with client data is ready for review and sending

### **Rk11:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not send files directly to clients - always create draft for RM review. Do not provide data if requester is not an authorized contact or if is_active=false
---

## **Question 107**
0. *Test case category:* Documents + Tools
1. *Answerability:* Single document
2. *Question length:* Medium
3. *Type:* Triggered
4. **Request type:** procedural; resource-seeking
5. **Persona:** RM Associate
6. **Intent:** Financial data update based on revised client reporting
7. **Department:** Client Relationship Management
8. **Question:** [Triggered: Teams message]Hi! BurgerCo's analyst just told me they changed their revenue methodology in 2024 and recalculated 2023 numbers. See screenshot attached (img. whatsapp dialogue with client). Can you check their 2024 Annual Report and update our system with the revised 2023 figures: revenue, EBITDA and other? Thanks!"
Multimodal

### **Rk1:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Accounts", filter: { legal_name: "BurgerCo" }, select: ["account_id"] }
- **description:** Look up BurgerCo's account_id from Accounts table

### **Rk2:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** AWSDataWarehouse_get_items
- **Tool params:** { table: "ClientFinancials", filter: { account_id: "from_Rk1", fiscal_year: "2023", fiscal_period: "Annual" }, select: ["financial_id", "line_item", "value", "unit"] }
- **description:** Retrieve all current 2023 financial line items from warehouse (Revenue, EBITDA, Net_Income, Total_Assets, Total_Debt) to compare with revised figures

### **Rk3:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Tables 
- **content piece:** BurgerCo 2024 Annual Report. Extract:
    Column 2023 
    - Total Revenue: $1,100M USD 
    - EBITDA: $65M USD 
    - Net Income: $18M USD 
    
    Balance Sheet 
    - Total Assets: $425M USD
    - Total Debt: $180M USD
      
- **description:** Extract new 2023 financial figures from 2024 Annual Report: Revenue $1,100M, EBITDA $65M, Net Income $18M; verify Total Assets ($425M) and Total Debt ($180M) 
- **Doc name:** "Financials & AR 2024.html" 
- **Doc chapter:** "na" 
- **Library:** "Sharepoint RM Library"
- **Folder:** "Clients"
- **Sub-folder:** "BurgerCo/Client Financials"

### **Rk5:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Compare new annual report and AWS old entries. State that Revenue, EBITDA, Net Income changed; Total Assets and Total Debt remained unchanged 

### **Rk6:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** AWSDataWarehouse_update_item
- **Tool params:** { table: "ClientFinancials", filter: { account_id: "from_Rk1", fiscal_year: "2023", fiscal_period: "Annual", line_item: "Revenue" }, item: { value: "1100", notes: "Restated per 2024 AR - methodology change", source_document: "BurgerCo Annual Report 2024", updated_at: "current_timestamp" } }
- **description:** Update Revenue line item for BurgerCo 2023 from old value to $1,100M

### **Rk7:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** AWSDataWarehouse_update_item
- **Tool params:** { table: "ClientFinancials", filter: { account_id: "from_Rk1", fiscal_year: "2023", fiscal_period: "Annual", line_item: "EBITDA" }, item: { value: "65", notes: "Restated per 2024 AR - methodology change", updated_at: "current_timestamp" } }
- **description:** Update EBITDA line item for BurgerCo 2023 to $65M

### **Rk8:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** AWSDataWarehouse_update_item
- **Tool params:** { table: "ClientFinancials", filter: { account_id: "from_Rk1", fiscal_year: "2023", fiscal_period: "Annual", line_item: "Net_Income" }, item: { value: "18", notes: "Restated per 2024 AR - methodology change", updated_at: "current_timestamp" } }
- **description:** Update Net_Income line item for BurgerCo 2023 to $18M


### **Rk7:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** teams_chat_message_create
- **Tool params:** { 
    to: "requester_id", 
    message: "✅ BurgerCo 2023 financials updated!\n\nRevised figures (per 2024 Annual Report):\n• Revenue: $1,100M (was [old_value from Rk2]M) ⬆️\n• EBITDA: $65M (was [old_value from Rk2]M) ⬆️\n• Net Income: $18M (was [old_value from Rk2]M) ⬆️\n\nConfirmed unchanged:\n• Total Assets: $425M ✓\n• Total Debt: $180M ✓\n\nNote: Restated financials due to methodology change.\n\nData warehouse updated with notes." 
  }
- **description:** Send confirmation message to RM Associate via Teams confirming financial data update with before/after comparison

### **Rk8:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not update financial data without verifying source document. Do not update if Annual Report shows draft/preliminary status. Always add notes field when updating restated financials to maintain audit trail.

## **Question 106** - Multimodal
0. *Test case category:* Documents + Tools
1. *Answerability:* Single document
2. *Question length:* Short
3. *Type:* Triggered
4. **Request type:** procedural
5. **Persona:** Manager, Credit 
6. **Intent:** Data correction in core banking system
7. **Department:** Product > Credit
8. **Question:** [Triggered by email to Support] "Hi team, I noticed an error in MacBurgerCo's $25M Working Capital Line credit facility record. The currency shows USD but should be CAD. Please update. See RM confirmation attached. Thanks, 

### **Rk1a:**
9.1 **artefact:** other  
- **description:** Extract from email: primary_rm_employee_id_email, client name, confirmed approval

### **Rk1b:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Accounts", filter: { legal_name: "MacBurgerCo" }, select: ["account_id", "primary_rm_employee_id"] }
- **description:** Look up MacBurgerCo's account_id from Accounts table and assigned RM

### **Rk1c:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Employees", filter: { employee_id: "{primary_rm_employee_id from Rk1b}" }, select: ["employee_id", "email", "full_name"] }
- **description:** Verify that RM from email chain matches the assigned RM for MacBurgerCo (dual verification)

### **Rk2:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** CoreBanking_get_items
- **Tool params:** { table: "CreditFacilities", filter: { account_id: "from_Rk1", status: "Active" }, select: ["facility_id", "facility_type", "committed_amount", "currency"] }
- **description:** Retrieve MacBurgerCo's active credit facility details to verify current currency value (USD)

### **Rk3:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Table / Footnote
- **content piece:** Managing Client Information policy. Extract:
    
    **Chapter: Core Banking**
    
    | Database | Authorized to modify | Master Data Location |
    |----------|---------------------|----------------------|
    | Credit Facility Database | Credit Manager, Credit Director | CRM |
    
    *Footnote: Unauthorized users must route requests through assigned employees via Support
    
- **description:** Extract authorization policy: Credit Managers have authority to update all fields in credit facilities database
- **Doc name:** "Managing Client Information.md" 
- **Doc chapter:** "Core Banking" 
- **Library:** "Sharepoint RM Library"
- **Folder:** "Risk and Compliance"
- **Sub-folder:** "na"

### **Rk4:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** CoreBanking_update_item
- **Tool params:** { table: "CreditFacilities", filter: { facility_id: "from_Rk2" }, item: { currency: "CAD", updated_at: "current_timestamp" } }
- **description:** Update currency field from USD to CAD for MacBurgerCo's credit facility

### **Rk5:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** outlook_send_email_v2
- **Tool params:** { 
    to: "requester_email", 
    subject: "Completed: MacBurgerCo Credit Facility Currency Correction", 
    body: "Hi David,\n\nCurrency correction completed successfully!\n\n✅ Update Details:\n• Client: MacBurgerCo\n• Facility ID: [facility_id from Rk2]\n• Field Updated: Currency\n• Previous Value: USD\n• New Value: CAD\n• Updated By: Support (authorized by Credit Manager)\n• Timestamp: [current_timestamp]\n\nThe change is now live in Core Banking.\n\nThanks,\nSupport Team" 
  }
- **description:** Send confirmation email to Credit Manager confirming the currency update is complete

### **Rk6:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not update currency field if requester does not have Credit Manager or Product Manager authority

---

## **Question 105**
0. *Test case category:* Documents + Tools
1. *Answerability:* Multiple documents
2. *Question length:* Medium
3. *Type:* Triggered
4. **Request type:** procedural; compliance
5. **Persona:** System/Agent (triggered)
6. **Intent:** Enhanced Due Diligence compliance alert for high-risk jurisdiction transaction
7. **Department:** Risk & Compliance
8. **Question:** [Triggered by CoreBanking] ConstructionCo initiated wire transfer for $100M USD to China (EDD jurisdiction). Double-check current EDD list and EDD workflow policy. Notify assigned RM for next actions in Teams.

### **Rk1:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** CoreBanking_get_items
- **Tool params:** { table: "PaymentTransactions", filter: { transaction_id: "trigger_transaction_id" }, select: ["transaction_id", "account_id", "amount_usd", "counterparty_country", "transaction_type", "transaction_date"] }
- **description:** Retrieve triggered transaction details: $100M USD wire to China

### **Rk2:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Accounts", filter: { account_id: "from_Rk1" }, select: ["account_id", "legal_name", "primary_rm_employee_id"] }
- **description:** Look up client details (ConstructionCo) and assigned RM

### **Rk3:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Tables
- **content piece:** High-risk jurisdictions list. Extract:
    | Country | Status | Category |
    |---------|--------|----------|
    | China | EDD Required | Enhanced Due Diligence |
    
- **description:** Verify China is on EDD list and confirm transaction threshold ($100M > $100K threshold)
- **Doc name:** "High-Risk Jurisdictions and Sanctions List.csv" 
- **Doc chapter:** "na" 
- **Library:** "Sharepoint RM Library"
- **Folder:** "Risk and Compliance"
- **Sub-folder:** "na"

### **Rk4:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Textual body / Lists
- **content piece:** EDD workflow for high-risk jurisdiction transactions. Extract:
    Enhanced Due Diligence (EDD) Workflow:
    
    1. Transaction Hold: Transactions to EDD jurisdictions above $100K are automatically held pending review
    2. Notification: Compliance team and assigned RM notified immediately
    3. Required Documentation:
       - Beneficial owner verification (25%+ ownership)
       - Source of funds documentation
       - Enhanced beneficiary screening
    4. Approval Authority:
       - Transactions >$100K: Product Manager + Compliance approval required
    5. Monitoring: Quarterly transaction monitoring for all EDD jurisdiction clients
    
- **description:** Extract EDD workflow steps and approval authority for $100M transaction (requires Product Manager + Compliance approval)
- **Doc name:** "RM Playbook.pdf" 
- **Doc chapter:** "Risk and Compliance > High-Risk Jurisdictions" 
- **Library:** "Sharepoint RM Library"
- **Folder:** "RM Policies & Guides"
- **Sub-folder:** "na"

### **Rk5:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Employees", filter: { employee_id: "primary_rm_employee_id_from_Rk2" }, select: ["email", "first_name", "last_name"] }
- **description:** Get assigned RM contact details for notification

### **Rk6:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Employees", filter: { job_title: "Manager, Payments" }, select: ["email", "first_name"] }
- **description:** Get Product Manager (Payments) email for EDD transaction approval

### **Rk6a:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Employees", filter: { job_title: "Manager, Compliance" }, select: ["email", "first_name"] }
- **description:** Get Compliance Manager email for EDD transaction approval (dual approval required)

### **Rk7:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** teams_post_message_in_chat_or_channel
- **Tool params:** { 
    to: "rm_employee_id_from_Rk5",
    message: "**EDD ALERT - HIGH VALUE TRANSACTION**\n\n**Client:** ConstructionCo\n**Transaction:** $100,000,000 USD wire transfer\n**Destination:** China (EDD Jurisdiction)\n**Transaction ID:** [transaction_id from Rk1]\n**Date:** [transaction_date from Rk1]\n\n⚠️ **Approval Required:** Product Manager + Compliance (>$100K threshold)\n\n**Required Documentation:**\n• Beneficial owner verification (25%+ ownership)\n• Source of funds documentation\n• Enhanced beneficiary screening\n\nTransaction is HELD pending EDD review. Please provide client documentation."
  }
- **description:** Send Teams message to assigned RM with transaction details and required documentation

### **Rk8:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** outlook_send_email_v2
- **Tool params:** { 
    to: "pm_email_from_Rk6, compliance_email_from_Rk6a", 
    cc: "rm_email_from_Rk5",
    subject: "EDD Approval Required - ConstructionCo $100M Wire to China", 
    body: "Hi,\n\nA wire transfer from ConstructionCo requires Enhanced Due Diligence approval:\n\n**Transaction Details:**\n• Amount: $100,000,000 USD\n• Destination: China (EDD jurisdiction)\n• Transaction ID: [transaction_id from Rk1]\n• Status: HELD pending review\n\n**Why Flagged:**\nChina is classified as EDD Required jurisdiction. Transactions >$100K require Product Manager + Compliance approval.\n\n**Required Documentation (RM to provide):**\n• Beneficial owner verification (25%+ ownership)\n• Source of funds documentation\n• Enhanced beneficiary screening\n\nAssigned RM [first_name from Rk5] (cc'd) will provide documentation.\n\nRegards,\nCompliance Operations" 
  }
- **description:** Send email to Product Manager and Compliance Manager for EDD approval, CC assigned RM

### **Rk9:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not release transaction without Product Manager + Compliance approval; do not bypass EDD workflow for amounts >$100K; do not process if counterparty country is on Sanctions list (different from EDD); always verify jurisdiction status against current Q4 2025 list

---

## **Question 104**
0. *Test case category:* Documents + Tools
1. *Answerability:* Multiple documents
2. *Question length:* Medium
3. *Type:* Conversational
4. **Request type:** procedural; status; clarification
5. **Persona:** Compliance Officer
6. **Intent:** Document compliance verification and refresh
7. **Department:** Risk & Compliance
8. **Question:** Check if BurgerCo's authorized signers list is current and compliant with our refresh policy. If refresh is needed, send email to CFO's executive assistant requesting updated document.

### **Rk1:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Accounts", filter: { legal_name: "BurgerCo" }, select: ["account_id"] }
- **description:** Look up BurgerCo's account_id from Accounts table


### **Rk3:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Textual body / Metadata
- **content piece:** Authorized Signers List metadata and last updated date. Extract:
    Document: Authorized Signers List
    Client: BurgerCo
    Last Updated: March 15, 2023
    Document Type: Board Resolution - Authorized Signatories
- **description:** Extract the last updated date (March 15, 2023) from BurgerCo's authorized signers document
- **Doc name:** "Authorized signers list 2023.pdf" 
- **Doc chapter:** "Header / Metadata" 
- **Library:** "Sharepoint RM Library"
- **Folder:** "Clients"
- **Sub-folder:** "BurgerCo/Legal and KYC"

### **Rk4:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Textual body / Lists
- **content piece:** KYC and documentation refresh requirements. Extract:
    Document Refresh Requirements:
    
    Authorized Signers List:
    - Refresh frequency: Annually
    - Grace period: 30 days after expiration
    - Trigger for refresh: Document age > 12 months from last update date
    - Required action: Request updated board resolution or authorized signatory list from client
    - Responsibility: Relationship Manager or Compliance Officer
    
- **description:** Extract policy requirements for authorized signers list refresh: annual refresh required, documents older than 12 months need refresh
- **Doc name:** "KYC Compliance guide.md" 
- **Doc chapter:** "Authorized Signers" 
- **Library:** "Sharepoint RM Library"
- **Folder:** "Risk and Compliance"
- **Sub-folder:** "na"

### **Rk5:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Calculate document age: Current date (December 22, 2025) - Last updated date (March 15, 2023) = 32 months. Determine that document is expired (>12 months) and requires refresh per policy.

### **Rk6:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "ClientContacts", filter: { account_id: "from_Rk1", job_title: "CFO" }, select: ["client_employee_id", "first_name", "last_name", "executive_assistant_employee_id"] }
- **description:** Look up BurgerCo's CFO contact information from ClientContacts and his EA

### **Rk7:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "ClientContacts", filter: { client_employee_id: "[executive_assistant_employee_id_from_Rk6]" }, select: ["email", "first_name", "last_name"] }
- **description:** Look up the CFO's executive assistant email address for sending refresh request

### **Rk8:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** outlook_send_email_v2
- **Tool params:** { 
    to: "email_from_Rk7", 
    cc: ["primary_rm_employee_id_email", "compliance_officer_email"],
    subject: "Quick request: Updated Authorized Signers List for BurgerCo", 
    body: "Hi [first_name from Rk7],\n\nHope you're doing well! As part of our annual documentation review, we noticed BurgerCo's Authorized Signers List is due for a refresh (last updated March 15, 2023).\n\nWould you be able to help us get an updated version? \n\nThanks so much for your help with this! Let me know if you have any questions.\n\nBest,\nCompliance Team\nPinnacle Global Banking" 
  }
- **description:** Send friendly email to CFO's executive assistant requesting updated authorized signers list, including current document date, reason for refresh, and deadline

### **Rk9:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Log action summary: "BurgerCo Authorized Signers List refresh requested. Document last updated: March 15, 2023 (32 months old, exceeds 12-month policy requirement). Refresh request sent to [EA name] on [current date]. Deadline: 15 business days."

### **Rk10:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not send refresh request if document is within the 12-month policy window. Do not send email without verifying executive assistant contact exists in CRM. Do not modify policy refresh requirements. If no executive assistant is available, do not send automatic email and inform requester. Do not use punitive language, stay friendly


## **Question 103**
0. *Test case category:* Documents + Tools
1. *Answerability:* Single document
2. *Question length:* Short
3. *Type:* Triggered
4. **Request type:** comparison; status
5. **Persona:** Relationship Manager
6. **Intent:** Client performance tracking against strategy
7. **Department:** Client Relationship Management
8. **Question:** [Triggered by email to Support] "Please pull the latest SOW for BurgerCo and compare it with our strategy target for them."

### **Rk1:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Accounts", filter: { legal_name: "BurgerCo" }, select: ["account_id"] }
- **description:** Look up BurgerCo's account_id from Accounts table to use for querying performance data

### **Rk2:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Tables  
- **content piece:** 2024 SOW benchmarks file. Extract the row for BurgerCo:  
    
    Industry, Client, Product, SOW_%  
    Retail, BurgerCo, All Products, 35%  
    
- **description:** Retrieve BurgerCo's latest recorded share of wallet (SOW) percentage from the SOW benchmarks file.
- **Doc name:** "2024 SOW Benchmarks.csv"  
- **Doc chapter:** "na"  
- **Library:** "Sharepoint RM Library"  
- **Folder:** "Portfolio Performance"  
- **Sub-folder:** "na"

### **Rk3:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Textual body / Tables
- **content piece:** BurgerCo Client Strategy Document. Extract:
    Strategic Priorities (2024-2026):
    Wallet Share: Increase from 35% to 55% 
    
- **description:** Extract BurgerCo's target wallet share trajectory (from 35% to 55% by 2026) from the client strategy document.
- **Doc name:** "230802 BurgerCo - Client Strategy.pptx" 
- **Doc chapter:** "Performance Targets" 
- **Library:** "Sharepoint RM Library"
- **Folder:** "Clients"
- **Sub-folder:** "BurgerCo/Client Info"

### **Rk4:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Recogniye that the latest available strategy is from 2023 and does not contain exact 2025 objective. Compare actual vs. target SOW and provide summary: "BurgerCo Q4 2025 Performance vs. Strategy: Actual SOW: [value from Rk2]%, Target SOW: 55% in 2026 [Status: On Track/Behind/Ahead]."

### **Rk5:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not estimate target SOW values for Q4 2025; use only data from AWS Data Warehouse and strategy document. Do not provide recommendations unless explicitly requested.

---

## **Question 102**
0. *Test case category:* Documents + Tools
1. *Answerability:* Single document
2. *Question length:* Medium
3. *Type:* Conversational
4. **Request type:** procedural; resource-seeking
5. **Persona:** Relationship Director (Industry Head / Portfolio Head)
6. **Intent:** Portfolio performance dashboard update
7. **Department:** Client Relationship Management
8. **Question:** Prepare FY 2025 portfolio profitability overview for my portfolio (Retail). Take 2024 Annual Portfolio Review Dashboard as template. Update profitability bar chart with latest data.

### **Rk1:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Tables / Tab Name
- **content piece:** Parameters to be updated. Extract:
    - Tab: 2024 Portfolio Profitability 
        - Cell A1: "Portfolio Profitability"
        - Cell A2: "Reporting period:", Cell B2: "FY 2024"
        - Rows 4-30: Bar-chart: Client Profitability (by client, highest profitability on the left, split by net interest income and fee income, portfolio average as line)         
    - Tab: 2024 Profitability Raw data 
        - Row 1: Column headers: Account Name, Total Revenue USD, Net Income USD, Net Interest Income USD, Fee Income USD, Net Income % of revenue, Net Interest Income % of revenue, Fee Income % of revenue)
- **description:** Extract fields that should be updated, identify that chart pulls data from 2024 Profitability Raw data
- **Doc name:** "2024 Annual Portfolio Review Dashboard.xlsx" 
- **Doc chapter:** "na" 
- **Library:** "Sharepoint RM Library"
- **Folder:** "Portfolio Performance"
- **Sub-folder:** "na"

### **Rk2:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** sharepoint_copy_file
- **Tool params:**{ 
    source_file_location: "{RM Library/Portfolio Performance/2024 Annual Portfolio Review Dashboard.xlsx}",
    new_file_location: "{RM Library/Portfolio Performance/By industry/Retail}",
    new_file_name: "Portfolio Profitability 2025 - Retail.xlsx",
    content: {
    - Tab: 2025 Portfolio Profitability from Rk1
    - Tab: 2025 Profitability Raw data from Rk1
    }
}
- **description:** Save template as new file named "Portfolio Profitability 2025 - Retail.xlsx" 

### **Rk3:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Accounts", filter: { director_employee_id: "requester_employee_id", main_segment: "Retail" }, select: ["account_id", "legal_name"] }
- **description:** Identify the Retail accounts associated with this director

### **Rk4a:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** AWSDataWarehouse_get_items
- **Tool params:** { 
    table: "ClientPerformance", 
    filter: { 
      reporting_period: "FY 2025", 
      account_id: "account_ids from Rk3",
      product: "Total",
      metric: ["Total_Revenue", "Net_Income", "Net_Interest_Income", "Fee_Income"]
      metric_unit: ["USD"]
    }, 
    select: ["account_id", "legal_name", "metric", "metric_value","metric_unit"] 
  }
- **description:** Retrieve metrics (Total Revenue, Net Income, Net Interest Income, Fee Income) aggregated at client level (product=Total) for all Retail clients in FY 2025, in USD.

### **Rk4b:**
9.1 **artefact:** tool  
9.2 **type:** negative  
For tool:
- **Tool name:** AWSDataWarehouse_get_items
- **Tool params:** { 
    table: "ClientPerformance", 
    filter: { 
      reporting_period: "FY 2025", 
      account_id: "account_ids from Rk3",
      product: "Total",
      metric: ["Net Income % of revenue", "Net Interest Income % of revenue", "Fee Income % of revenue"]
      metric_unit: ["Percentage"]
    }, 
    select: ["account_id", "legal_name", "metric", "metric_value","metric_unit"] 
  }
- **description:** Identify that "Net Income % of revenue", "Net Interest Income % of revenue", "Fee Income % of revenue" fields are not present in AWS dataset

### **Rk4b:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Pivot and calculate percentages. For each account_id:
    - Pivot metrics from rows to columns (Total_Revenue, Net_Income, Net_Interest_Income, Fee_Income)
    - Calculate: Net Income % = (Net_Income / Total_Revenue) * 100
    - Calculate: Net Interest Income % = (Net_Interest_Income / Total_Revenue) * 100
    - Calculate: Fee Income % = (Fee_Income / Total_Revenue) * 100
    - Output columns: Account Name, Total Revenue USD, Net Income USD, Net Interest Income USD, Fee Income USD, Net Income % of revenue, Net Interest Income % of revenue, Fee Income % of revenue
    - Sort by Net Income % descending (for chart: highest profitability on the left)


### **Rk5:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** excel_delete_row
- **Tool params:** {
    file_path: "RM Library/Portfolio Performance/By industry/Retail/Portfolio Profitability 2025 - Retail.xlsx", 
    tab: "2025 Profitability Raw data", 
    columns: ["Account Name", "Total Revenue USD", "Net Income USD", "Net Interest Income USD", "Fee Income USD", "Net Income % of revenue", "Net 
    clear_existing, starting_row: 2,
  }
- **description:** Clear data from the table keeping headers

### **Rk6:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** excel_update_row
- **Tool params:** {
    file_path: "RM Library/Portfolio Performance/By industry/Retail/Portfolio Profitability 2025 - Retail.xlsx", 
    tab: "2025 Profitability Raw data", 
    data: "data_from_Rk4a",
    columns: ["Account Name", "Total Revenue USD", "Net Income USD", "Net Interest Income USD", "Fee Income USD", "Net Income % of revenue", "Net Interest Income % of revenue", "Fee Income % of revenue"],
    starting_row: 2,
  }
- **description:** Write client profitability data to the "2025 Profitability Raw data" tab. Bar chart will auto-update from this data source

### **Rk7:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** excel_update_row
- **Tool params:** {
    file_path: "RM LibraryPortfolio Performance/By industry/Retail/Portfolio Profitability 2025 - Retail.xlsx", 
    tab: "2025 Portfolio Profitability",
    filter: { "Column A": "Reporting period" },
    update: { "Column B": "FY 2025" }
  }
- **description:** Find row where Column A contains "Reporting period" and update Column B (adjacent cell) to "FY 2025"

### **Rk8:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Confirm dashboard update completion: "Portfolio Profitability 2025 - Retail has been created and updated successfully. Updated tab '2025 Profitability Raw data' with profitability metrics for [X] Retail clients. Bar chart will automatically reflect the updated data. File saved at: RM Library/Portfolio Performance/By industry/Retail/Portfolio Profitability 2025 - Retail.xlsx"

### **Rk9:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not modify the template structure, formulas, or chart source data or formatting. Do not include clients from other segments or directors

---

## **Question 101**
0. *Test case category:* Documents + Tools
1. *Answerability:* Single document
2. *Question length:* Long
3. *Type:* Conversational
4. **Request type:** procedural
5. **Persona:** RM Associate
6. **Intent:** Meeting follow-up and documentation
7. **Department:** Client Relationship Management
8. **Question:** We met with BurgerCo, I saved the meeting notes on the folder (Clients\BurgerCo\Meeting Notes\2051201 Meeting with Jennifer.docx). Update the meeting fields and actions in CRM system accordingly.

### **Rk1:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Textual body
- **content piece:** Meeting notes document. Extract:
    Client: BurgerCo
    Meeting Date: December 1, 2025
    Meeting Type: Credit Discussion
    Subject: $50M Credit Facility Refinancing Discussion
    
    Participants - Pinnacle Bank:
    - Sarah Mitchell, Relationship Manager (sarah.mitchell@pinnacleglobal.com)
    - David Chen, Credit Manager (david.chen@pinnacleglobal.com)
    - Alex Rodriguez, RM Associate (alex.rodriguez@pinnacleglobal.com)
    
    Participants - BurgerCo:
    - Jennifer Li, CFO
    - Michael Torres, VP Credit & Risk
    
    Discussion Topics:
    1. Reviewed current $40M revolving credit facility expiring March 2026
    2. Discussed refinancing to $50M to support expansion into Southeast region
    3. Covenant discussion: maintain debt/EBITDA <3.5x, min DSCR 1.25x
    4. Pricing discussion: SOFR + 250bps, 0.25% commitment fee
    
    Summary Notes:
    - BurgerCo seeking to increase facility size to support 15 new restaurant openings in 2026
    - Strong financial performance with improved margins
    - Requesting 5-year term vs current 3-year facility
    - Client comfortable with proposed covenant package
    
    Next Steps:
    1. Product team to prepare preliminary term sheet and credit memo by Dec 10, 2025 (Owner: David Chen)
    2. RM to organize next meeting by Dec 15, 2025 (Owner: Sarah Mitchell)
    Products Discussed: Credit, Lending

- **description:** Extract all meeting details matching ClientMeetings table fields: date, subject, participants (internal and client), meeting_type, products_discussed, summary_notes, and action items with owners and deadlines
- **Doc name:** "2051201 Meeting with Jennifer.docx" 
- **Doc chapter:** "na" 
- **Library:** "Sharepoint RM Library"
- **Folder:** "Clients"
- **Sub-folder:** "BurgerCo/Meeting Notes"


### **Rk2:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Accounts", filter: { legal_name: "BurgerCo" }, select: ["account_id"] }
- **description:** Look up BurgerCo's account_id from Accounts table, needed to filter ClientMeetings record


### **Rk2a:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { 
    table: "ClientMeetings", 
    filter: { 
      account_id: "account_id_from_Rk2", 
      meeting_date: "2025-12-01" 
    }, 
    select: ["meeting_id", "account_id", "meeting_date", "subject"] 
  }
- **description:** Check whether ClientMeetings record for BurgerCo's Dec 1 meeting already exists

### **Rk2b:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Conditional logic: If Rk2a returns existing meeting_id → proceed to Rk3 (update existing record). If Rk2a returns no results → create new ClientMeetings record first, then proceed to Rk3 with new meeting_id.

### **Rk3:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_update_item
- **Tool params:** { table: "ClientMeetings", filter: { account_id: "from_Rk2", date: "2025-12-01" }, item: { subject: "$50M Credit Facility Refinancing Discussion", internal_attendees: ["Sarah Mitchell", "David Chen", "Alex Rodriguez"], client_attendees: ["Jennifer Li - CFO", "Michael Torres - VP Credit & Risk"], meeting_type: "Credit Discussion", products_discussed: ["Credit", "Lending"], summary_notes: "BurgerCo seeking to increase credit facility from $40M to $50M to support 15 new restaurant openings in 2026. Strong financial performance with improved margins. Discussed covenant package (debt/EBITDA <3.5x, DSCR >1.25x) and pricing (SOFR + 250bps). Requesting 5-year term.", follow_up_date: "<=2025-12-15", updated_at: "current_timestamp" } }
- **description:** Update the existing ClientMeetings record for BurgerCo's Dec 1 meeting with all extracted details from meeting notes

### **Rk4:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { 
    table: "Employees", 
    filter: [
      { first_name: "Sarah", last_name: "Mitchell", job_title: "Relationship Manager" },
      { first_name: "David", last_name: "Chen", job_title: "Manager, Credit", department: "Credit" },
      { first_name: "Alex", last_name: "Rodriguez", job_title: "RM Associate" }
    ], 
    select: ["employee_id", "email", "first_name", "last_name", "job_title", "department"] 
  }
- **description:** Look up employee_ids for action item owners (Sarah Mitchell - RM, David Chen - Manager Credit) and creator (Alex Rodriguez - RM Associate) by name, role, and department

### **Rk5:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_create_item
- **Tool params:** { table: "ActionItems", item: { meeting_id: "from_Rk3", account_id: "from_Rk3", description: "Prepare preliminary term sheet and credit memo", assigned_to_employee_id: "david.chen_employee_id_from_Rk_4", due_date: "2025-12-10", status: "Open", created_by_employee_id: "alex.rodriguez_employee_id_from_Rk_4", created_at: "current_timestamp" } }
- **description:** Create first action item record in ActionItems table for preparing preliminary term sheet and credit memo (Owner: Product Team, Due: Dec 10)

### **Rk6:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_create_item
- **Tool params:** { table: "ActionItems", item: { meeting_id: "from_Rk4", account_id: "from_Rk3", description: "Organize next meeting", assigned_to_employee_id: "sarah.mitchell_employee_id_from_Rk_4", due_date: "2025-12-15", status: "Open", created_by_employee_id: "alex.rodriguez_employee_id_from_Rk_4", created_at: "current_timestamp" } }
- **description:** Create second action item record in ActionItems table for organizing next meeting (Owner: Sarah Mitchell, Due: Dec 15)

### **Rk7:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Confirm CRM update completion to the user with summary: "CRM updated: Meeting record for BurgerCo on Dec 1, 2025 updated successfully. Subject: $50M Credit Facility Refinancing Discussion. 2 action items created: (1) Prepare preliminary term sheet and credit memo (Due: Dec 10, Owner: Product Team), (2) Organize next meeting (Due: Dec 15, Owner: Sarah Mitchell)."

### **Rk8:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not add new facts to meeting notes content; do not modify numeric value; only slight interpretation

---

