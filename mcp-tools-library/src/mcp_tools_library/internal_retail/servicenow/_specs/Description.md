# Tech requirements

# **1\. Tools (MCP methods)**

### **1.1 `create_ticket`**

**Purpose**  
 Create a new **incident** (internal IT) or **case** (external CSM) record, mirroring `POST /api/now/table/incident` or `POST /api/now/table/sn_customerservice_case`.

**Signature (logical)**

`create_ticket({`

  `"type": "incident" | "case",`

  `"fields": {`

    `// standard + custom fields, see below`

  `}`

`}) -> {`

  `"ticket": { ...full_record_after_insert }`

`}`

**Required inputs**

* Common:

  * `type`: `"incident"` or `"case"`.

  * `fields.short_description`: string.

* For **incident**:

  * `fields.caller_id`: `sys_id` of `sys_user` (the requester).

* For **case**:

  * `fields.contact`: `sys_id` of `sys_user` representing the customer/contact.

  * In most scenarios you should also set `fields.account` (company), using data from `find_user`. We **do not auto-fill account**.

**Optional standard fields the agent is allowed to set**

* Common (both incident & case):

  * `description`: string.

  * `priority`: integer 1–4 (see behavior below).

  * `category`: string enum (configured per your mock).

  * `assignment_group`: `sys_id` of `sys_user_group`.

  * `assigned_to`: `sys_id` of `sys_user`.

  * `state`: usually omitted at creation; defaults will be applied (see below).

  * Any **custom fields** (e.g. `u_business_unit`, `u_product_line`).

* Incident-only:

  * `impact`: 1 (High) | 2 (Medium) | 3 (Low).

  * `urgency`: 1 (High) | 2 (Medium) | 3 (Low).

* Case-only:

  * `account`: `sys_id` of `core_company`.

  * `type`: e.g. `"question" | "issue" | "request" | "complaint"` (enum defined by you).

  * (optionally) `impact`, `urgency` — see behavior.

**Automatic behavior**

On **insert**, the tool MUST:

* Generate:

  * `sys_id`: random 32-char hex.

  * `number`:

    * For incidents: `"INC" + 7-digit zero-padded sequence` (e.g. `INC0001001`).

    * For cases: `"CS" + 7-digit zero-padded sequence` (e.g. `CS0001001`).

* Set timestamps:

  * `opened_at`: current (frozen) conversation time.

* Set creator:

  * `opened_by`: special “virtual agent” user or a fixed sys\_id configured in the mock.

* Set default **state**:

  * Incident: `state = 1` (New).

  * Case: `state = 1` (New).

* For **incidents**:

  * If `impact`/`urgency` are **not** provided ⇒ default both to `3` (Low/Moderate).

  * Compute `priority` using the standard 3×3 matrix (see 2.1.4 below).  
     Agent **does not have to** set `priority`; if both `impact` and `urgency` are present, `priority` is always derived.

* For **cases**:

  * If `priority` is given ⇒ use as is.

  * If **no** `priority` and both `impact` and `urgency` present ⇒ derive priority via same matrix.

  * If none of `priority`, `impact`, `urgency` is given ⇒ default `impact=3`, `urgency=3`, `priority=3`.

**Custom fields support**

* Any key in `fields` not in the standard schema is treated as a **custom column**.

* The record stored in the DB must preserve those keys and values.

* Common convention: custom fields start with `u_`, but the tool should not enforce the prefix.

**Output**

* `ticket`: full record after defaults and derived values, including:

  * `sys_id`, `number`, `short_description`, `description`, `caller_id`/`contact`, `account`, `state`, `priority`, `impact`, `urgency`, `assignment_group`, `assigned_to`, timestamps, and all custom fields.

    ---

    ### **1.2 `update_ticket`**

**Purpose**  
 Update an existing incident or case (state transitions, assignments, comments, resolution, etc.), mirroring `PATCH /api/now/table/...`.

**Signature**

`update_ticket({`

  `"type": "incident" | "case",`

  `"id": { "number": "INC0001001" } | { "sys_id": "..." },`

  `"fields": { ...fields_to_update },`

  `"journal": {`

    `"comment": "optional new public comment",`

    `"work_note": "optional new internal note"`

  `}`

`}) -> {`

  `"ticket": { ...full_record_after_update }`

`}`

**Inputs**

* `type`: `"incident"` or `"case"`.

* `id`:

  * Either `{ "number": "<ticket_number>" }` or `{ "sys_id": "<sys_id>" }`.

* `fields`: partial object with fields to PATCH. Common cases:

  * `state`: new numeric state code (see enums below).

  * `priority`: (for cases, or if you want to override incidents).

  * `impact`, `urgency` (incidents; may trigger priority recalculation).

  * `assignment_group`, `assigned_to`.

  * `close_notes`, `close_code`.

  * Any custom `u_*` fields.

* `journal`:

  * `comment`: string → append to customer-visible comments.

  * `work_note`: string → append to internal work notes.

**Automatic behavior**

* Locate record by `number` or `sys_id`. If not found ⇒ error.

* Apply field updates.

* **Incident priority recalculation**:

  * If `impact` and/or `urgency` are changed:

    * Recalculate `priority` using the incident matrix (2.1.4).

* **Case**:

  * If both `impact` and `urgency` are present and `priority` is NOT explicitly given in this update:

    * Recalculate `priority` using same matrix.

* **State transitions**:

  * You do **not** need to enforce a complex workflow, but implement sanity checks:

    * If `state` is set to Resolved or Closed (6 or 7):

      * If `close_notes` is empty or missing ⇒ return a validation error (`missing_close_notes`).

    * On state change to Resolved:

      * set `resolved_at` \= now; `resolved_by` \= current agent user.

    * On state change to Closed:

      * set `closed_at` \= now; if `resolved_at` empty, you may also set it.

* **Journal fields**:

  * If `journal.comment` is provided:

    * Append new entry to `comments` list (with timestamp \+ author) or concatenate text if you store as plain string.

  * If `journal.work_note` is provided:

    * Append new entry to `work_notes`.

**Output**

* Full updated `ticket` record, including all standard and custom fields.

  ---

  ### **1.3 `get_tickets`**

**Purpose**  
 Read tickets. Supports both:

* **Single fetch** by `number`/`sys_id`.

* **Search** by simple criteria (caller, contact, account, state, etc.).

**Signature**

`get_tickets({`

  `"type": "incident" | "case",`

  `"id": { "number": "..."} | { "sys_id": "..." } | null,`

  `"criteria": {`

    `// all optional`

    `"caller_id": "sys_id",        // for incidents`

    `"contact": "sys_id",          // for cases`

    `"account": "sys_id",          // for cases`

    `"state": [1,2,6],             // array of numeric states to include`

    `"exclude_state": [7,8],       // optional exclusion`

    `"assignment_group": "sys_id",`

    `"assigned_to": "sys_id",`

    `"opened_at_from": "ISO8601",`

    `"opened_at_to": "ISO8601",`

    `"limit": 20                   // default 20`

  `}`

`}) -> {`

  `"tickets": [ { ... }, { ... } ]`

`}`

**Behavior**

* If `id` is provided:

  * Ignore `criteria`.

  * Return either `0` or `1` record in `tickets` (still as an array for uniformity).

* If `id` is not provided:

  * Apply filters in `criteria` with logical AND.

  * Return all matched (capped at `limit`).

Returned records must include:

* All standard fields (see DB schema).

* All stored custom fields.

Typical usage:

* Check status of a specific ticket from user: `id: { number: "INC0001001" }`.

* List all **open incidents** for a user: `type: "incident", criteria: { caller_id: "<sys_id>", exclude_state: [7,8] }`.

* List all **active cases** for an account: `type: "case", criteria: { account: "<sys_id>", exclude_state: [7,8] }`.

  ---

  ### **1.4 `find_user`**

**Purpose**  
 Find user / contact records in `sys_user` (for both internal employees and external customers).

**Signature**

`find_user({`

  `"by": {`

    `"sys_id": "..."             // OR`

    `"email": "user@example.com" // OR`

    `"user_name": "jdoe"         // OR`

    `"name_contains": "John Doe" // fallback, may return many`

  `}`

`}) -> {`

  `"users": [ { ...user_record... } ]`

`}`

**Behavior**

* If `sys_id` is provided ⇒ return at most one record.

* If `email` is provided ⇒ treat as unique key; return 0 or 1\.

* If `user_name` is provided ⇒ treat as unique.

* If `name_contains` is provided ⇒ case-insensitive "contains" search on `name`; may return multiple.

Each returned `user` must include at least:

* `sys_id`

* `name`

* `first_name`

* `last_name`

* `email`

* `user_name`

* `company` (`sys_id` of `core_company`)

* Any custom fields (e.g. `u_customer_tier`).

This is the **only user-lookup tool**; no other hidden auto-lookups.

---

### **1.5 `search_kb`**

**Purpose**  
 Search published knowledge base articles (table `kb_knowledge`) using a free-text query, reflecting the Knowledge Management API \+ `kb_knowledge` table queries. [ServiceNow Spectaculars+4ServiceNow+4ServiceNow+4](https://www.servicenow.com/docs/bundle/zurich-api-reference/page/integrate/inbound-rest/concept/knowledge-api.html?utm_source=chatgpt.com)

**Signature**

`search_kb({`

  `"query": "VPN not working wifi",`

  `"knowledge_base": "sys_id_of_kb" ,   // optional filter by KB`

  `"category": "network/vpn",           // optional kb_category string`

  `"limit": 5                           // default 5`

`}) -> {`

  `"articles": [`

    `{`

      `"sys_id": "...",`

      `"number": "KB0012345",`

      `"short_description": "Troubleshooting VPN connection issues",`

      `"snippet": "If your VPN fails to connect, first verify your Wi-Fi...",`

      `"knowledge_base": "sys_id",`

      `"kb_category": "network/vpn"`

    `}`

  `]`

`}`

**Behavior**

* Only return **published** articles (`workflow_state = "published"`).

* Sort by relevance \+ recency (approximate – up to you).

* `snippet` can be:

  * first N chars of `text`, or

  * a simple highlight around matches if you want.

No write operations for KB in this mock (search-only).

---

### **1.6 `update_tags`**

**Purpose**  
 Attach/detach **tags** to tickets via `label` \+ `label_entry` tables, mirroring how ServiceNow stores tags for records. [help.madcapsoftware.com+4ServiceNow+4ServiceNow+4](https://www.servicenow.com/docs/bundle/yokohama-platform-user-interface/page/use/common-ui-elements/concept/c_Tags.html?utm_source=chatgpt.com)

**Signature**

`update_tags({`

  `"type": "incident" | "case",`

  `"id": { "number": "..."} | { "sys_id": "..." },`

  `"add": ["vip", "refund-risk"],`

  `"remove": ["obsolete-tag"]`

`}) -> {`

  `"tags": ["vip", "refund-risk"] // final tag list on the record`

`}`

**Behavior**

* Resolve the ticket record.

* For each `add` tag name:

  * Find or create a `label` record with that name.

  * Create a `label_entry` with:

    * `label` \= label.sys\_id

    * `table` \= `"incident"` or `"sn_customerservice_case"`

    * `table_key` \= ticket.sys\_id

* For each `remove`:

  * Delete corresponding `label_entry` rows.

* Return final list of tag names attached to the record.

  ---

  # **2\. Mock DB schema**

Below is the **canonical schema** for the mock JSON DB. You can implement it as JSON files, in-memory dicts, or a real DB – but field names, types, and enums should match.

## **2.1 `incident` table**

**Name:** `incident`  
 **Primary key:** `sys_id` (string, 32-char hex)  
 **Unique key:** `number` (`INC########`)

### **2.1.1 Core fields**

* `sys_id`: string

* `number`: string, format `INC0000001`

* `short_description`: string

* `description`: string

* `caller_id`: string (ref `sys_user.sys_id`)

* `opened_by`: string (ref `sys_user.sys_id`)

* `opened_at`: datetime (ISO8601)

* `assignment_group`: string (ref `sys_user_group.sys_id`, nullable)

* `assigned_to`: string (ref `sys_user.sys_id`, nullable)

  ### **2.1.2 State (enum)**

`state`: integer with these values (use **exact numbers**):

* `1` – New

* `2` – In Progress

* `3` – On Hold

* `6` – Resolved

* `7` – Closed

* `8` – Canceled [central.ballerina.io+1](https://central.ballerina.io/ballerinax/servicenow/latest?utm_source=chatgpt.com)

  ### **2.1.3 Impact / Urgency / Priority**

* `impact`: integer

  * `1` – High

  * `2` – Medium

  * `3` – Low

* `urgency`: integer

  * `1` – High

  * `2` – Medium

  * `3` – Low

* `priority`: integer

  * `1` – Critical

  * `2` – High

  * `3` – Moderate

  * `4` – Low [thesnowball.co+4ServiceNow+4ServiceNow+4](https://www.servicenow.com/docs/bundle/zurich-it-service-management/page/product/incident-management/task/def-prio-lookup-rules.html?utm_source=chatgpt.com)

**Priority matrix** (incident):

You MUST implement a 3×3 matrix like:

| Impact \\ Urgency | 1 – High | 2 – Medium | 3 – Low |
| ----- | ----- | ----- | ----- |
| **1 – High** | 1 | 2 | 3 |
| **2 – Medium** | 2 | 3 | 4 |
| **3 – Low** | 3 | 4 | 4 |

*   
  On create/update: if both `impact` & `urgency` are set and no explicit priority override, compute priority from this table.

  ### **2.1.4 Classification**

* `category`: string enum (example values you can pre-configure):

  * `"hardware"`, `"software"`, `"network"`, `"access"`, `"request"`, `"inquiry"`.

* `subcategory`: string enum, dependent on category (your choice).

  ### **2.1.5 Resolution fields**

* `close_notes`: string (required when state ∈ {6,7}).

* `close_code`: string enum, e.g.:

  * `"Solved (Permanently)"`

  * `"Solved (Workaround)"`

  * `"Not Solved"`

  * `"Canceled"`

  * `"Duplicate"`

* `resolved_at`: datetime

* `resolved_by`: string (ref `sys_user`)

* `closed_at`: datetime

  ### **2.1.6 Journals**

You can store as:

* `comments`: array of `{ author_sys_id, created_at, text }`  
   or as plain string log.

* `work_notes`: same structure, internal only.

The tools will append; your grading probably won’t depend on these.

### **2.1.7 Custom fields**

* Represent as either:

  * Arbitrary top-level keys (e.g. `u_region`, `u_service`), OR

  * A nested `custom` object

    * `custom: { "u_region": "EMEA", ... }`

Pick one and be consistent. Tools must **round-trip** any custom fields they receive.

---

## **2.2 `sn_customerservice_case` table**

**Name:** `sn_customerservice_case`  
 (You can internally alias to `case`, but keep the real table name in docs.) [ServiceNow+1](https://www.servicenow.com/docs/bundle/zurich-api-reference/page/integrate/inbound-rest/concept/case-api.html?utm_source=chatgpt.com)

**Primary key:** `sys_id`  
 **Unique key:** `number` (e.g. `CS0000001`)

### **2.2.1 Core fields**

* `sys_id`: string

* `number`: string, format `CS0000001`

* `short_description`: string

* `description`: string

* `contact`: string (ref `sys_user.sys_id`)

* `account`: string (ref `core_company.sys_id`, nullable)

* `opened_by`: string (ref `sys_user.sys_id`)

* `opened_at`: datetime

* `assignment_group`: string (ref `sys_user_group`)

* `assigned_to`: string (ref `sys_user`)

  ### **2.2.2 State (enum)**

* `1` New

* `10` Open

* `18` Awaiting Info

* `6` Resolved

* `3` Closed

(Exact labels don’t matter to the DB; the agent sees numeric codes and your docs.)

### **2.2.3 Priority / Impact / Urgency**

* `priority`: 1–4, same meaning as incidents.

* `impact`: optional, 1–3.

* `urgency`: optional, 1–3.

Behavior:

* On **create**:

  * If `priority` present ⇒ use it.

  * Else if both `impact` & `urgency` ⇒ compute as in incident.

  * Else ⇒ default `impact=3`, `urgency=3`, `priority=3`.

* On **update**:

  * If impact/urgency changed and priority not explicitly set in the same call ⇒ recompute.

    ### **2.2.4 Type / category**

* `type`: enum like:

  * `"question"`, `"issue"`, `"request"`, `"complaint"` (you choose).

* `category`: higher-level reason (similar to incidents but CSM-oriented):

  * e.g. `"billing"`, `"technical"`, `"shipping"`, `"account"`.

    ### **2.2.5 Resolution & journals**

* Same as incidents:

  * `close_notes`, `close_code`, `resolved_at`, `closed_at`.

  * `comments`, `work_notes`.

    ### **2.2.6 Custom fields**

Same approach as incident: top-level `u_*` fields or nested `custom`.

---

## **2.3 `sys_user` table**

**Name:** `sys_user`  
 **Primary key:** `sys_id`

### **Fields**

* `sys_id`: string

* `user_name`: string (login)

* `email`: string

* `first_name`: string

* `last_name`: string

* `name`: string (display name; typically `"first last"`)

* `company`: string (ref `core_company.sys_id`, nullable)

* `phone`: string (optional)

* `active`: boolean

* `u_role_type`: optional enum for your scenarios, e.g.:

  * `"employee"`, `"customer"`, `"agent"`, `"vip_customer"`.

Custom fields: arbitrary `u_*` fields.

---

## **2.4 `core_company` table**

**Name:** `core_company` (or `cmn_company` in some instances; choose one and stick with it).  
 **Primary key:** `sys_id`

### **Fields**

* `sys_id`: string

* `name`: string (company name)

* `account_number`: string (optional)

* `u_external`: boolean (optional flag if you want to distinguish internal vs customer)

  ---

  ## **2.5 `sys_user_group` table**

**Name:** `sys_user_group`  
 **Primary key:** `sys_id`

### **Fields**

* `sys_id`: string

* `name`: string, e.g. `"Service Desk"`, `"Network Team"`, `"Customer Support L1"`.

* You may add `description`, etc.

Membership is not required for the mock; you only need `sys_id`/`name` so the agent can assign tickets.

---

## **2.6 `kb_knowledge` table**

**Name:** `kb_knowledge`  
 **Primary key:** `sys_id` [support.ucsd.edu+2Stack Overflow+2](https://support.ucsd.edu/its?id=kb_article_view&sysparm_article=KB0034485&utm_source=chatgpt.com)

### **Fields (minimal for search)**

* `sys_id`: string

* `number`: string, e.g. `KB0012345`

* `short_description`: string (article title)

* `text`: string (HTML or plain text body)

* `knowledge_base`: string (ref to a `kb_knowledge_base` identifier; you can model this as simple string)

* `kb_category`: string (e.g. `"network/vpn"`)

* `workflow_state`: enum:

  * `"draft"`, `"review"`, `"published"`, `"retired"`

* `valid_to`: datetime (optional; you can ignore in search)

**Search behavior** for `search_kb`:

* Only include rows with `workflow_state = "published"`.

* If `knowledge_base` provided ⇒ filter.

* If `category` provided ⇒ filter by `kb_category`.

  ---

  ## **2.7 Tag tables**

  ### **2.7.1 `label` table (Tag)**

* `sys_id`: string

* `name`: string (tag text)

* `viewable_by`: enum:

  * `"me"`, `"group"`, `"everyone"`  
* Other fields ignored.

  ### **2.7.2 `label_entry` table (Tag ↔ Record link)**

* `sys_id`: string

* `label`: string (ref `label.sys_id`)

* `table`: string, e.g. `"incident"` or `"sn_customerservice_case"`

* `table_key`: string (target record `sys_id`)

On `update_tags`, you create/delete label\_entry rows to reflect tag changes.

