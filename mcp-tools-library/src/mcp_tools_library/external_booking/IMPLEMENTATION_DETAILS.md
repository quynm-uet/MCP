# Tools design

## Some of the tools in the specification can be master tools. Please keep this logic and do it correctly, like described in the tool spec. 

1. **Master vs. Separate distinction:**
   - Master Tool: Agent sees 1 tool, passes `action` parameter
   - Separate Tool: Agent sees individual function names as distinct tools

2. **Master Tool Parameter Structure (for implementation):**
   - **`action` parameter:** REQUIRED in tool spec (agent must always specify which operation)
   - **All other parameters:** OPTIONAL in tool spec (email, catalog_id, engagement_code, etc.)
   - **Tool description:** Documents which parameters are required for each specific action
   - **Agent responsibility:** Agent reads tool description + policy document to determine correct parameters for each action
   - **Tool behavior:** If agent provides wrong/missing parameters for a given action, tool returns error with clear message

## Receiving null 

We have optional fields in our tools. Sometimes the agent can send null there instead of [] for example. That’s totally ok and our tool design should be ready to receive null and proceed without error (this means basically empty, the same stuff)

## Hard guards

Keep the hard guards in write tools as minimalistic as possible. Always lean to less hard guards. Implement only the minimal amount that will prevent that would break real world physics. 

Cause our goal is to leave as much space for the future agent to fail with his writes AND we need to be able to track it. Otherwise, the agent will just receive an error and that’s it - we won’t see an incorrect write action in Database. It is very important to keep hard guards and errors as minimal as possible.

# Zendesk

## Unstable fields

## Specific custom fields must be added to Zendesk ticket table. They are also mentioned in the DB schema, but I will duplicate them here:

        {"name": "booking_reference", "type": "string", "required": false},
        {"name": "hotel_id", "type": "string", "required": false},
        {"name": "check_in_date", "type": "datetime", "required": false},
        {"name": "booking_value", "type": "decimal", "required": false},
        {"name": "request_type_detail", "type": "enum.request_type_detail", "required": false},
        {"name": "corporate_account_id", "type": "string", "required": false},
        {"name": "group_booking_id", "type": "string", "required": false},
        {"name": "resolution_action", "type": "enum.resolution_action", "required": false},
        {"name": "refund_amount", "type": "decimal", "required": false},
        {"name": "escalation_reason", "type": "enum.escalation_reason", "required": false}

## Zendesk articles

Are already mentioned in DB schema in kb_articles_data
If some fields are missing in target articles json table - create them logically based on the content 

# Free form fields to be excluded from future DB comparison for reward calculation.
 
**Unstable fields(excluded from DB validation):**
Zendesk:
- `subject` - Agent writes descriptive title summarizing the request
- `description` - Agent can write detailed notes about the interaction

Bookings:
"name": "bookings",
"sor": "Booking_Management_System",
{"name": "special_requests", "type": "array<string>", "required": false, "default": []}

Payments:
"name": "transactions",
"sor": "Payment_Processing_System",
{"name": "reason", "type": "string", "required": false}

Hotels:
"name": "hotels",
"sor": "Hotel_Partner_Portal",
{"name": "amenities", "type": "array<string>", "required": false, "default": []}

CRM:
"name": "customer_profiles",
"sor": "CRM_Salesforce",
{"name": "preferences", "type": "array<string>", "required": false, "default": []},
{"name": "special_notes", "type": "array<string>", "required": false, "default": []},

