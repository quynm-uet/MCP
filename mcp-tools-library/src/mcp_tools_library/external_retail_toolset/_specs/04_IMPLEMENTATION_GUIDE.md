# IMPLEMENTATION GUIDE
## Custom Tools - TechHome Direct

This document provides implementation details for all custom tools (non-Primary App tools). It defines state machines, write behaviors, and complex logic that developers need to implement the tools correctly.

---

## 1. STATE MACHINES

This section defines all status-based state machines and which tools are responsible for state transitions.

### 1.1 Order Status State Machine

**States:** `pending_payment`, `processing`, `shipped`, `installation_scheduled`, `delivered`, `cancelled`

**Transitions:**

| From State | To State | By Tool(s) | Notes |
|------------|----------|-----------|-------|
| `pending_payment` | `processing` | (Payment system, not our tools) | Payment authorized externally |
| `pending_payment` | `cancelled` | `cancel_order` | Order cancelled before payment |
| `processing` | `shipped` | (Warehouse system, not our tools) | Order shipped from warehouse |
| `processing` | `installation_scheduled` | (Installation system, not our tools) | For orders with installation service |
| `processing` | `cancelled` | `cancel_order` | Order cancelled before shipment |
| `installation_scheduled` | `delivered` | (Installation system, not our tools) | Installation completed |
| `shipped` | `delivered` | (Carrier system, not our tools) | Delivery confirmed |

**No State Changes By Our Custom Tools** - Our tools only read order status to determine allowed actions. Order status changes are managed by external systems (payment, warehouse, carrier, installation).

---

### 1.2 Payment Status State Machine

**States:** `authorized`, `declined`, `pending_authorization`, `failed`

**Transitions:**

| From State | To State | By Tool(s) | Notes |
|------------|----------|-----------|-------|
| `pending_authorization` | `authorized` | `charge_customer` | New charge authorized successfully |
| `pending_authorization` | `declined` | `charge_customer` | New charge declined |
| `pending_authorization` | `failed` | `charge_customer` | Payment processing error |

**Note:** `get_payment_status` only reads status. Payment transactions created by `charge_customer` start in `pending_authorization` and transition based on payment gateway response (simulated in mock implementation).

---

### 1.3 RMA Status State Machine

**States:** `pending`, `approved`, `shipped_to_warehouse`, `received`, `refunded`, `cancelled`

**Transitions:**

| From State | To State | By Tool(s) | Notes |
|------------|----------|-----------|-------|
| (none) | `approved` | `create_rma` | New RMA created and immediately approved |
| `approved` | `shipped_to_warehouse` | (Customer/Carrier system) | Customer ships item back |
| `shipped_to_warehouse` | `received` | (Warehouse system) | Item received at warehouse |
| `received` | `refunded` | (Finance system) | Refund processed after receipt |
| `approved` | `cancelled` | (Customer service, not our tools) | Customer cancels return |

**Tool Impact:** `create_rma` creates RMA with status=`approved`. Subsequent status changes handled by external systems (warehouse, finance).

---

### 1.4 Warranty Claim Status State Machine

**States:** `pending`, `approved`, `in_progress`, `completed`, `denied`

**Transitions:**

| From State | To State | By Tool(s) | Notes |
|------------|----------|-----------|-------|
| (none) | `pending` | `file_warranty_claim` | New claim filed with warranty provider |
| `pending` | `approved` | (Warranty provider system) | Claim approved by provider |
| `pending` | `denied` | (Warranty provider system) | Claim denied by provider |
| `approved` | `in_progress` | (Warranty provider system) | Repair/replacement in progress |
| `in_progress` | `completed` | (Warranty provider system) | Claim resolved |

**Tool Impact:** `file_warranty_claim` creates claim with status=`pending`. All subsequent transitions managed by external warranty provider (Extend).

---

### 1.5 Installation Job Status State Machine

**States:** `scheduled`, `in_progress`, `completed`, `cancelled`, `issue_reported`

**Transitions:**

| From State | To State | By Tool(s) | Notes |
|------------|----------|-----------|-------|
| (none) | `scheduled` | (Order system, not our tools) | Installation service purchased with order |
| `scheduled` | `cancelled` | `cancel_installation` | Customer cancels before appointment |
| `scheduled` | `in_progress` | (Technician app) | Technician starts job |
| `in_progress` | `completed` | (Technician app) | Job finished successfully |
| `completed` | `issue_reported` | (Implied by `reschedule_installation` with reschedule_reason='workmanship_issue') | Customer reports workmanship issue |
| `issue_reported` | `scheduled` | `reschedule_installation` | Corrective service scheduled |

**Tool Impact:** 
- `cancel_installation` sets status to `cancelled`
- `reschedule_installation` can set status to `issue_reported` then back to `scheduled` if reschedule_reason='workmanship_issue'

---

### 1.6 Tracking Status State Machine

**States:** `pending`, `in_transit`, `delayed`, `delivered`, `exception`, `returned_to_sender`

**Transitions:**

| From State | To State | By Tool(s) | Notes |
|------------|----------|-----------|-------|
| `pending` | `in_transit` | (Carrier system) | Package picked up |
| `in_transit` | `delayed` | (Carrier system) | Delivery delay detected |
| `in_transit` | `exception` | (Carrier system) | Delivery exception (weather, address issue) |
| `in_transit` | `delivered` | (Carrier system) | Successfully delivered |
| `exception` | `returned_to_sender` | (Carrier system) | Undeliverable, returning to origin |
| `returned_to_sender` | `in_transit` | `reship_order` | Order reshipped with corrected address |

**Tool Impact:** `reship_order` creates new shipment with status=`pending` which will transition to `in_transit` when shipped. All other transitions are carrier-managed.

---

## 2. PER-TOOL WRITE BEHAVIOR

This section categorizes all tools by their write behavior and identifies which database tables they modify.

### 2.1 Read-Only Tools (12 tools)

These tools only query the database and return data without modifications:

| Tool Name | Primary Tables Read | Purpose |
|-----------|-------------------|---------|
| `get_customer_profile` | `customer_profiles` | Retrieve customer tier, score, behavioral segment |
| `get_order` | `orders`, `order_line_items` | Retrieve order details with line items |
| `get_shipment_tracking` | `shipments`, `carrier_tracking` | Retrieve shipment and tracking info |
| `check_inventory` | `inventory_records` | Check product availability |
| `get_product_details` | `products` | Retrieve product specifications |
| `get_membership_details` | `membership_records` | Retrieve membership and points balance |
| `get_payment_status` | `payment_transactions` | Retrieve payment transaction status |
| `check_warranty_coverage` | `warranty_contracts` | Check active warranty coverage |
| `get_installation_job` | `installation_jobs` | Retrieve installation job details |
| `get_promotion_details` | `active_promotions` | Retrieve promotion code details |
| `get_discount_application` | `discount_applications` | Retrieve applied discounts for order |
| `get_rma_status` | `rma_records` | Retrieve RMA status and fees |

---

### 2.2 Write Tools (13 tools)

These tools modify database state:

#### Single-Table Write Tools

| Tool Name | Table Written | Records Created | Records Updated |
|-----------|--------------|-----------------|-----------------|
| `create_rma` | `rma_records` | 1 new RMA | None |
| `create_replacement_order` | `orders` | 1 new order | None |
| `cancel_order` | `orders` | None | 1 (status→cancelled) |
| `update_order_address` | `orders` | None | 1 (address fields) |
| `update_shipping_speed` | `orders` | None | 1 (shipping_speed, shipping_cost) |
| `create_refund` | `refunds` | 1 new refund | None |
| `charge_customer` | `payment_transactions` | 1 new transaction | None |
| `file_warranty_claim` | `warranty_claims` | 1 new claim | None |
| `reschedule_installation` | `installation_jobs` | None | 1 (scheduled_date, possibly status) |
| `add_points_to_balance` | `membership_records` | None | 1 (points_balance) |

#### Multi-Table Write Tools

| Tool Name | Tables Written | Description |
|-----------|---------------|-------------|
| `reship_order` | `orders`, `shipments`, `carrier_tracking` | Updates order address (1), creates new shipment (1), creates new tracking record (1) |
| `cancel_installation` | `installation_jobs`, `orders` | Updates job status to cancelled (1), removes installation_service_id from order (1) |
| `update_membership_status` | `membership_records`, `customer_profiles`, `users` | Creates/cancels membership (1), updates customer_tier in customer_profiles (1) and users (1) for consistency |

**Critical Note on update_membership_status:** This tool writes to both `customer_profiles` (CDP) and `users` (Zendesk) tables to maintain customer_tier synchronization across systems. This is realistic as customer tier affects both internal operations (CDP) and support interactions (Zendesk).

---

## 3. TOOL DETAILS - COMPLEX LOGIC

This section provides detailed implementation logic for tools with non-obvious calculations or multi-step processes. Read-only tools are omitted as their logic is straightforward (query and return).

### 3.1 create_rma

**Complexity:** None beyond spec. Agent provides all calculated fees.

**Implementation Notes:**
- Accept all fee inputs (restocking_fee, return_shipping_cost, removal_fee) without validation against item price or customer tier
- This allows testing if agent calculated fees correctly
- Generate deterministic RMA ID: `RMA-########` using sequential counter
- Set status to `approved` immediately
- No hard guards on fee amounts

---

### 3.2 create_replacement_order

**Complexity:** Inventory check and order creation.

**Implementation Logic:**
1. Query `inventory_records` by SKU
2. If `available_quantity` = 0, raise error with code 409 (hard guard - realistic)
3. Decrement `available_quantity` by quantity ordered (optimistic - don't reserve, just reduce)
4. Create new order record:
   - Generate deterministic order ID: `ORD-########` using sequential counter with prefix `ORD-2` to distinguish from original orders
   - Set `status` = `processing`
   - Set `total_amount` = 0.00 (no charge for replacements)
   - Set `subtotal_amount` = 0.00
   - Set `discount_amount` = 0.00
   - Copy shipping address from input
   - Set `shipping_speed` from input
   - Set `fulfillment_type` = `warehouse` (replacements always from warehouse)
   - Set `installation_service_id` = null (replacements don't include installation)
5. Create associated `order_line_items` record:
   - Generate line item ID: `LIN-########`
   - Link to new order_id
   - Set quantity, sku from input
   - Query `products` to get product_name
   - Set all prices to 0.00
6. Return new order_id and status

---

### 3.3 cancel_order

**Complexity:** Conditional refund initiation.

**Implementation Logic:**
1. Query `orders` by order_id
2. Check current status:
   - If `shipped`, `installation_scheduled`, or `delivered`: raise 400 error (hard guard)
   - If `pending_payment` or `processing`: proceed
3. Update order status to `cancelled`
4. Check if payment was authorized:
   - Query `payment_transactions` for this order_id
   - If transaction exists with status=`authorized`: set `refund_initiated`=true (automatic refund would be triggered)
   - If no transaction or status≠`authorized`: set `refund_initiated`=false
5. Return order_id, new status, refund_initiated flag

**Note:** Actual refund creation is separate (would be handled by payment system or via create_refund tool by agent).

---

### 3.4 update_order_address

**Complexity:** None beyond spec. No time validation.

**Implementation Logic:**
1. Query `orders` by order_id
2. Check current status:
   - If NOT `processing`: raise 400 error (hard guard)
   - If `processing`: proceed (NO check on order_date vs current time - agent's responsibility)
3. Update address fields: `shipping_address_line1`, `shipping_address_city`, `shipping_address_state`, `shipping_address_zip`
4. Return order_id, address_updated=true, and new address fields

---

### 3.5 update_shipping_speed

**Complexity:** Cost difference calculation. No time validation.

**Implementation Logic:**
1. Query `orders` by order_id
2. Check current status:
   - If NOT `processing`: raise 400 error (hard guard)
   - If `processing`: proceed (NO check on order_date vs current time - agent's responsibility)
3. Calculate cost difference based on shipping speed costs:
   ```
   SHIPPING_COSTS = {
     'standard': 0.00,
     'expedited': 15.00,
     'next_day': 29.99
   }
   
   old_cost = SHIPPING_COSTS[current_shipping_speed]
   new_cost = SHIPPING_COSTS[new_shipping_speed]
   cost_difference = new_cost - old_cost
   ```
4. Update order: `shipping_speed` = new_shipping_speed, `shipping_cost` = new_cost
5. Recalculate `total_amount` = `subtotal_amount` - `discount_amount` + new_shipping_cost
6. Return order_id, old_shipping_speed, new_shipping_speed, cost_difference, updated=true

**Note:** Positive cost_difference means agent must call `charge_customer`. Negative means agent must call `create_refund`.

---

### 3.6 create_refund

**Complexity:** Transaction lookup for refund linkage.

**Implementation Logic:**
1. Query `payment_transactions` by order_id to find original transaction_id
2. If no transaction found: raise 404 error
3. If transaction found: get transaction_id
4. Create new refund record:
   - Generate refund ID: `RFD-########`
   - Link to transaction_id and order_id
   - Store amount (no validation against original transaction amount - allows testing agent errors)
   - Store refund_reason enum value
   - Set status = `pending`
   - Set refund_date = current timestamp
5. Return refund_id, transaction_id, amount, status, refund_date

---

### 3.7 charge_customer

**Complexity:** New transaction creation.

**Implementation Logic:**
1. Verify order_id and customer_id exist (query `orders` and `customer_profiles`)
2. Create new payment transaction:
   - Generate transaction ID: `TXN-########`
   - Link to order_id and customer_id
   - Store amount (no validation - allows testing agent errors)
   - Store charge_reason enum value
   - Set status = `authorized` (simulate successful charge in mock)
   - Set transaction_date = current timestamp
   - Set payment_method = "Card on file" (or retrieve from customer's payment method)
3. Return transaction_id, order_id, amount, status, transaction_date

---

### 3.8 reship_order

**Complexity:** Multi-table updates and conditional fee calculation.

**Implementation Logic:**
1. Query `shipments` by order_id to get existing shipment_id
2. Query `carrier_tracking` by tracking_number from shipment
3. Verify tracking_status = `returned_to_sender` (hard guard - realistic)
4. If tracking_status ≠ `returned_to_sender`: raise 400 error
5. Update order address fields in `orders` table
6. Create new shipment record:
   - Generate shipment ID: `SHP-########` (sequential, separate from original shipments)
   - Link to same order_id
   - Set carrier = same as original shipment
   - Generate new tracking_number: `TRK-############` (12-digit sequential)
   - Set ship_date = current timestamp
   - Set estimated_delivery_date = current timestamp + 5 days
7. Create new carrier_tracking record:
   - tracking_number = new tracking number
   - shipment_id = new shipment ID
   - carrier = same as original
   - status = `pending` (will transition to in_transit when shipped)
   - estimated_delivery = same as shipment
   - last_update = current timestamp
8. Calculate reship_cost:
   ```
   if customer_fault == true:
       reship_cost = 15.00
   else:
       reship_cost = 0.00
   ```
9. Return order_id, new_shipment_id, new_tracking_number, reship_cost, reship_initiated=true

**Note:** If reship_cost > 0, agent must call `charge_customer` separately.

---

### 3.9 file_warranty_claim

**Complexity:** None beyond spec.

**Implementation Logic:**
1. Verify contract_id exists in `warranty_contracts` table
2. Create new warranty claim:
   - Generate claim ID: `WCL-########`
   - Link to contract_id and customer_id
   - Store warranty_issue_type enum value
   - Convert to issue_description: map enum to readable text (e.g., "product_not_functioning" → "Product not functioning properly")
   - Set status = `pending`
   - Set claim_date = current timestamp
3. Return claim_id, status, claim_date

**Note:** No validation on contract validity dates or coverage - allows testing agent routing errors.

---

### 3.10 reschedule_installation

**Complexity:** Conditional status change for workmanship issues.

**Implementation Logic:**
1. Query `installation_jobs` by job_id
2. Check current status:
   - If `cancelled`: raise 400 error (hard guard)
   - Otherwise proceed
3. Store old_scheduled_date from current record
4. Check reschedule_reason:
   - If reschedule_reason = `workmanship_issue` AND current status = `completed`:
     - First set status = `issue_reported`
     - Then set status = `scheduled` (simulating corrective service scheduling)
   - Otherwise: keep current status (usually `scheduled`)
5. Update scheduled_date to new_scheduled_date
6. Return job_id, old_scheduled_date, new_scheduled_date, status

---

### 3.11 cancel_installation

**Complexity:** Multi-table update and fee calculation.

**Implementation Logic:**
1. Query `installation_jobs` by job_id
2. Check current status:
   - If `completed` or `in_progress`: raise 400 error (hard guard)
   - Otherwise proceed
3. Get service_cost from job record
4. Update installation_jobs: set status = `cancelled`
5. Update `orders` table: set installation_service_id = null (remove link)
6. Calculate fees:
   ```
   service_cost_refunded = service_cost (original installation charge)
   ```
7. Return job_id, status=`cancelled`, service_cost_refunded

**Note:** Agent must call `create_refund` for service_cost_refunded.

---

### 3.12 update_membership_status

**Complexity:** Multi-table synchronization.

**Implementation Logic:**

**For action = 'upgrade':**
1. Query `membership_records` to check if customer already has active Plus membership
2. If active membership exists: raise 400 error
3. Create new membership record:
   - Generate membership ID: `MEM-########`
   - Link to customer_id
   - Set membership_type = 'plus'
   - Set status = 'active'
   - Set start_date = current date (00:00:00)
   - Set end_date = current date + 1 year (23:59:59)
   - Set points_balance = 0
4. Update `customer_profiles`: set customer_tier = `plus_member`
5. Update `users` (Zendesk): set customer_tier = `plus_member`
6. Return customer_id, new membership_id, new_tier=`plus_member`, action_completed='upgraded', start_date, end_date

**For action = 'cancel':**
1. Query `membership_records` to find active membership
2. If no active membership: raise 400 error
3. Update membership record: set status = 'cancelled'
4. Update `customer_profiles`: set customer_tier = `standard`
5. Update `users` (Zendesk): set customer_tier = `standard`
6. Return customer_id, new_tier=`standard`, action_completed='cancelled'

**Critical:** Must update customer_tier in BOTH `customer_profiles` and `users` tables to maintain synchronization between CDP and Zendesk systems.

---

### 3.13 add_points_to_balance

**Complexity:** Balance calculation and validation.

**Implementation Logic:**
1. Query `membership_records` by customer_id where status='active'
2. If no active membership found: raise 400 error (only Plus members can receive points)
3. Get old_balance = current points_balance
4. Calculate new_balance = old_balance + points_to_add
5. Update membership record: set points_balance = new_balance
6. Return customer_id, old_balance, points_added, new_balance

**Note:** No validation on points_to_add amount (could be negative if agent makes error) - allows testing.

---

## 4. UNSTABLE FIELDS (Excluded from DB Hash Comparison)

### 4.1 Zendesk Tables

**tickets table:**
- `subject` - AI-generated ticket subject line, will vary between test runs
- `description` - AI-generated ticket description, will vary between test runs

**Reason:** These fields are generated by the AI agent based on the conversation context and cannot be predicted or controlled in test scenarios. The business logic we're testing (order processing, returns, refunds, etc.) does not depend on the exact wording of these fields.

---

**End of Implementation Guide**

