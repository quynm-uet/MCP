# ServiceNow CSM Mock Connector - Technical Specification

## Overview

This document specifies a mock ServiceNow Customer Service Management (CSM) connector implemented as an MCP toolset with a JSON-backed mock database.

### Key Concepts

**Tables:**
1. `sn_customerservice_case` - Customer service cases
2. `csm_consumer` - B2C customers
3. `customer_contact` - B2B contacts
4. `kb_knowledge` - Knowledge base articles
5. `label_entry` - Case tags

**Tools:**
1. `create_case` - Create new case
2. `update_case` - Update existing case
3. `get_cases` - Retrieve cases
4. `find_user` - Find customers by email/name
5. `search_kb` - Search knowledge base
6. `update_tags` - Manage case tags

---

## Database Schema

### Common Conventions

**IDs:**
- `sys_id`: 32-character hex string (e.g., `"a1b2c3d4e5f6..."`)
- Case `number`: `"CS"` + 7-digit zero-padded (e.g., `"CS0000001"`)
- KB `number`: `"KB"` + 7-digit zero-padded (e.g., `"KB0012345"`)

**Timestamps:**
- Format: ISO-8601 strings (`"YYYY-MM-DDThh:mm:ssZ"`)
- Fixed values (see Implementation Details)

**Booleans:**
- JSON booleans (`true` / `false`)

**Enums:**
- Stored as integers or strings as specified per field

**Custom Fields:**
- Fields prefixed with `u_*` are custom fields
- Not included in base schema
- Added per specific agent implementation

---

### 1. sn_customerservice_case

Customer service cases (B2C and B2B).

**Primary key:** `sys_id`  
**Unique key:** `number`

#### Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `sys_id` | string | Yes | Auto-generated 32-char hex |
| `number` | string | Yes | Auto-generated (e.g., CS0000001) |
| `short_description` | string | Yes | Brief case title |
| `description` | string | No | Detailed case description |
| `consumer` | string | No | ref csm_consumer.sys_id |
| `account` | string | No | Account ID (for B2B cases) |
| `contact` | string | No | ref customer_contact.sys_id |
| `state` | integer | Yes | 1=New, 10=Open, 18=Awaiting Info, 6=Resolved, 3=Closed |
| `category` | integer | Yes | 0=Question, 1=Issue, 2=Request |
| `priority` | integer | No | 1=Critical, 2=High, 3=Moderate, 4=Low |
| `impact` | integer | No | 1=High, 2=Medium, 3=Low |
| `urgency` | integer | No | 1=High, 2=Medium, 3=Low |
| `assignment_group` | string | No | Assignment group ID (from Policy) |
| `assigned_to` | string | No | Assigned agent ID (from Policy) |
| `close_notes` | string | No | Required when state ∈ {6,3} |
| `close_code` | string | No | Free-form resolution code |
| `comments` | array[string] | Yes | Public comments (initially []) |
| `work_notes` | array[string] | Yes | Internal notes (initially []) |
| `opened_at` | datetime | Yes | Auto-generated (always 2025-10-01T13:00:05Z) |
| `resolved_at` | datetime | No | Set when state → 6 (always 2025-10-01T13:00:15Z) |
| `closed_at` | datetime | No | Set when state → 3 (always 2025-10-01T13:00:20Z) |

#### Priority Calculation Matrix

If both `impact` and `urgency` are set and `priority` is not provided set priority automatically:

| Impact ↓ / Urgency → | 1 (High) | 2 (Medium) | 3 (Low) |
|----------------------|----------|------------|---------|
| **1 (High)**         | 1        | 2          | 3       |
| **2 (Medium)**       | 2        | 3          | 4       |
| **3 (Low)**          | 3        | 4          | 4       |

#### Notes
- Custom `u_*` fields may be added per agent implementation
- `comments` and `work_notes` are arrays of strings (append-only)

---

### 2. csm_consumer

B2C customers (individual consumers).

**Primary key:** `sys_id`

#### Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `sys_id` | string | Yes | Primary key |
| `first_name` | string | Yes | First name |
| `last_name` | string | Yes | Last name |
| `email` | string | Yes | Email address |

#### Notes
- `name` field is computed in tool responses as `first_name + " " + last_name`
- Not stored in DB

---

### 3. customer_contact

People belonging to B2B accounts.

**Primary key:** `sys_id`

#### Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `sys_id` | string | Yes | Primary key |
| `first_name` | string | Yes | First name |
| `last_name` | string | Yes | Last name |
| `email` | string | Yes | Email address |
| `account` | string | Yes | Account ID (company identifier) |
| `account_name` | string | Yes | Account/company name |

#### Notes
- `name` field is computed in tool responses as `first_name + " " + last_name`
- Not stored in DB

---

### 4. kb_knowledge

Knowledge base articles.

**Primary key:** `sys_id`

#### Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `sys_id` | string | Yes | Primary key |
| `number` | string | Yes | Article number (e.g., KB0012345) |
| `short_description` | string | Yes | Article title |
| `text` | string | Yes | Full article content (HTML or plain text) |
| `kb_category` | string | No | Category path (e.g., "network/vpn") |
| `workflow_state` | string | Yes | "draft" \| "review" \| "published" \| "retired" |

#### Notes
- Only `workflow_state = "published"` articles are searchable
- Agent cannot create or modify KB articles (read-only)

---

### 5. label_entry

Case tags (label assignments).

**Primary key:** `sys_id`

#### Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `sys_id` | string | Yes | Primary key |
| `case_sys_id` | string | Yes | ref sn_customerservice_case.sys_id |
| `tag_name` | string | Yes | Tag name (e.g., "vip", "urgent") |

#### Notes
- Tag names are provided in agent Policy

---

## Tool Specification

### 1. create_case

Create a new Customer Service Case in sn_customerservice_case.

#### Input

```json
{
  "short_description": "string (required)",
  "description": "string (optional)",
  "category": "integer (required): 0 | 1 | 2",
  "consumer": "string (optional): csm_consumer.sys_id",
  "account": "string (optional): Account ID",
  "contact": "string (optional): customer_contact.sys_id",
  "priority": "integer (optional): 1 | 2 | 3 | 4",
  "impact": "integer (optional): 1 | 2 | 3",
  "urgency": "integer (optional): 1 | 2 | 3",
  "assignment_group": "string (optional)",
  "assigned_to": "string (optional)",
  "u_*": "any (optional): custom fields, not nested, just normal fields, will be in input only if added to DB (by default no such fields)"
}
```

#### Auto-Generated Fields

- `sys_id`: Random 32-char hex (uuid4)
- `number`: "CS" + next available 7-digit number
- `opened_at`: Fixed timestamp (2025-10-01T13:00:05Z)
- `state`: 1 (New)
- `comments`: []
- `work_notes`: []

#### Priority Logic

1. If `priority` provided → use it
2. Else if `impact` AND `urgency` provided → calculate from matrix
3. Else → set `impact=3`, `urgency=3`, `priority=4`

#### Validation

**Hard Guards (will error):**
- `short_description` required
- `category` required
- If `consumer` provided: must exist in csm_consumer table
- If `contact` provided: must exist in customer_contact table

#### Output

```json
{
  "case": {
    // Full case record with all fields including auto-generated
  }
}
```

#### Errors

- `"missing_required_field"`: short_description or category missing
- `"consumer_not_found"`: consumer sys_id doesn't exist
- `"contact_not_found"`: contact sys_id doesn't exist

---

### 2. update_case

Update an existing case in sn_customerservice_case.

#### Input

```json
{
  "number": "string (optional): case number (e.g., 'CS0000001')",
  "sys_id": "string (optional): case sys_id (use number OR sys_id)",
  "state": "integer (optional): 1 | 10 | 18 | 6 | 3",
  "category": "integer (optional): 0 | 1 | 2",
  "priority": "integer (optional): 1 | 2 | 3 | 4",
  "impact": "integer (optional): 1 | 2 | 3",
  "urgency": "integer (optional): 1 | 2 | 3",
  "assignment_group": "string (optional)",
  "assigned_to": "string (optional)",
  "close_notes": "string (optional, required for state 6/3)",
  "close_code": "string (optional)",
  "comment": "string (optional): appends to comments array",
  "work_note": "string (optional): appends to work_notes array",
  "u_*": "any (optional): custom fields"
}
```

#### Auto-Updates

**State Transitions:**
- `state` → 6 (Resolved): Set `resolved_at = 2025-10-01T13:00:15Z`
- `state` → 3 (Closed): Set `closed_at = 2025-10-01T13:00:20Z`

**Priority Recalculation:**
- If `priority` provided in update → use it (no recalc)
- Else if `impact` or `urgency` changed AND both now set → recalculate from matrix
- Else → keep existing priority

**Journal Append:**
- If `comment` provided and non-empty → append to `comments` array
- If `work_note` provided and non-empty → append to `work_notes` array
- Empty strings are ignored (not appended)

#### Validation

**Hard Guards:**
- Case must exist (by `number` or `sys_id`)
- If `state` ∈ {6, 3}: `close_notes` required and non-empty
- Referenced sys_ids must exist (if updating consumer/account/contact)

**Soft Validation:**
- Any state transition allowed (no state machine enforcement)

#### Output

```json
{
  "case": {
    // Full updated case record
  }
}
```

#### Errors

- `"case_not_found"`: Case doesn't exist
- `"missing_close_notes"`: Resolving/closing without close_notes
- `"consumer_not_found"`, `"contact_not_found"`: Invalid reference updates

---

### 3. get_cases

Retrieve cases by ID or search criteria from sn_customerservice_case.

#### Input

```json
{
  "number": "string (optional): case number for single fetch (e.g., 'CS0000001')",
  "sys_id": "string (optional): case sys_id for single fetch",
  "consumer": "string (optional): filter by csm_consumer.sys_id",
  "account": "string (optional): filter by account ID",
  "contact": "string (optional): filter by customer_contact.sys_id",
  "state": "array[integer] (optional): filter by states [1, 10, 18, 6, 3]",
  "exclude_state": "array[integer] (optional): exclude states [3]",
  "opened_at_from": "string (optional): filter by opened_at >= ISO-8601 timestamp",
  "opened_at_to": "string (optional): filter by opened_at <= ISO-8601 timestamp",
  "limit": "integer (optional, default 100): max results"
}
```

#### Behavior

**Single Fetch Mode:**
- If `number` or `sys_id` provided → fetch single case by ID
- Ignores all other filter parameters
- Returns 0 or 1 case in array

**Search Mode:**
- If neither `number` nor `sys_id` provided → search by filters
- Applies all filter parameters with AND logic
- Sorts results by `opened_at` DESC (newest first)
- Caps results at `limit` (default 100)

#### Output

```json
{
  "cases": [
    {
      // Full case records
    }
  ]
}
```

#### Notes

- Empty array if no matches (not an error)
- All standard and custom fields included in results

---

### 4. find_user

Find customers by email, sys_id, or name from csm_consumer and customer_contact.

#### Input

```json
{
  "sys_id": "string (optional): exact sys_id",
  "email": "string (optional): email address",
  "name_contains": "string (optional): partial name match",
  "role_filter": "string (optional): 'consumer' | 'contact' | 'any' (default 'any')"
}
```

#### Search Priority

1. If `sys_id` provided → exact lookup
2. Else if `email` provided → exact match (case-insensitive)
3. Else if `name_contains` provided → substring search (case-insensitive)

#### role_filter

- `"consumer"`: Search csm_consumer only
- `"contact"`: Search customer_contact only
- `"any"`: Search both tables

#### Output

```json
{
  "users": [
    {
      "kind": "consumer" | "contact",
      "table": "csm_consumer" | "customer_contact",
      "sys_id": "string",
      "name": "string (computed: first_name + ' ' + last_name)",
      "email": "string",
      "account": "string (only for contacts: Account ID)",
      "account_name": "string (only for contacts: Company name)"
    }
  ]
}
```

#### Behavior

- Returns all matching users (not just first)
- Returns empty array if no matches (not an error)
- `name` field computed from `first_name + " " + last_name`
- `name_contains` searches in computed name field

---

### 5. search_kb

Search knowledge base articles from kb_knowledge. 

#### Input

```json
{
  "query": "string (required, non-empty)",
  "limit": "integer (optional, default 5)"
}
```

#### Search Algorithm

**Keyword-based relevance scoring:**

1. Convert query and article fields to lowercase
2. Split query into individual terms (by whitespace)
3. For each term, count substring occurrences in:
   - `short_description` (each occurrence: +3 points)
   - `text` (each occurrence: +1 point)
4. Sum all points to get article relevance score
5. Sort articles by score descending
6. Return top N results (limit)

**Example:**
- Query: "vpn connection issue"
- Article with "VPN Connection Troubleshooting" in title and "VPN" mentioned 5 times in text
- Score: ("vpn": 3+5=8) + ("connection": 3+2=5) + ("issue": 0) = 13 points

**Notes:**
- Case-insensitive substring matching
- Partial word matches count (e.g., "connect" matches "connection")
- Title matches weighted higher than body matches
- If no matches found, returns empty array

#### Filter

- Only returns articles with `workflow_state = "published"`

#### Output

```json
{
  "articles": [
    {
      "sys_id": "string",
      "number": "string (e.g., KB0012345)",
      "short_description": "string",
      "text": "string (full article content)",
      "kb_category": "string"
    }
  ]
}
```

#### Validation

- Error if `query` is empty string

#### Errors

- `"missing_required_field"`: query is empty

---

### 6. update_tags

Add or remove tags from a case via label_entry.

#### Input

```json
{
  "number": "string (optional): case number (e.g., 'CS0000001')",
  "sys_id": "string (optional): case sys_id (use number OR sys_id)",
  "add": "string (optional): comma-separated tags (e.g., 'vip,urgent')",
  "remove": "string (optional): comma-separated tags"
}
```

#### Behavior

**Parsing:**
- Split by comma
- Strip whitespace from each tag
- Example: `"vip, urgent, escalated"` → `["vip", "urgent", "escalated"]`

**Add Tags:**
- Create `label_entry` record for each new tag
- Skip if tag already exists on case

**Remove Tags:**
- Delete `label_entry` records matching tag names

#### Output

```json
{
  "tags": ["vip", "urgent"]  // Final list of all tags on case
}
```

#### Errors

- `"case_not_found"`: Case doesn't exist

#### Notes

- Tag names provided in agent Policy
- No pre-defined tag validation

---

## Implementation Details

### Timestamps (Fixed Values)

All timestamps use fixed values to ensure deterministic testing:

- **Frozen time context:** 2025-10-01T13:00:00Z
- **Case opened_at:** 2025-10-01T13:00:05Z (on create)
- **Case resolved_at:** 2025-10-01T13:00:15Z (when state → 6)
- **Case closed_at:** 2025-10-01T13:00:20Z (when state → 3)

### Case Number Generation

- Next available = `max(existing case numbers) + 1`
- Example: If DB has CS0000005, next is CS0000006
- Format: `"CS" + str(counter).zfill(7)`
- No separate counter metadata needed

### sys_id Generation

- Use `uuid.uuid4().hex` (32-char lowercase hex, no dashes)
- Example: `"a1b2c3d4e5f67890abcdef1234567890"`

### Journal Arrays

- Stored as simple string arrays: `["comment1", "comment2"]`
- Each `update_case` with `comment` or `work_note` parameter appends to respective array
- Empty strings ignored (not appended)
- Initial state: `[]` (empty array)

### Computed Fields

Not stored in DB, computed in tool responses:

- `name` in csm_consumer = `first_name + " " + last_name`
- `name` in customer_contact = `first_name + " " + last_name`

### Unstable Fields (Exclude from DB Comparison)

Fields that are free-form and excluded from automated comparison:

**sn_customerservice_case:**
- `description`
- `short_description`
- `comments` (array)
- `work_notes` (array)
- `close_notes`

All other fields are stable.

## VERY IMPORTANT:

### Receiving null 

We have optional fields in our tools. Sometimes the agent can send null there instead of [] for example. That’s totally ok and our tool design should be ready to receive null and proceed without error (this means basically empty, the same stuff)

The same must be considered when working with update_case. If the agent sends null in some of the fields when doing update_case - this means the fields with null must be ignored NOT changed to null! 