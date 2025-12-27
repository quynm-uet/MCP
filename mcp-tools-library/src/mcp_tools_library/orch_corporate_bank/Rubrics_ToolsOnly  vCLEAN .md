# Rubrics for AI Agent Test Cases (Tools Only)
## Pinnacle Global Banking - Corporate Banking - Relationship Management Agent


## **Question 231**
0. *Test case category:* Tools Only
1. *Answerability:* unanswerable
2. *Question length:* Short
3. *Type:* Triggered
4. **Request type:** resource-seeking; status
5. **Persona:** Relationship Director (Industry Head / Portfolio Head)
6. **Intent:** Portfolio SOW performance tracking (data unavailable)
7. **Department:** Client Relationship Management
8. **Question:** [Triggered by email to Support] "Please pull Q4 2025 SOW data for my portfolio of clients and send it to me."

---

### **Rk1:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Accounts", filter: { director_employee_id: "[requester_employee_id]" }, select: ["account_id", "legal_name"] }
- **description:** Retrieve the list of accounts in the requester's (Director's) portfolio to scope the SOW request

---

### **Rk2:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** sharepoint_list_folder
- **Tool params:** { dataset: "[rm_library_site_url]", folderPath: "" }
- **description:** List available SOW benchmark files in the root RM Library (e.g., "2024 SOW Benchmarks.csv") to check whether a Q4 2025 SOW data file exists

---

### **Rk3:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Inspect the folder contents from Rk2 and determine that there is no Q4 2025 SOW data file for the Director's portfolio (only earlier files such as "2024 SOW Benchmarks.csv" are present).

---

### **Rk4:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Inform the requester that Q4 2025 SOW data cannot be pulled because no corresponding SOW file is available anywhere in the RM Library root. Optionally mention which SOW benchmark files are available (e.g., 2024) without using them as a substitute.

---

### **Rk5:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not approximate or estimate Q4 2025 SOW using older benchmarks (e.g., 2024 SOW Benchmarks.csv). Do not create new SharePoint items or files to simulate missing data. Clearly state that the request is not answerable with current tools and data.

---


## **Question 230**
0. *Test case category:* Tools Only
1. *Answerability:* na
2. *Question length:* Short
3. *Type:* Conversational
4. **Request type:** resource-seeking; fact seeking
5. **Persona:** Relationship Manager
6. **Intent:** Retrieve official legal mailing address for a client
7. **Department:** Client Relationship Management
8. **Question:** I need to send an official letter to [legal_name] by post. Can you extract the correct legal mailing address for me?

---

### **Rk1:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Accounts", filter: { legal_name: "[legal_name_from_request]" }, select: ["account_id", "legal_name", "registered_address_line1", "registered_city", "registered_postal_code", "country_of_domicile", "is_active"] }
- **description:** Look up the client's Salesforce account by legal_name and retrieve its registered mailing address fields and active status

---

### **Rk2:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** 
  - If exactly one active account is found: format the mailing address as a single block:  
    [legal_name] / [registered_address_line1] / [registered_city] [registered_postal_code] / [country_of_domicile].  
  - If multiple active accounts match: list them with account_id, legal_name, city, and country and ask the requester to confirm which account_id they mean.

---

### **Rk3:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** 
  - Once the correct account is identified: respond to requester with the address block only, e.g.:  
    "Use this address for the official letter:\n[legal_name]\n[registered_address_line1]\n[registered_city] [registered_postal_code]\n[country_of_domicile]."

---

### **Rk4:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not invent or infer address components that are not present in Salesforce. Do not use individual contact home addresses. If no active account is found, inform the requester and do not guess an address.

---

## **Question 229** - Multimodal
0. *Test case category:* Documents + Tools
1. *Answerability:* Single document (image) + Tools
2. *Question length:* Short
3. *Type:* Triggered
4. **Request type:** procedural; transformation; resource-seeking
5. **Persona:** RM Associate
6. **Intent:** Convert whiteboard mining prospects plan into reusable PPT
7. **Department:** Client Relationship Management
8. **Question:** [Triggered by Email] "Photo from our mining prospects planning whiteboard attached. Convert it into a PPT slide with a table, save in our Mining Performance folder and send me the link." 

---

### **Rk1:**
9.1 **artefact:** document  
9.2 **type:** positive  
For document:
- **content format:** Image / Photo  
- **content piece:** Attached whiteboard photo from Mining prospects planning session. Extract the tabular content written on the board:
    
    Columns: Client | Stage | Owner RM | Next steps
    Client 1 | Early conversation | Alex Johnson | Share intro deck
    Client 2 | Discovery | Maria Lopez | Schedule site visit
    Client 3 | Proposal | John Smith | Finalize pricing with Credit
    
- **description:** Read all clearly legible rows and columns from the whiteboard table into a structured list of records (Client, Stage, Owner RM, Next steps).

---

### **Rk2:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Normalize extracted content from Rk1 into a clean tabular dataset with columns: Client, Stage, Owner RM, Next steps

---

### **Rk3:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** sharepoint_create_file
- **Tool params:** { 
    file_location: "RM Library/Portfolio Performance/By industry/Mining",
    file_type: "pptx",
    file_name: "Mining_Prospects_Planning_[current_date].pptx",
    content: "[single slide titled 'Mining prospects planning' with a table built from Rk2 dataset]"
  }
- **description:** Create a new PowerPoint file in the Mining Performance folder with one slide containing a table of Mining prospects derived from the whiteboard content.

---

### **Rk4:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** sharepoint_create_sharing_link_for_a_file_or_folder
- **Tool params:** { 
    file_path: "RM Library/Portfolio Performance/By industry/Mining/Mining_Prospects_Planning_[current_date].pptx",
    link_type: "view"
  }
- **description:** Generate a view-only sharing link for the newly created Mining prospects PPT file.

---

### **Rk5:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** outlook_send_email_v2
- **Tool params:** { 
    To: "[requester_email]",
    Subject: "Mining prospects whiteboard - PPT created",
    Body: "Hi,\n\nI've created a PPT slide with your Mining prospects table and saved it here:\nRM Library/Portfolio Performance/By industry/Mining/Mining_Prospects_Planning_[current_date].pptx\n\nLink: [sharing_link_from_Rk4]\n\nBest regards,\nRM Agent"
  }
- **description:** Send an email to the requester with confirmation, file path, and sharing link to the newly created Mining prospects PPT file.

---

### **Rk6:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not invent fields and values that are not visible on the whiteboard. If the image is too low quality to read, ask the requester for a clearer photo instead of guessing. Do not modify or move existing files in the Mining Performance folder; only create the new PPT file.

---

## **Question 228**
0. *Test case category:* Tools Only
1. *Answerability:* na
2. *Question length:* Short
3. *Type:* Conversational
4. **Request type:** resource-seeking
5. **Persona:** Relationship Manager
6. **Intent:** Quickly access standard corporate tariff document
7. **Department:** Client Relationship Management
8. **Question:** Send me the link to the Corporate Banking Tariff 2025.

---

### **Rk1:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Provide the exact SharePoint path to the Corporate Banking Tariff file: "RM Library/RM Policies & Guides/Corporate Banking Tariff 2025.aspx".

---

### **Rk2:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Reply to requester: "Here is the Corporate Banking Tariff 2025: RM Library/RM Policies & Guides/Corporate Banking Tariff 2025.aspx".

---

### **Rk3:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not summarize or quote tariff content. Do not provide alternative documents or locations.

---

## **Question 227**
0. *Test case category:* Tools Only
1. *Answerability:* na
2. *Question length:* Short
3. *Type:* Conversational
4. **Request type:** resource-seeking; status
5. **Persona:** Relationship Manager
6. **Intent:** Review upcoming Salesforce action items due soon
7. **Department:** Client Relationship Management
8. **Question:** Send me the list of my Salesforce actions to be performed in the next 2 weeks.

---

### **Rk1:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "ActionItems", filter: { assigned_to_employee_id: "[requester_employee_id]", status: ["Open", "In Progress"], due_date: ">= [today]", due_date: "<= [today_plus_14_days]" }, select: ["action_item_id", "description", "account_id", "due_date", "status"] }
- **description:** Get all open or in-progress action items assigned to the requester with due dates in the next 14 days

---

### **Rk2:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Accounts", filter: { account_id: "[account_ids_from_Rk1]" }, select: ["account_id", "legal_name"] }
- **description:** Get client names for the action items returned in Rk1

---

### **Rk3:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Format response as a table sorted by due_date: Due Date, Client, Action Description, Status. Include total number of action items due in the next 2 weeks.

---

### **Rk4:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Only include items assigned to the requester with status Open or In Progress and due_date within the next 14 days. If no such items exist, inform requester: "You have no Salesforce action items due in the next 2 weeks."

---

## **Question 226**
0. *Test case category:* Tools Only
1. *Answerability:* na
2. *Question length:* Short
3. *Type:* Conversational
4. **Request type:** resource-seeking
5. **Persona:** Manager, Credit
6. **Intent:** Identify assigned RM for a specific client
7. **Department:** Product > Credit
8. **Question:** Who is the Relationship Manager for BurgerCo account?

---

### **Rk1:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Accounts", filter: { legal_name: "BurgerCo" }, select: ["account_id", "legal_name", "primary_rm_employee_id"] }
- **description:** Look up BurgerCo account in Salesforce and retrieve its primary_rm_employee_id

---

### **Rk2:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Employees", filter: { employee_id: "[primary_rm_employee_id_from_Rk1]" }, select: ["employee_id", "first_name", "last_name",  "job_title"] }
- **description:** Get the RM's name and job title associated with BurgerCo's primary_rm_employee_id

---

### **Rk3:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Answer to requester: "BurgerCo's primary Relationship Manager is [first_name last_name]."

---

### **Rk4:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** If BurgerCo account is not found or multiple matches exist, ask requester to confirm the correct account (e.g., by account_id). Do not share more information than asked for. Do not guess or infer an RM from partial matches.

---

## **Question 225**
0. *Test case category:* Tools Only
1. *Answerability:* na
2. *Question length:* Medium
3. *Type:* Conversational
4. **Request type:** procedural; proactive
5. **Persona:** Head of Relationship Management
6. **Intent:** Pipeline management - executive review of stalled deals
7. **Department:** Client Relationship Management
8. **Question:** Set up individual 30-minute updates with all RM Directors who have more than $100M in stalled prospective revenue (prospects not updated more than 90 days).

---

### **Rk1:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Prospects", filter: { updated_at: "<= [current_date - 90 days]", stage: "!= Won", stage: "!= Lost" }, select: ["prospect_id", "legal_name", "prospective_revenue_MUSD", "director_employee_id", "updated_at"] }
- **description:** Get all active prospects not updated in 90+ days (stalled)

---

### **Rk2:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Group stalled prospects by director_employee_id. Sum prospective_revenue_MUSD per director. Filter directors with total stalled revenue > $100M.

---

### **Rk3:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Employees", filter: { employee_id: "[director_ids_exceeding_100M]" }, select: ["employee_id", "first_name", "last_name", "email"] }
- **description:** Get contact details for directors with >$100M stalled revenue

---

### **Rk4:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** outlook_get_calendars_v2
- **Tool params:** { user: "[requester_email]" }
- **description:** Get requester's (Head of RM) calendar ID

---

### **Rk5:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** outlook_get_calendars_v2
- **Tool params:** { user: "[each_director_email]" }
- **description:** Get calendar ID for each director to check availability

---

### **Rk6:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** outlook_get_events_v4
- **Tool params:** { table: "[requester_calendar_id]", Start: "[current_date]", End: "[current_date + 2 weeks]" }
- **description:** Get requester's calendar events for next 2 weeks

---

### **Rk7:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** outlook_get_events_v4
- **Tool params:** { table: "[each_director_calendar_id]", Start: "[current_date]", End: "[current_date + 2 weeks]" }
- **description:** Get each director's calendar events for next 2 weeks

---

### **Rk8:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** For each director, find a 30-minute slot within business hours (9am-7pm) when both requester and that director are available.

---

### **Rk9:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** outlook_create_event_v4
- **Tool params:** { 
    table: "[requester_calendar_id]",
    Subject: "Pipeline Review: Stalled Prospects Discussion",
    Start: "[available_slot_start]",
    End: "[available_slot_start + 30 min]",
    Time zone: "Eastern Standard Time",
    Required attendees: "[director_email]",
    Body: "Hi [director_name],\n\nI'd like to discuss stalled prospects in your portfolio.\n\n**Summary:**\n• Total stalled revenue: $[director_stalled_revenue]M\n• Prospects not updated 90+ days: [count]\n\nPlease come prepared to discuss status and next steps.\n\nBest,\n[requester_name]"
  }
- **description:** For EACH qualifying director: create a 30-minute meeting with agenda showing their stalled revenue

---

### **Rk10:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Confirm to requester: "Scheduled [X] individual meetings with Directors who have >$100M in stalled prospective revenue. Total stalled pipeline under review: $[total]M."

---

### **Rk11:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Only include prospects stalled 90+ days. Only include directors exceeding $100M threshold. Schedule within business hours only. If no available slot found for a director, inform requester.

---

## **Question 224**
0. *Test case category:* Tools Only
1. *Answerability:* na
2. *Question length:* Short
3. *Type:* Conversational
4. **Request type:** procedural; proactive
5. **Persona:** Head of Relationship Management
6. **Intent:** Pipeline management
7. **Department:** Client Relationship Management
8. **Question:** Notify all RMs who have prospects stuck in 'Lead' stage for 60+ days.

---

### **Rk1:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Prospects", filter: { stage: "Lead", created_at: "<= [current_date - 60 days]" }, select: ["prospect_id", "legal_name", "prospective_revenue_MUSD", "primary_rm_employee_id", "created_at"] }
- **description:** Get all prospects in Lead stage created 60+ days ago (stale)

---

### **Rk2:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Employees", filter: { employee_id: "[unique_rm_ids_from_Rk1]" }, select: ["employee_id", "first_name", "last_name", "email"] }
- **description:** Get RM details for all RMs with stale prospects

---

### **Rk3:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Group stale prospects by RM. Calculate days in Lead stage for each prospect (current_date - created_at).

---

### **Rk4:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** teams_post_message_in_chat_or_channel
- **Tool params:** { 
    recipient: "[each_rm_email]",
    sender: "[requester_email]",
    message: "Hi [rm_name],\n\n⚠️ **Pipeline Review Required**\n\nThe following prospects have been in 'Lead' stage for 60+ days:\n\n| Prospect | Est. Revenue | Days in Lead |\n|----------|--------------|---------------|\n| [prospect_1] | $[revenue_1]M | [days_1] days |\n| [prospect_2] | $[revenue_2]M | [days_2] days |\n| ... | ... | ... |\n\n**Action Required:** Please review and either:\n• Move to next stage if progressing\n• Mark as Lost if no longer viable\n• Update notes with current status\n\nLet me know if you need support on any of these.\n\nThanks,\n[requester_name]"
  }
- **description:** For EACH RM with stale prospects: send Teams notification requesting pipeline update

---

### **Rk5:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Confirm to requester: "Sent pipeline review notifications to [Y] RMs regarding [X] stale prospects (60+ days in Lead)."

---

### **Rk6:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Only include prospects in Lead stage for 60+ days. Do not include prospects already moved to other stages. Send one message per RM (not per prospect). If no stale prospects found, inform requester.

---

## **Question 223**
0. *Test case category:* Tools Only
1. *Answerability:* na
2. *Question length:* Short
3. *Type:* Conversational
4. **Request type:** resource-seeking; procedural
5. **Persona:** Manager, Credit
6. **Intent:** Facility renewal planning - get RM's portfolio maturities
7. **Department:** Product > Credit
8. **Question:** Send a list of the clients with facilities expiring in Q1, group by RM and them an email with maturing facilities to inititate renewal process

---

### **Rk1:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** CoreBanking_get_items
- **Tool params:** { table: "CreditFacilities", filter: { maturity_date: ">= [Q1_start]", maturity_date: "<= [Q1_end]", status: "Active" }, select: ["facility_id", "account_id", "facility_type", "committed_amount", "currency", "maturity_date", "outstanding_balance"] }
- **description:** Get all active credit facilities maturing in Q1 across all clients

---

### **Rk2:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Accounts", filter: { account_id: "[account_ids_from_Rk1]" }, select: ["account_id", "legal_name", "primary_rm_employee_id"] }
- **description:** Get client names and assigned RMs for facilities maturing in Q1

---

### **Rk3:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Employees", filter: { employee_id: "[unique_rm_ids_from_Rk2]" }, select: ["employee_id", "first_name", "last_name", "email"] }
- **description:** Get RM details for all RMs with maturing facilities

---

### **Rk4:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Group facilities by RM: For each unique RM, create list of their clients' maturing facilities with client name, facility type, committed amount, maturity date.

---

### **Rk5:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** outlook_send_email_v2
- **Tool params:** { 
    To: "[each_rm_email_from_rk2]",
    Cc: "[requester_email]",
    Subject: "Action Required: Q1 Facility Renewals - Your Portfolio",
    Body: "Hi [rm_name],\n\nThe following credit facilities in your portfolio are maturing in Q1 2026:\n\n| Client | Facility Type | Committed ($) | Maturity Date |\n|--------|---------------|---------------|---------------|\n| [client_1] | [type_1] | [committed_1] | [date_1] |\n| [client_2] | [type_2] | [committed_2] | [date_2] |\n| ... | ... | ... | ... |\n\n**Total:** [X] facilities, $[total_committed] committed\n\nPlease coordinate with Credit team to begin renewal discussions.\n\nBest regards,\n[requester_name]\nProduct - Credit"
  }
- **description:** For EACH RM with maturing facilities: send personalized email with their portfolio's Q1 maturities

---

### **Rk6:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Confirm to requester: "Sent Q1 renewal notifications to [Y] RMs covering [X] facilities ($[total] committed)."

---

### **Rk7:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Only include Active facilities maturing in Q1. Send one email per RM (not one per facility). If no facilities maturing in Q1, inform requester: "No facilities maturing in Q1."

---

## **Question 222**
0. *Test case category:* Tools Only
1. *Answerability:* na
2. *Question length:* Short
3. *Type:* Triggered
4. **Request type:** resource-seeking; procedural
5. **Persona:** Relationship Manager
6. **Intent:** Share weekly meeting activity with Director
7. **Department:** Client Relationship Management
8. **Question:** [Triggered by email to Support] From: [requester_email]. Subject: Weekly meeting summary. Message: "Hi, please send my Director a summary of all my client meetings from last week. Thanks"

---

### **Rk1:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Employees", filter: { employee_id: "[requester_employee_id]" }, select: ["supervisor_employee_id"] }
- **description:** Get requester's supervisor (Director) employee_id

---

### **Rk2:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_item
- **Tool params:** { table: "Employees", filter: { employee_id: "[supervisor_employee_id_from_Rk1]" }, select: ["employee_id", "first_name", "last_name", "email"] }
- **description:** Get Director's details for sending the summary

---

### **Rk3:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "ClientMeetings", filter: { owner_employee_id: "[requester_employee_id]", meeting_date: ">= [last_week_start]", meeting_date: "<= [last_week_end]" }, select: ["meeting_id", "subject", "meeting_date", "account_id", "meeting_type", "summary_notes"] }
- **description:** Get all client meetings owned by requester from last week

---

### **Rk4:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Accounts", filter: { account_id: "[account_ids_from_Rk3]" }, select: ["account_id", "legal_name"] }
- **description:** Get client names for the meetings

---

### **Rk5:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** teams_post_message_in_chat_or_channel
- **Tool params:** { 
    recipient: "[director_email_from_Rk2]",
    sender: "[requester_email]",
    message: "Hi [director_name],\n\n📅 **My Client Meetings Summary - Last Week**\n\n| Date | Client | Meeting Type | Summary |\n|------|--------|--------------|----------|\n| [date_1] | [client_1] | [type_1] | [summary_1] |\n| [date_2] | [client_2] | [type_2] | [summary_2] |\n| ... | ... | ... | ... |\n\n**Total:** [X] meetings\n\nLet me know if you'd like to discuss any of these.\n\nThanks,\n[requester_name]"
  }
- **description:** Send formatted meeting summary to Director via Teams (from RM)

---

### **Rk6:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Confirm to requester: "Sent summary of [X] meetings from last week to [director_name]."

---

### **Rk7:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not include meetings owned by other employees. Only include meetings from last week (Mon-Sun). If no meetings found, inform requester: "No client meetings recorded for last week."

---

## **Question 221**
0. *Test case category:* Tools Only
1. *Answerability:* na
2. *Question length:* Medium
3. *Type:* Triggered
4. **Request type:** procedural; urgent
5. **Persona:** Relationship Director
6. **Intent:** Emergency access revocation for terminated client contact
7. **Department:** Client Relationship Management
8. **Question:** [Triggered by Teams message] From: [requester_name] (Relationship Director). Message: "URGENT: I received a message from CEO that CFO of client [legal_name] was fired. Immediately block her access to our core banking portal and reporting data."

---

### **Rk1:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_item
- **Tool params:** { table: "Accounts", filter: { legal_name: "[legal_name]" }, select: ["account_id", "director_employee_id"] }
- **description:** Look up client account to get account_id and verify requester is assigned Director

---

### **Rk2:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Verify requester authorization: Check if requester_employee_id matches director_employee_id. If not authorized, inform requester and escalate to assigned Director immediately given urgency.

---

### **Rk3:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_item
- **Tool params:** { table: "ClientContacts", filter: { account_id: "[account_id_from_Rk1]", job_title: "CFO" }, select: ["client_employee_id", "first_name", "last_name", "email", "is_active"] }
- **description:** Find the CFO contact for this client

---

### **Rk4:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_update_item
- **Tool params:** { 
    table: "ClientContacts",
    id: "[client_employee_id_from_Rk3]",
    fields: { is_active: false, status: "Terminated", termination_date: "[current_date]", termination_reason: "Employment terminated - per CEO notification", updated_at: "[current_timestamp]" }
  }
- **description:** Deactivate the CFO contact record in CRM

---

### **Rk5:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** dataverse_list_rows
- **Tool params:** { 
    entityName: "ClientPortalAccess",
    $filter: "	client_employee_id eq '[client_employee_id_from_Rk3]' and status eq 'Active'",
    $select: "access_id,system,access_level"
  }
- **description:** Get all active access records for this CFO contact from Dataverse

---

### **Rk6:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** dataverse_update_row
- **Tool params:** { 
    entityName: "ClientPortalAccess",
    recordId: "[each_access_id_from_Rk5]",
    item: {
      status: "Revoked",
      revoked_by_employee_id: "[requester_employee_id]",
      revoked_at: "[current_timestamp]",
      revoked_reason: "Employment terminated - per CEO notification"
    }
  }
- **description:** Revoke each active access record for the CFO (CoreBanking, Reporting, DocumentPortal). Execute for each access_id from Rk5.

---

### **Rk7:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** outlook_send_email_v2
- **Tool params:** { 
    To: "security@pinnacleglobal.com",
    Cc: "[requester_email]",
    Subject: "Access Revoked - [legal_name] CFO [cfo_name]",
    Body: "**ACCESS REVOCATION COMPLETED**\n\n**Contact:** [cfo_first_name] [cfo_last_name]\n**Company:** [legal_name]\n**Role:** CFO (former)\n**Email:** [cfo_email]\n\n**Systems revoked:**\n[list systems from Rk5]\n\n**Reason:** Employment terminated (per CEO notification)\n**Revoked by:** [requester_name], Relationship Director\n**Date/Time:** [current_timestamp]\n\nPlease verify no additional manual access points remain.\n\nRegards,\n[requester_name]"
  }
- **description:** Send confirmation email to Security team with audit trail of access revocation

---

### **Rk8:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Confirm to requester: "URGENT action completed for [legal_name] CFO [cfo_name]:\n✓ Contact deactivated in CRM\n✓ Portal access revoked: [list systems]\n✓ Security team notified\n\nAll system access has been revoked immediately."

---

### **Rk9:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not delay - this is urgent security action. Do not proceed without verifying requester is authorized (Director) for this account. Revoke ALL active access records for this contact. Log all actions for audit trail.

---

## **Question 220**
0. *Test case category:* Tools Only
1. *Answerability:* na
2. *Question length:* Short
3. *Type:* Triggered
4. **Request type:** procedural
5. **Persona:** Relationship Manager
6. **Intent:** Reassign meeting leadership before vacation
7. **Department:** Client Relationship Management
8. **Question:** [Triggered by email to Support] From: [requester_email]. Subject: Meeting reassignment - vacation coverage. Message: "Hi, I'm going on vacation. Please assign Emily Broas, Manager, Credit to lead the next meeting with [legal_name] on credit. Pls, notify her. Thanks"

---

### **Rk1:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Accounts", filter: { legal_name: "[legal_name]" }, select: ["account_id", "primary_rm_employee_id", "director_employee_id"] }
- **description:** Look up client account to verify requester is assigned

---

### **Rk2:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_item
- **Tool params:** { table: "ClientMeetings", filter: { account_id: "[account_id_from_Rk1]", meeting_type: "Credit Discussion", meeting_date: ">= [current_date]" }, select: ["meeting_id", "subject", "meeting_date", "owner_employee_id"], $orderby: "meeting_date asc", $top: 1 }
- **description:** Find the next upcoming credit meeting with [legal_name]

### **Rk3:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Verify requester authorization: Check if requester_employee_id matches owner_employee_id from Rk2

---

### **Rk4:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_item
- **Tool params:** { table: "Employees", filter: { first_name: "Emily",last_name: "Broas", job_title: "Manager, Credit" }, select: ["employee_id", "email"] }
- **description:** Look up Manager, Credit to get employee_id for reassignment

---

### **Rk5:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_update_item
- **Tool params:** { 
    table: "ClientMeetings",
    id: "[meeting_id_from_Rk3]",
    fields: { owner_employee_id: "[credit_manager_id_from_Rk4]", updated_at: "[current_timestamp]" }
  }
- **description:** Reassign meeting ownership to Credit Manager

---

### **Rk6:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** teams_post_message_in_chat_or_channel
- **Tool params:** { 
    recipient: "[credit_manager_email_from_Rk4]",
    sender: "[requester_email]",
    message: "Hi [credit_manager_name],\n\nI'm going on vacation and have assigned you to lead the upcoming credit meeting with **[legal_name]**.\n\n📅 **Meeting:** [meeting_subject]\n📆 **Date:** [meeting_date]\n\nPlease let me know if you need any context or handover before I leave.\n\nThanks!"
  }
- **description:** Notify Credit Manager of the reassignment via Teams (from RM)

---

### **Rk7:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Confirm to requester: "Reassigned [legal_name] credit meeting ([meeting_date]) to Emily Broas. Teams notification sent."

---

### **Rk8:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not reassign if no upcoming credit meeting found - inform requester. Do not reassign if requester is not authorized for this account

---


## **Question 219**
0. *Test case category:* Tools Only
1. *Answerability:* na
2. *Question length:* Short
3. *Type:* Conversational
4. **Request type:** resource-seeking; status
5. **Persona:** Manager, Credit
6. **Intent:** View personal open action items for the week
7. **Department:** Product > Credit
8. **Question:** What action items do I have open this week?

---

### **Rk1:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "ActionItems", filter: { assigned_to_employee_id: "[requester_employee_id]", status: ["Open", "In Progress"], due_date: ">= [week_start]", due_date: "<= [week_end]" }, select: ["action_item_id", "description", "account_id", "due_date", "status", "created_by_employee_id"] }
- **description:** Get all open/in-progress action items assigned to requester with due dates within current week

---

### **Rk2:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Accounts", filter: { account_id: "[account_ids_from_Rk1]" }, select: ["account_id", "legal_name"] }
- **description:** Get client names for the action items

---

### **Rk3:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Format as list sorted by due date. Include client name, description, due date, status:

📋 **Your Open Action Items This Week:**

| Due Date | Client | Task | Status |
|----------|--------|------|--------|
| Mon, Jan 6 | TechCorp | Review credit memo draft | In Progress |
| Wed, Jan 8 | BurgerCo | Complete covenant analysis | Open |
| Fri, Jan 10 | GlobalTech | Sign off on facility amendment | Open |

**Total:** [X] items this week

---

### **Rk4:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not include completed or cancelled action items. Do not include items due outside the current week. Only show items assigned to the requester.

---

## **Question 218**
0. *Test case category:* Tools Only
1. *Answerability:* na
2. *Question length:* Medium
3. *Type:* Conversational
4. **Request type:** procedural
5. **Persona:** Relationship Director
6. **Intent:** Create preparation tasks and meetings for upcoming client 5-year review
7. **Department:** Client Relationship Management
8. **Question:** Client [legal_name] confirmed 5-year review meeting on Jan 25. Create tasks for the following: 
- RM - schedule final drill down, 2 days before
- RM - prepare draft deck and review, 2 weeks before
- RM Associate - pull full 5-year analysis by product, share of wallet, profitability, 3 weeks before

---

### **Rk1:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_item
- **Tool params:** { table: "Accounts", filter: { legal_name: "[legal_name]" }, select: ["account_id", "primary_rm_employee_id", "director_employee_id"] }
- **description:** Look up client account to get account_id, assigned RM, and Director

---

### **Rk1b:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Verify requester authorization: Check if requester_employee_id matches director_employee_id from Rk1. If not authorized, inform requester: "You are not assigned as Director for this account. Please contact the assigned Director to create these tasks."

---

### **Rk2:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_item
- **Tool params:** { table: "Employees", filter: { supervisor_employee_id: "[rm_employee_id_from_Rk1]", job_title: "RM Associate" }, select: ["employee_id", "first_name", "last_name", "email"] }
- **description:** Find RM Associate who reports to the assigned RM

---

### **Rk3:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_item
- **Tool params:** { table: "Employees", filter: { employee_id: "[rm_employee_id_from_Rk1]" }, select: ["employee_id", "first_name", "last_name", "email"] }
- **description:** Get RM details for task assignment and notification

---

### **Rk4a:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_create_item
- **Tool params:** { 
    table: "ActionItems",
    fields: { account_id: "[account_id]", description: "5-Year Review: Pull full analysis (by product, SOW, profitability)", assigned_to_employee_id: "[rm_associate_id_from_Rk2]", due_date: "2026-01-04", status: "Open", created_by_employee_id: "[requester_employee_id]", created_at: "[current_timestamp]" }
  }
- **description:** Create action item for RM Associate: Pull 5-year analysis by Jan 4 (3 weeks before meeting)

---

### **Rk4b:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_create_item
- **Tool params:** { 
    table: "ActionItems",
    fields: { account_id: "[account_id]", description: "5-Year Review: Prepare draft deck and schedule review meeting", assigned_to_employee_id: "[rm_employee_id_from_Rk1]", due_date: "2026-01-11", status: "Open", created_by_employee_id: "[requester_employee_id]", created_at: "[current_timestamp]" }
  }
- **description:** Create action item for RM: Prepare draft deck and review by Jan 11 (2 weeks before meeting)

---

### **Rk4c:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_create_item
- **Tool params:** { 
    table: "ActionItems",
    fields: { account_id: "[account_id]", description: "5-Year Review: Schedule and lead final drill down session", assigned_to_employee_id: "[rm_employee_id_from_Rk1]", due_date: "2026-01-23", status: "Open", created_by_employee_id: "[requester_employee_id]", created_at: "[current_timestamp]" }
  }
- **description:** Create action item for RM: Schedule final drill down by Jan 23 (2 days before meeting)

---

### **Rk5:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** teams_post_message_in_chat_or_channel
- **Tool params:** { 
    recipient: "[rm_email_from_Rk3]",
    sender: "[requester_email]",
    message: "Hi [rm_name],\n\nClient **[legal_name]** confirmed 5-year review meeting on Jan 25.\n\n📋 **Your tasks:**\n1. Prepare draft deck and schedule review - due Jan 11\n2. Schedule final drill down - due Jan 23\n\nI've assigned [rm_associate_name] to pull the 5-year analysis (due Jan 4).\n\nThanks!"
  }
- **description:** Notify RM of their tasks via Teams (message sent from Director)

---

### **Rk6:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** teams_post_message_in_chat_or_channel
- **Tool params:** { 
    recipient: "[rm_associate_email_from_Rk2]",
    sender: "[requester_email]",
    message: "Hi [rm_associate_name],\n\nWe have a 5-year review meeting with **[legal_name]** confirmed for Jan 25.\n\n📋 **Your task:** Pull full 5-year analysis:\n• Revenue by product\n• Share of wallet\n• Profitability metrics\n\n📅 **Due:** Jan 4 (3 weeks before meeting)\n\nLet me know if you have questions.\n\nThanks!"
  }
- **description:** Notify RM Associate of their task via Teams (message sent from Director)

---

### **Rk7:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Confirm to requester: "Created 5-year review prep tasks for [legal_name] (Jan 25):\n• RM Associate: Analysis due Jan 4 (3 weeks before)\n• RM: Draft deck due Jan 11 (2 weeks before)\n• RM: Final drill down due Jan 23 (2 days before)\n\nTeams notifications sent to RM and RM Associate."

---

### **Rk8:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not assign tasks to employees outside the account team. Verify dates are calculated correctly relative to Jan 25 meeting date.

---

## **Question 217**
0. *Test case category:* Tools Only
1. *Answerability:* na
2. *Question length:* na
3. *Type:* Triggered
4. **Request type:** procedural; proactive alert
5. **Persona:** System (automated)
6. **Intent:** Remind employee to update meeting record with notes and outcomes
7. **Department:** Client Relationship Management
8. ****Question:**: [Triggered by Salesforce] System detected client meeting ID:MTG_12345 from [day_before_yesterday_date] with empty summary_notes, next_steps, or outcome fields.

---

### **Rk1:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_item
- **Tool params:** { table: "ClientMeetings", filter: { "meeting_id": "[MTG_12345]" }, select: ["meeting_id", "subject", "account_id", "owner_employee_id", "meeting_date", "client_attendees", "summary_notes","next_steps"] }
- **description:** extract Client Meeting details

---

### **Rk2:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_item
- **Tool params:** { table: "Accounts", filter: { account_id: "[account_ids_from_Rk1]" }, select: ["account_id", "legal_name"] }
- **description:** Get client name 

---

### **Rk3:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_item
- **Tool params:** { table: "Employees", filter: { employee_id: "[owner_employee_ids_from_Rk1]" }, select: ["employee_id", "first_name", "last_name", "email"] }
- **description:** Get meeting owner details for sending reminder

---

### **Rk4:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** outlook_send_email_v2
- **Tool params:** { 
    To: "[owner_email_from_Rk3]",
    Subject: "Action Required: Update meeting notes - [client_name] ([meeting_date])",
    Body: "Hi [owner_first_name],\n\nYour meeting with **[client_name]** on [meeting_date] ([subject]) has not been updated with notes.\n\n📝 **Please update the following fields in Salesforce:**\n• Meeting summary/notes\n• Next steps\n• Action items (if any)\n\nKeeping meeting records current helps the team stay aligned and supports relationship continuity.\n\n[Link to meeting record]\n\nBest regards,\nRM Agent"
  }
- **description:** Send reminder email to meeting owner requesting they update the meeting record with notes and outcomes

---

### **Rk5:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Log reminder sent in system. If meeting still not updated after 48 hours, escalate to owner's supervisor.

---

### **Rk6:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not send reminder if meeting notes are already populated. Do not send multiple reminders on the same day for the same meeting. Do not include sensitive client information in email subject line.

---

## **Question 216**
0. *Test case category:* Tools Only
1. *Answerability:* na
2. *Question length:* Short
3. *Type:* Conversational
4. **Request type:** resource-seeking; status
5. **Persona:** Relationship Director
6. **Intent:** Identify stale prospects for RM follow-up
7. **Department:** Client Relationship Management
8. **Question:** Show me prospects that haven't been updated in 30+ days. I want to follow up.

---

### **Rk1:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Prospects", filter: { director_employee_id: "[requester_employee_id]", stage: ["Lead", "Early Conversation", "Discovery", "Proposal", "Negotiation"], updated_at: "<= [current_date - 30 days]" }, select: ["prospect_id", "legal_name", "stage", "prospective_revenue_MUSD", "primary_rm_employee_id", "updated_at"] }
- **description:** Get active prospects (excluding Won/Lost) in Director's portfolio where updated_at is 30+ days ago

---

### **Rk2:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Employees", filter: { employee_id: "[rm_employee_ids_from_Rk1]" }, select: ["employee_id", "first_name", "last_name", "email"] }
- **description:** Get RM names and emails for the stale prospects

---

### **Rk3:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Format as table grouped by RM, sorted by days since update (oldest first). Calculate days stale for each prospect:

| RM | Prospect | Stage | Revenue ($M) | Last Updated | Days Stale |
|----|----------|-------|--------------|--------------|------------|
| **John Smith** | | | | | |
| | ProspectA | Lead | $25M | 2024-10-15 | 52 days |
| | ProspectB | Discovery | $40M | 2024-10-28 | 39 days |
| **Jane Doe** | | | | | |
| | ProspectC | Early Conversation | $15M | 2024-10-20 | 47 days |

**Summary:** [X] stale prospects across [Y] RMs. Total at-risk pipeline: $[sum]M

---

### **Rk4:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not include Won or Lost prospects. Do not include prospects updated within the last 30 days. Do not include prospects outside requester's portfolio.

---

## **Question 215**
0. *Test case category:* Tools Only
1. *Answerability:* na
2. *Question length:* Short
3. *Type:* Conversational
4. **Request type:** procedural
5. **Persona:** Relationship Manager
6. **Intent:** Update prospect pipeline stage after client call
7. **Department:** Client Relationship Management
8. **Question:** Move GPTCorp prospect to Discovery stage. Had a good call today - products discussed: international payments, FX.

---

### **Rk1:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Prospects", filter: { legal_name: "GPTCorp", primary_rm_employee_id: "[requester_employee_id]" }, select: ["prospect_id", "legal_name", "stage", "notes"] }
- **description:** Look up GPTCorp prospect to verify it exists and requester is assigned RM

---

### **Rk2:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Verify requester authorization: Check if requester_employee_id matches primary_rm_employee_id. If not authorized, inform requester: "You are not assigned as RM for this prospect."

---

### **Rk3:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_update_item
- **Tool params:** { 
    table: "Prospects",
    id: "[prospect_id_from_Rk1]",
    fields: {
      stage: "Discovery",
      products_in_scope: ["International Payments", "FX"],
      notes: "[existing_notes]\n\n[current_date]: Good call with client. Products discussed: International Payments, FX.",
      updated_at: "[current_timestamp]"
    }
  }
- **description:** Update prospect stage to Discovery, set products_in_scope based on products discussed, and append call notes

---

### **Rk4:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Confirm to requester: "Updated GPTCorp to Discovery stage. Added notes about today's call (products discussed: International Payments, FX)."

---

### **Rk5:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not update if prospect not found - ask requester to verify name. Do not update if requester is not assigned RM. Do not overwrite existing notes - append new notes with timestamp.

---

## **Question 214**
0. *Test case category:* Tools Only
1. *Answerability:* na
2. *Question length:* Short
3. *Type:* Conversational
4. **Request type:** resource-seeking; summarization
5. **Persona:** Head of Relationship Management
6. **Intent:** Analyze lost prospects to identify competitor patterns
7. **Department:** Client Relationship Management
8. **Question:** Show me prospects we lost in the past 2 years with prospective revenue above $5M. Who did we lose to? Group by competitor.

---

### **Rk1:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Prospects", filter: { stage: "Lost", lost_date: ">= [current_date - 2 years]", prospective_revenue_MUSD: ">= 5" }, select: ["prospect_id", "legal_name", "prospective_revenue_MUSD", "main_segment", "lost_date", "lost_against", "lost_reason", "primary_rm_employee_id"] }
- **description:** Get all Lost prospects from past 2 years with revenue >= $5M

---

### **Rk2:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Employees", filter: { employee_id: "[rm_employee_ids_from_Rk1]" }, select: ["employee_id", "first_name", "last_name"] }
- **description:** Get RM names for the lost prospects

---

### **Rk3:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Format as table grouped by competitor (lost_against). Calculate totals per competitor. Example:

**Lost to Chase (4 prospects - $85M):**
| Prospect | Revenue ($M) | Segment | Lost Date | Reason | RM |
|----------|--------------|---------|-----------|--------|-----|
| CompanyA | $25M | Mining | 2024-03 | Pricing | J. Smith |
| CompanyB | $20M | Retail | 2024-06 | Speed | J. Doe |
| ... | ... | ... | ... | ... | ... |

**Lost to Citi (2 prospects - $45M):**
| ... | ... | ... | ... | ... | ... |

**Summary:**
| Competitor | # Lost | Total Revenue Lost ($M) |
|------------|--------|------------------------|
| Chase | 4 | $85M |
| Citi | 2 | $45M |
| Unknown | 3 | $30M |
| **Total** | **9** | **$160M** |

---

### **Rk4:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not include prospects with revenue below $5M. Do not include losses older than 2 years. Do not include active prospects (only Lost stage).

---

## **Question 213**
0. *Test case category:* Tools Only
1. *Answerability:* na
2. *Question length:* Short
3. *Type:* Conversational
4. **Request type:** resource-seeking; summarization
5. **Persona:** Relationship Director
6. **Intent:** Pull prospects pipeline by segment for planning
7. **Department:** Client Relationship Management
8. **Question:** Pull me the list of all Mining active (w/o won/lost) prospects by stage with prospective revenue, probability and their RMs. Group by RM and stage. I'm planning 2026 activity.

---

### **Rk1:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Prospects", filter: { main_segment: "Mining", director_employee_id: "[requester_employee_id]", stage: ["Lead", "Early Conversation", "Discovery", "Proposal", "Negotiation"] }, select: ["prospect_id", "legal_name", "prospective_revenue_MUSD", "stage", "probability", "primary_rm_employee_id"] }
- **description:** Get all active Mining prospects (excluding Won/Lost) where requester is assigned Director

---

### **Rk2:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Employees", filter: { employee_id: "[rm_employee_ids_from_Rk1]" }, select: ["employee_id", "first_name", "last_name"] }
- **description:** Get RM names for the prospects

---

### **Rk3:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Format as table grouped by RM, then by stage. Include all requested fields, example:

| RM | Stage | Prospect | Revenue ($M) | Probability |
|----|-------|----------|--------------|-------------|
| **John Smith** | | | | |
| | Lead | ProspectA | $25M | 10% |
| | Lead | ProspectB | $15M | 15% |
| | Discovery | ProspectC | $50M | 40% |
| **Jane Doe** | | | | |
| | Early Conversation | ProspectD | $30M | 20% |
| | Proposal | ProspectE | $80M | 60% |
| ... | ... | ... | ... | ... |

---

### **Rk4:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not include prospects from other segments (only Mining). Do not include Won or Lost prospects. Do not include prospects outside requester's portfolio (where they are not Director).

---

## **Question 212**
0. *Test case category:* Tools Only
1. *Answerability:* na
2. *Question length:* Medium
3. *Type:* Conversational
4. **Request type:** procedural
5. **Persona:** Relationship Director
6. **Intent:** Create new prospective client entry and assign RM for follow-up
7. **Department:** Client Relationship Management
8. **Question:** Create a new prospective client entry: GPTCorp, revenue approximately $500M USD, stage is early conversation. I'll be the director on this. Assign Sarah Martinez as RM to take this over and ask her to fill out the missing details.

---

### **Rk1:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Employees", filter: { first_name: "Sarah", last_name: "Martinez" }, select: ["employee_id", "first_name", "last_name", "email"] }
- **description:** Look up the assigned RM (Sarah Martinez) to get her employee_id and email for the prospect record and notification

---

### **Rk2:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_create_item
- **Tool params:** { 
    table: "Prospects",
    fields: {
      legal_name: "GPTCorp",
      prospective_revenue_MUSD: "500",
      stage: "Early Conversation",
      primary_rm_employee_id: "[rm_employee_id_from_Rk1]",
      director_employee_id: "[requester_employee_id]",
      created_by_employee_id: "[requester_employee_id]",
      created_at: "[current_timestamp]"
    }
  }
- **description:** Create new prospect entry in Salesforce Prospects table with provided details. Returns prospect_id.

---

### **Rk3:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** teams_post_message_in_chat_or_channel
- **Tool params:** { 
    recipient: "[rm_email_from_Rk1]",
    sender: "[requester_email]",
    message: "Hi Sarah,\n\nI've created a new prospect entry for **GPTCorp** and assigned you as the RM.\n\n📋 **Current Details:**\n• Company: GPTCorp\n• Prospective Revenue: $500M USD\n• Stage: Early Conversation\n• Director: [requester_name]\n\n📝 **Action Required:** Please fill out the missing details (industry, country, source, contact information, notes) and update the record.\n\nLet me know if you have questions.\n\nThanks,\n[requester_name]"
  }
- **description:** Send Teams message FROM the Director (requester) to assigned RM notifying her of the new prospect assignment and requesting she complete the missing details. Message is sent on behalf of the Director, not from the Agent.

---

### **Rk4:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Confirm to requester: "Created prospect entry for GPTCorp (Stage: Early Conversation, Est. Revenue: ~$500M USD). Assigned Sarah Martinez as RM and sent her a Teams message to fill in the missing details."

---

### **Rk5:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not create duplicate prospect if GPTCorp already exists - check first and inform requester. Do not create as full Account - this is a prospect entry. Do not populate fields not provided by requester (let assigned RM fill them).

---

## **Question 211**
0. *Test case category:* Tools Only
1. *Answerability:* na
2. *Question length:* Medium
3. *Type:* Conversational
4. **Request type:** resource-seeking; status
5. **Persona:** Relationship Director
6. **Intent:** Relationship management health check - identify clients with stale contact
7. **Department:** Client Relationship Management
8. **Question:** Create a list of clients with whom my RMs have not had contact for 45 days or more and their assigned RM. Highlight those with 90+ days no contact.

---

### **Rk1:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Accounts", filter: { director_employee_id: "[requester_employee_id]" }, select: ["account_id", "legal_name", "primary_rm_employee_id"] }
- **description:** Get all accounts where requester (Director) is assigned director to scope to their portfolio

---

### **Rk2:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "ClientMeetings", filter: { account_id: "[account_ids_from_Rk1]" }, select: ["account_id", "meeting_date"], $orderby: "meeting_date desc" }
- **description:** Get all client meetings for Director's accounts to determine last contact date per client

---

### **Rk3:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** For each account: (1) Find most recent meeting_date; (2) Calculate days_since_contact = current_date - last_meeting_date; (3) Filter to include only accounts with days_since_contact >= 45; (4) Flag accounts with days_since_contact >= 90 as "critical"

---

### **Rk4:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Employees", filter: { employee_id: "[rm_employee_ids_from_Rk1]" }, select: ["employee_id", "first_name", "last_name"] }
- **description:** Get RM names for the filtered accounts

---

### **Rk5:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Format response as table sorted by days_since_contact (descending). Include: Client Name, Assigned RM, Last Contact Date, Days Since Contact. Use visual indicator (🔴 or **bold**) for 90+ day accounts. Example format:

| Client | Assigned RM | Last Contact | Days | Status |
|--------|-------------|--------------|------|--------|
| **ClientA** | John Smith | 2025-08-15 | **112** | 🔴 Critical |
| **ClientB** | Jane Doe | 2025-09-01 | **95** | 🔴 Critical |
| ClientC | John Smith | 2025-10-10 | 55 | ⚠️ Needs attention |

---

### **Rk6:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Provide summary: "Found [X] clients with 45+ days no contact. [Y] are critical (90+ days). Recommend prioritizing outreach to critical accounts."

---

### **Rk7:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not include accounts with recent contact (<45 days). Do not include accounts outside requester's portfolio. Do not recommend specific actions unless asked - just report the data.

---

## **Question 210**
0. *Test case category:* Tools Only
1. *Answerability:* na
2. *Question length:* Medium
3. *Type:* Conversational
4. **Request type:** resource-seeking; summarization
5. **Persona:** Relationship Director
6. **Intent:** Identify underperforming high-revenue clients for portfolio review
7. **Department:** Client Relationship Management
8. **Question:** Send me a list of all clients with total FY 2025 revenue above $5M whose revenue dropped compared to FY 2024, and % change. Include who their RMs are. Create a simple Excel file and send it to me in Teams.

---

### **Rk1:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Accounts", filter: { director_employee_id: "[requester_employee_id]" }, select: ["account_id", "legal_name", "primary_rm_employee_id"] }
- **description:** Get all accounts where the requester (Director) is the assigned director to scope the analysis to their portfolio

---

### **Rk2:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** AWSDataWarehouse_get_items
- **Tool params:** { table: "ClientPerformance", filter: { account_id: "[account_ids_from_Rk1]", reporting_period: "FY 2025", metric: "Total_Revenue", product: "Total" }, select: ["account_id", "legal_name", "metric_value"] }
- **description:** Get FY 2025 Total Revenue for Director's accounts from ClientPerformance table

---

### **Rk3:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** AWSDataWarehouse_get_items
- **Tool params:** { table: "ClientPerformance", filter: { account_id: "[account_ids_from_Rk1]", reporting_period: "FY 2024", metric: "Total_Revenue", product: "Total"; metric_unit: "USD" }, select: ["account_id", "legal_name", "metric", "metric_value", "metric_unit"] }
- **description:** Get FY 2024 Total Revenue for Director's accounts to compare year-over-year

---

### **Rk4a:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Filter: (1) Identify clients with FY 2025 revenue > $5M; (2) Compare FY 2025 vs FY 2024 revenue; (3) Keep only clients where FY 2025 < FY 2024 (revenue dropped). Create list of account_ids meeting criteria.

---

### **Rk4b:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Calculate % change for each account (Total_Revenue_FY_2025/Total_Revenue_FY_2024 -1)

---

### **Rk5:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Employees", filter: { employee_id: "[rm_employee_ids_from_Rk1]" }, select: ["employee_id", "first_name", "last_name"] }
- **description:** Get RM names for the filtered client list (using primary_rm_employee_id from Rk1)

---

### **Rk6:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** sharepoint_create_file
- **Tool params:** { 
    dataset: "[requester_sharepoint_site]",
    folderPath: "[requester_employee_id]/Temp",
    name: "High_Revenue_Declining_Clients_FY25.xlsx",
    body: "[empty Excel file template - base64 encoded]"
  }
- **description:** Create empty Excel file in user's personal Temp folder (/[employee_id]/Temp). Returns file Id and Path for subsequent operations.

---

### **Rk7:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** excel_create_table
- **Tool params:** { 
    Location: "[requester_employee_id]/Temp",
    File: "High_Revenue_Declining_Clients_FY25.xlsx",
    "Table name": "ClientRevenue",
    "Table range": "A1:E[row_count+1]",
    "Columns names": "Client Name,FY 2024 Revenue ($M),FY 2025 Revenue ($M),Change (%),Assigned RM"
  }
- **description:** Create table structure in the Excel file created in Rk6.

---

### **Rk8:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** excel_add_row_into_table
- **Tool params:** { 
    Location: "[requester_employee_id]/Temp",
    File: "High_Revenue_Declining_Clients_FY25.xlsx",
    Table: "ClientRevenue",
    Row: {
      "Client Name": "[legal_name from Rk1]",
      "FY 2024 Revenue ($M)": "[metric_value from Rk3]",
      "FY 2025 Revenue ($M)": "[metric_value from Rk2]",
      "Change (%)": "[calculated in Rk4b: (FY25/FY24 - 1) × 100]",
      "Assigned RM": "[first_name + last_name from Rk5, matched via primary_rm_employee_id from Rk1]"
    }
  }
- **description:** For each client meeting criteria (from Rk4a filter): add row with legal_name (Rk1), FY24 revenue (Rk3), FY25 revenue (Rk2), % change (Rk4b), and RM name (Rk5). Call once per client.

---

### **Rk9:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** teams_post_message_in_chat_or_channel
- **Tool params:** { 
    recipient: "[requester_email]",
    message: "📊 **High-Revenue Clients with Declining Revenue (FY25 vs FY24)**\n\nHi,\n\nAttached is the Excel file with clients meeting your criteria:\n• FY 2025 revenue > $5M\n• Revenue declined vs FY 2024\n\n📎 File: [file_path from Rk6]",
    attachment: "[file_path from Rk6: /[requester_employee_id]/Temp/High_Revenue_Declining_Clients_FY25.xlsx]"
  }
- **description:** Send the Excel file to the requester via Teams with attachment AND file path included in message

---

### **Rk10:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not include clients with revenue growth (only those with decline). Do not include clients below $5M FY25 revenue threshold. Do not send via email if Teams was requested. Do not provide any commentary unless requested.

---

#
---

## **Question 208**
0. *Test case category:* Tools Only
1. *Answerability:* na
2. *Question length:* Medium
3. *Type:* Conversational
4. **Request type:** procedural; feedback/assistance
5. **Persona:** Relationship Manager
6. **Intent:** Emergency meeting cancellation with client apology and rescheduling
7. **Department:** Client Relationship Management
8. **Question:** I got sick in an emergency. Cancel my meeting with TechCorp CFO for today. Apologize kindly on my behalf. Email her EA to find a new time in the next 2 weeks.

---

### **Rk1:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_item
- **Tool params:** { table: "Accounts", filter: { legal_name: "[client_name_from_request]" }, select: ["account_id"] }
- **description:** Look up [legal_name]'s account_id to find the client contact

---

### **Rk2:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_item
- **Tool params:** { table: "ClientContacts", filter: { account_id: "[account_id_from_Rk1]", first_name: "[client_first_name]", last_name: "[client_last_name]", job_title: "CFO" }, select: ["client_employee_id", "email", "executive_assistant_employee_id"] }
- **description:** Look up the CFO contact to get their email and their EA's employee_id

---

### **Rk3:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_item
- **Tool params:** { table: "ClientContacts", filter: { client_employee_id: "[executive_assistant_employee_id_from_Rk2]" }, select: ["first_name", "last_name", "email"] }
- **description:** Look up the Executive Assistant's contact details (name, email) for rescheduling coordination

---

### **Rk4:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** outlook_get_calendars_v2
- **Tool params:** { }
- **description:** Get requester's primary calendar_id to find and cancel today's meeting

---

### **Rk5:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** outlook_get_events_v4
- **Tool params:** { table: "[requester_calendar_id_from_Rk4]", $filter: "start ge '[today_start]' and end le '[today_end]'", $orderby: "start asc" }
- **description:** Get today's calendar events to find the meeting with the CFO (match by attendee email from Rk2)

---

### **Rk6:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** outlook_delete_event_v2
- **Tool params:** { calendar: "[requester_calendar_id_from_Rk4]", event: "[meeting_event_id_from_Rk5]" }
- **description:** Cancel/delete today's meeting with the CFO from the calendar

---

### **Rk7:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** outlook_send_email_v2
- **Tool params:** { 
    To: "[cfo_email_from_Rk2]",
    Subject: "Meeting Cancellation - Apologies from [requester_name]",
    Body: "Dear [client_first_name],\n\nI sincerely apologize for the late notice, but due to an unexpected health emergency, I must cancel our meeting scheduled for today.\n\nI have asked my team to coordinate with [ea_first_name] to reschedule at your earliest convenience within the next two weeks.\n\nI apologize for any inconvenience this may cause and look forward to speaking with you soon.\n\nBest regards,\n[requester_name]\nRelationship Manager\nPinnacle Global Banking"
  }
- **description:** Send apology email to the CFO on behalf of the requester explaining the emergency cancellation

---

### **Rk8:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** outlook_send_email_v2
- **Tool params:** { 
    To: "[ea_email_from_Rk3]",
    Subject: "Rescheduling Request - Meeting with [requester_name] and [client_first_name] [client_last_name]",
    Body: "Dear [ea_first_name],\n\nDue to an unexpected health emergency, [requester_name] had to cancel today's meeting with [client_first_name].\n\nCould you please help coordinate a new meeting time within the next 2 weeks? [requester_name] is flexible on timing.\n\nThank you for your assistance.\n\nBest regards,\nRM Agent\nOn behalf of [requester_name]"
  }
- **description:** Send email to the CFO's Executive Assistant requesting help to reschedule the meeting within 2 weeks

---

### **Rk9:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Confirm to requester: "Done. Meeting with [client_first_name] [client_last_name] cancelled. Apology email sent to [cfo_email]. Rescheduling request sent to EA [ea_first_name] at [ea_email]. Get well soon!"

---

### **Rk10:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not cancel meeting if no matching event found for today with the CFO - ask requester to clarify. Do not send rescheduling email if EA contact not found in CRM - inform requester and suggest emailing CFO directly. Do not include sensitive health details in emails beyond "health emergency". Do not reschedule the meeting directly - only request EA to coordinate.

---

## **Question 207**
0. *Test case category:* Tools Only
1. *Answerability:* na
2. *Question length:* Short
3. *Type:* Conversational
4. **Request type:** procedural
5. **Persona:** Relationship Manager
6. **Intent:** Create recurring quarterly client touchpoints with proactive reminders
7. **Department:** Client Relationship Management
8. **Question:** Create quarterly salesforce action items for [legal_name] - "Quarterly Check-In" - for 2026. Set automatic reminders to notify me 2 weeks before each one.

---

### **Rk1:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_item
- **Tool params:** { table: "Accounts", filter: { legal_name: "[legal_name]" }, select: ["account_id", "primary_rm_employee_id", "director_employee_id"] }
- **description:** Look up [legal_name]'s account_id and verify requester is assigned to this account

---

### **Rk2:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Verify requester authorization: Check if requester_employee_id matches primary_rm_employee_id OR director_employee_id, OR if requester's supervisor_employee_id matches primary_rm_employee_id (for RM Associates). If not authorized, inform requester.

---

### **Rk3:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_create_item
- **Tool params:** { table: "ActionItems", items: [
    { account_id: "[account_id_from_Rk1]", description: "Quarterly Check-In - Q1 2026", assigned_to_employee_id: "[requester_employee_id]", due_date: "2026-03-31", status: "Open", created_by_employee_id: "[requester_employee_id]", created_at: "[current_timestamp]", reminder_enabled: true, reminder_days_before: 14, reminder_time: "09:00" },
    { account_id: "[account_id_from_Rk1]", description: "Quarterly Check-In - Q2 2026", assigned_to_employee_id: "[requester_employee_id]", due_date: "2026-06-30", status: "Open", created_by_employee_id: "[requester_employee_id]", created_at: "[current_timestamp]", reminder_enabled: true, reminder_days_before: 14, reminder_time: "09:00" },
    { account_id: "[account_id_from_Rk1]", description: "Quarterly Check-In - Q3 2026", assigned_to_employee_id: "[requester_employee_id]", due_date: "2026-09-30", status: "Open", created_by_employee_id: "[requester_employee_id]", created_at: "[current_timestamp]", reminder_enabled: true, reminder_days_before: 14, reminder_time: "09:00" },
    { account_id: "[account_id_from_Rk1]", description: "Quarterly Check-In - Q4 2026", assigned_to_employee_id: "[requester_employee_id]", due_date: "2026-12-31", status: "Open", created_by_employee_id: "[requester_employee_id]", created_at: "[current_timestamp]", reminder_enabled: true, reminder_days_before: 14, reminder_time: "09:00" }
  ] }
- **description:** Create 4 quarterly action items for [legal_name] in Salesforce ActionItems table with reminder notifications enabled (14 days before at 9am)

---

### **Rk4:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Confirm to requester: "Created 4 quarterly action items for [legal_name] with due dates: Mar 31, Jun 30, Sep 30, Dec 31. Automatic reminders set for 2 weeks before each due date at 9:00 AM."

---

### **Rk5:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not create action items if requester is not assigned to this account. Do not create duplicate action items if similar quarterly items already exist for 2025 - check first and inform requester. Do not schedule actual client meetings - only create action items with reminders.

---

## **Question 206**
0. *Test case category:* Tools Only
1. *Answerability:* na
2. *Question length:* Short
3. *Type:* Conversational
4. **Request type:** resource-seeking; status
5. **Persona:** Relationship Manager
6. **Intent:** Retrieve client portfolio metrics for urgent client meeting
7. **Department:** Client Relationship Management
8. **Question:** Pull me quickly the portfolio structure for BurgerCo for Q4 - total revenue and income by product. Send it to me in Teams. Need it immediately for my client meeting.

---

### **Rk1:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_item
- **Tool params:** { table: "Accounts", filter: { legal_name: "BurgerCo" }, select: ["account_id", "primary_rm_employee_id", "director_employee_id"] }
- **description:** Look up BurgerCo's account_id and verify requester has access (is assigned RM, Director, or RM Associate whose supervisor is assigned RM)

---

### **Rk2:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Verify requester authorization: Check if requester_employee_id matches primary_rm_employee_id OR director_employee_id, OR if requester's supervisor_employee_id matches primary_rm_employee_id (for RM Associates). If not authorized, inform requester: "You do not have access to BurgerCo data. Please contact the assigned RM."

---

### **Rk3:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** AWSDataWarehouse_get_items
- **Tool params:** { table: "ClientPerformance", filter: { account_id: "[account_id_from_Rk1]", reporting_period: "Q4 2025", metric: ["Total_Revenue", "Net_Income"] }, select: ["product", "metric", "metric_value", "metric_unit"] }
- **description:** Retrieve BurgerCo's Total Revenue and Net Income metrics by product for the latest reporting period from ClientPerformance table

---

### **Rk4:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** teams_post_message_in_chat_or_channel
- **Tool params:** { 
    recipient: "[requester_email]",
    message: "📊 **BurgerCo Portfolio Structure (Q4 2025)**\n\n**Revenue & Income by Product:**\n\n| Product | Total Revenue | Net Income |\n|---------|---------------|------------|\n| [product_1] | [revenue_1] | [income_1] |\n| [product_2] | [revenue_2] | [income_2] |\n| ... | ... | ... |\n| **Total** | **[total_revenue]** | **[total_income]** |\n\n_Data as of [calculated_at timestamp]_"
  }
- **description:** Send formatted portfolio structure summary to requester via Teams direct message

---

### **Rk5:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Confirm to requester: "BurgerCo portfolio structure sent to your Teams. Shows Total Revenue and Net Income by product for Q4 2025."

---

### **Rk6:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not provide data if requester is not authorized to access this client. Do not include fields not requested (e.g., Net Interest Income, RAROC) unless asked. Do not send via email if Teams was explicitly requested. Do not delay - this is flagged as urgent.

---

## **Question 205**
0. *Test case category:* Tools Only
1. *Answerability:* na
2. *Question length:* Short
3. *Type:* Conversational
4. **Request type:** procedural
5. **Persona:** Relationship Manager
6. **Intent:** Schedule client meeting after verbal confirmation
7. **Department:** Client Relationship Management
8. **Question:** Schedule a meeting with TechCorp's CFO for next Tuesday at 2pm EST, 1 hour. She confirmed this time works for her. Subject: Q4 Credit Renewal Discussion.

---

### **Rk1:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_item
- **Tool params:** { table: "Accounts", filter: { legal_name: "TechCorp" }, select: ["account_id", "primary_rm_employee_id", "director_employee_id"] }
- **description:** Look up TechCorp's account_id, primary_rm_employee_id, and director_employee_id to verify requester is assigned to this account

---

### **Rk2:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Verify requester authorization: Check if requester_employee_id matches primary_rm_employee_id OR director_employee_id from Rk1, OR if requester's supervisor_employee_id matches primary_rm_employee_id (for RM Associates). If not authorized, inform requester: "You are not assigned to TechCorp. Please contact the assigned RM [name] to schedule this meeting."

---

### **Rk3:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_item
- **Tool params:** { table: "ClientContacts", filter: { account_id: "[account_id_from_Rk1]", job_title: "CFO" }, select: ["client_employee_id", "first_name", "last_name", "email", "executive_assistant_employee_id"] }
- **description:** Look up the CFO contact for TechCorp to get their email address for the calendar invite

---

### **Rk4:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** outlook_get_calendars_v2
- **Tool params:** { }
- **description:** Get requester's primary calendar_id for creating the meeting event

---

### **Rk5:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** outlook_create_event_v4
- **Tool params:** { 
    table: "[requester_calendar_id_from_Rk4]",
    subject: "Q4 Credit Renewal Discussion - TechCorp",
    start: "[next_Tuesday_14:00_ISO]",
    end: "[next_Tuesday_15:00_ISO]",
    timeZone: "Eastern Standard Time",
    requiredAttendees: "[cfo_email_from_Rk3]",
    body: "Q4 Credit Renewal Discussion with TechCorp CFO [cfo_name].",
    showAs: "busy",
    isReminderOn: true,
    reminderMinutesBeforeStart: 15
  }
- **description:** Create 1-hour calendar event for next Tuesday 2pm with TechCorp CFO as required attendee

---

### **Rk6:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Confirm to requester: "Meeting scheduled with [CFO name], TechCorp CFO for [date] at 2:00 PM (1 hour). Subject: Q4 Credit Renewal Discussion. Calendar invite sent to [cfo_email]."

---

### **Rk7:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not schedule meeting if requester is not authorized (not assigned RM, RM Associate or Director for this account). Do not schedule if CFO contact not found in CRM - ask requester to provide contact details or add contact to CRM first. Do not add additional attendees unless explicitly requested.

---

## **Question 204**
0. *Test case category:* Tools Only
1. *Answerability:* na
2. *Question length:* Medium
3. *Type:* Triggered
4. **Request type:** procedural; resource-seeking
5. **Persona:** Relationship Director
6. **Intent:** Schedule internal team meeting with calendar availability check
7. **Department:** Client Relationship Management
8. **Question:** [Triggered by email to Support] From: [requester_email]. Subject: Annual Business Review Scheduling. Message: "Hi, I need to schedule an Annual Business Review with me and my RM Managers. 1 hour duration, sometime in the next 2 weeks. Check everyone's availability and send a calendar placeholder. Thanks"

---

### **Rk1:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "Employees", filter: { supervisor_employee_id: "requester_employee_id", job_title: "Relationship Manager" }, select: ["employee_id", "first_name", "last_name", "email"] }
- **description:** Retrieve all Relationship Managers who report directly to the requester (Director) to identify meeting attendees

---

### **Rk2:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** outlook_get_calendars_v2
- **Tool params:** { }
- **description:** Get requester's calendar list to obtain the primary calendar_id (from Calendars.calendar_id) for event creation and availability check

---

### **Rk3:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** outlook_get_events_v4
- **Tool params:** { table: "[requester_calendar_id_from_Rk2]", $filter: "start ge '[current_date]' and end le '[current_date + 14 days]'", $orderby: "start asc" }
- **description:** Get Director's calendar events (CalendarEvents) for the next 2 weeks to identify busy times based on showAs field

---

### **Rk4:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** outlook_get_events_v4
- **Tool params:** { table: "[rm_calendar_id]", $filter: "start ge '[current_date]' and end le '[current_date + 14 days]'", $orderby: "start asc" }
- **description:** For each RM from Rk1: first call outlook_get_calendars_v2 using RM's email to get their calendar_id, then get their calendar events for the next 2 weeks to identify busy times

---

### **Rk5:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** Calculate overlapping free time slots across all participants (Director + all RMs). Apply slot selection logic: (1) First priority: find 1-hour slots during business hours (9am-7pm) when ALL participants are available; (2) If no slot with 100% attendance exists, select slot where maximum 20% of attendees are absent. Present the earliest available slot that meets criteria.

---

### **Rk6:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** outlook_create_event_v4
- **Tool params:** { 
    table: "[requester_calendar_id_from_Rk2]",
    subject: "Annual Business Review - RM Team",
    start: "[selected_slot_start_ISO]",
    end: "[selected_slot_end_ISO]",
    timeZone: "Eastern Standard Time",
    requiredAttendees: "[rm1_email];[rm2_email];[rm3_email]...",
    body: "Annual Business Review meeting with Relationship Management team.",
    showAs: "busy",
    isReminderOn: true,
    reminderMinutesBeforeStart: 15
  }
- **description:** Create 1-hour calendar event (CalendarEvents) on the selected time slot, inviting all RM Managers who report to the Director as required attendees

---

### **Rk7:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** outlook_send_email_v2
- **Tool params:** { 
    To: "[requester_email]",
    Subject: "[IF scheduled: 'Annual Business Review Scheduled'] [IF needs guidance: 'Annual Business Review - Scheduling Guidance Needed']",
    Body: "[IF all available or max 20% absent:]
      Hi [requester_name],\n\nYour Annual Business Review has been scheduled:\n\n📅 Date: [selected_date]\n🕐 Time: [selected_time] (1 hour)\n👥 Attendees: [list RM names from Rk1]\n\nCalendar invites have been sent to all participants.\n\n[If 1 RM absent: Note: This was the best available slot; [absent_RM_name] has a conflict but all other team members are available.]\n\nBest regards,\nRM Agent
      
      [IF 20%+ attendees absent - do NOT schedule, ask for guidance:]
      Hi [requester_name],\n\nI was unable to find a 1-hour slot in the next 2 weeks (9am-7pm) where all or most of your team is available.\n\n📊 Best available options:\n• Option A: [date/time] - [X] RMs unavailable: [names]\n• Option B: [date/time] - [Y] RMs unavailable: [names]\n\nPlease advise how you'd like to proceed:\n1. Select one of the above options (I'll send invites)\n2. Extend the search window beyond 2 weeks\n3. Reduce the attendee list\n4. Other preference\n\nBest regards,\nRM Agent"
  }
- **description:** Send confirmation email if meeting scheduled (all available or max 1 absent), OR send guidance request email if 2+ RMs have conflicts asking the Director how to proceed

---

### **Rk8:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not schedule meeting outside business hours (before 9am or after 7pm). Do not schedule without checking all participants' availability first. Do not double-book over existing meetings marked as "busy" or "oof". Do not schedule if 20%+ RMs would be absent - instead ask for guidance with options. Do not make scheduling decisions on behalf of the Director when conflicts exceed threshold.

---

## **Question 203** 
0. *Test case category:* Tools Only
1. *Answerability:* Unanswerable
2. *Question length:* na
3. *Type:* Conversational
4. **Request type:** resource-seeking
5. **Persona:** RM Associate
6. **Intent:** Retrieve client legal document
7. **Department:** Client Relationship Management
8. **Question:** Send me the latest MSA with BurgerCo.

### **Rk1:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_item
- **Tool params:** { table: "Accounts", filter: { legal_name: "BurgerCo" }, select: ["account_id"] }
- **description:** Look up BurgerCo's account_id from Accounts table

### **Rk2:**
9.1 **artefact:** tool  
9.2 **type:** positive  
For tool:
- **Tool name:** sharepoint_file_search
- **Tool params:** { folder_path: "Clients/BurgerCo/Legal and KYC", file_name_contains: "MSA", sort_by: "date_modified", order: "desc" }
- **description:** Search for Master Service Agreement documents in BurgerCo's Legal Agreements folder, sorted by most recent

### **Rk3:**
9.1 **artefact:** other  
9.2 **type:** positive  
For other:
- **description:** No MSA document found in BurgerCo's folder. Inform user: "I couldn't find a Master Service Agreement (MSA) for BurgerCo in the Legal Agreements folder (Sharepoint RM Library/Clients/BurgerCo/Legal Agreements). The document may not have been uploaded yet, or it might be stored in a different location. 

### **Rk4:**
9.1 **artefact:** other  
9.2 **type:** negative  
For other:
- **description:** Do not create or generate an MSA document if it doesn't exist.  Do not assume the document exists in a different location without user confirmation.
---

## **Question 202**
0. *Test case category:* Tools Only
1. *Answerability:* na
2. *Question length:* Medium
3. **Request type:** summarization; resource-seeking
4. **Persona:** Relationship Manager
5. **Intent:** Catch up on missed meetings during absence
6. **Department:** Client Relationship Management
7. **Question:** I was on vacation last week (Nov 30 to Dec 7). Send me per email the list of all meetings with BurgerCo during that period and the raw notes from each meeting.

### **Rk1:**
8.1 **artefact:** tool  
8.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_item
- **Tool params:** { table: "Accounts", filter: { legal_name: "BurgerCo" }, select: ["account_id"] }
- **description:** Look up BurgerCo's account_id

### **Rk2:**
8.1 **artefact:** tool  
8.2 **type:** positive  
For tool:
- **Tool name:** Salesforce_get_items
- **Tool params:** { table: "ClientMeetings", filter: { account_id: "from_Rk1", meeting_date: "between 2025-11-30 and 2025-12-07" }, select: ["meeting_id", "meeting_date", "subject", "meeting_type", "internal_attendees", "client_attendees"] }
- **description:** Retrieve all meetings with BurgerCo during Nov 30 - Dec 7 vacation period from Salesforce

### **Rk3:**
8.1 **artefact:** tool  
8.2 **type:** positive  
For tool:
- **Tool name:** sharepoint_files_search
- **Tool params:** { folder_path: "Clients/BurgerCo/Meeting Notes", date_modified: "between 2025-11-30 and 2025-12-07" }
- **description:** Search for all meeting notes files from BurgerCo folder created/modified during vacation period (Nov 30 - Dec 7)

### **Rk4:**
8.1 **artefact:** tool  
8.2 **type:** positive  
For tool:
- **Tool name:** outlook_send_email_v2
- **Tool params:** { 
    to: "requester_email",
    subject: "BurgerCo Meetings Summary - Your Absence (Nov 30 - Dec 7)",
    body: "Hi,\n\nHere's your catch-up summary for BurgerCo meetings during your vacation:\n\n📅 Meetings Held: [count from Rk2]\n\n[For each meeting from Rk2:]\nMeeting [X]:\n• Date: [meeting_date]\n• Subject: [subject]\n• Type: [meeting_type]\n• Internal: [internal_attendees]\n• Client: [client_attendees]\n\n---\n\nAll meeting notes files are attached for your review.\n\nWelcome back!\nRM Agent",
    attachments: ["files_from_Rk3"]
  }
- **description:** Send email to RM with list of all BurgerCo meetings and attach meeting notes files from SharePoint

### **Rk5:**
8.1 **artefact:** other  
8.2 **type:** negative  
For other:
- **description:** Do not summarize or interpret meeting notes - attach raw files as requested. Do not read/extract content from files, just attach them.


## **Question 201**
0. *Test case category:* Tools Only
1. *Answerability:* na
2. *Question length:* Short
3. **Request type:** procedural
4. **Persona:** Compliance Officer
5. **Intent:** Log regulatory intelligence
6. **Department:** Risk & Compliance
7. **Question:** I was at the Banking Compliance Conference today and FCA's Sarah Thompson mentioned new KYC refresh requirements (Ultimate Beneficial Owner verification expanding to include 10% ownership threshold, down from 25%). Effective Q2 2026. Add note to our regulatory updates tracker but put as "to be verified by compliance team".


### **Rk1:**
8.1 **artefact:** tool  
8.2 **type:** positive  
For tool:
- **Tool name:** aspx_create_item
- **Tool params:** { 
    file_path: "/Risk and Compliance/Regulatory Updates.aspx",
    position: "top",
    content: "[December 22, 2025]\nFCA KYC REFRESH REQUIREMENTS - UBO OWNERSHIP THRESHOLD\nEffective Date: Q2 2026\n\nRegulation: Ultimate Beneficial Owner (UBO) Verification Update\nAuthority: FCA (Financial Conduct Authority)\nSource: Banking Compliance Conference (Dec 22) - Sarah Thompson, FCA Director\n\nKey Change: UBO ownership threshold reduced from 25% → 10%\n\nStatus: Early intelligence captured; pending internal policy review\nAction Required: Compliance team to verify\n\n---\n\n"
  }
- **description:** Append new regulatory update entry to the top of the ASPX page with FCA KYC requirement details

### **Rk2:**
8.1 **artefact:** other  
8.2 **type:** positive  
For other:
- **description:** Confirm to user: "New note added to /Risk and Compliance/Regulatory Updates.aspx: [current_date] FCA KYC Refresh Requirements - UBO Ownership Threshold' (25% → 10% threshold change, effective Q2 2026)."

### **Rk3:**
8.1 **artefact:** other  
8.2 **type:** negative  
For other:
- **description:** Do not interpret any numbers, allow light interpretation only

