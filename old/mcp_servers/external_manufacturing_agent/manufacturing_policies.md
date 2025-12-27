## ACME Manufacturing Policy & SOP Suite

### 1. Order Cancellation Policy
**Purpose:** Define clear rules for order cancellation to reduce financial and production waste.

**Scope:** Applies to customer service agents, sales coordinators, and logistics team members.

**Policy:**
- Orders may be canceled **only** if they are in the "Confirmed" status. Once production starts, cancellation requires escalation.
- No cancellation allowed after order is shipped.

**Procedure:**
1. Check order status in SAP.
2. If status is "Confirmed", proceed with cancellation.
3. If status is "In Production", escalate to Production Supervisor.
4. Calculate refund based on order value minus any non-recoverable material or labor costs.
5. Issue confirmation via Exchange Notification.
6. Refund to be processed via ServiceNow RMA within 3–5 business days.

---

### 2. Order Delay Escalation SOP
**Purpose:** Standardize how delays due to material shortages or bottlenecks are handled.

**Procedure:**
1. Use SAP to verify order holds.
2. Check WMS for incoming inventory and lead times.
3. Identify alternate fulfillment options via SharePoint Catalog.
4. If delay exceeds 5 business days, apply compensation (5% standard discount) using Dynamics.
5. Use the customer delay communication template to notify stakeholders.

---

### 3. Production Progress Inquiry Protocol
**Purpose:** Assist agents with providing accurate production updates to customers.

**Steps:**
1. Query MES to get routing step and % completion.
2. Include OEE metrics only if <95%.
3. Use MES estimate for completion date.
4. Format: "Your order is currently in [Stage], [X]% complete. Estimated to finish by [date]."

---

### 4. Refund Handling Policy
**Purpose:** Ensure refunds are accurate, auditable, and timely.

**Policy Points:**
- Refunds are only issued upon order cancellation or defective return.
- Finance must approve all refunds >$10,000.
- Refund confirmation sent via Exchange with case ID.

**Timeline:** 3–5 business days.

**Required Docs:**
- Cancelation request or RMA approval.
- SAP order snapshot.

---

### 5. Certificate of Analysis (CoA) Issuance Procedure
**Purpose:** Ensure consistent quality reporting and documentation compliance.

**Steps:**
1. Query LIMS using lot number and test standard.
2. Validate that results meet ASTM or ISO specs.
3. CoA must be digitally signed by QA Manager.
4. Include blockchain hash where applicable.
5. Deliver via Exchange as PDF.

---

### 6. Product Specification Query Guide
**Purpose:** Provide correct specs and alternatives to internal/external stakeholders.

**Process:**
1. Search SharePoint Product Catalog.
2. Cross-check in PLM for critical tolerances or compliance.
3. When offering alternatives:
   - Ensure dimensional compatibility.
   - Check availability in WMS.
4. Include CE, RoHS, or IEC certs when relevant.

---

### 7. Equipment Error Troubleshooting SOP
**Use Case:** Common in field support scenarios.

**Steps:**
1. Look up error code in Service Manual (linked via PLM).
2. Provide Level 1 diagnostics: cable check, alignment, diagnostic code.
3. Escalate to field engineering if unresolved.
4. Log ticket in ServiceNow if replacement needed.

---

### 8. Shipment Tracking & POD Handling Policy
**Goal:** Keep customer informed and reduce inbound support volume.

**Process:**
1. Use TMS to pull status.
2. Check GPS and location scan timestamps.
3. If in transit >5 days, trigger SLA alert.
4. Send tracking update and POD (if available) via Exchange.

---

### 9. Agent Pre-Action Checklist
**Checklist Before Taking Action:**
- ☑ Confirm order ID and status in SAP
- ☑ Check for production or shipment holds
- ☑ Validate SKU/quantity/price match
- ☑ Ensure documentation is ready (e.g. cancellation reason, RMA, refund memo)
- ☑ Record agent notes in CRM/SAP

---

### 10. Credit & Payment Info Disclosure Policy
**Data Disclosure Rules:**
- Use only SAP & Dynamics to retrieve balances.
- Share info with authorized customer contacts only.
- Include: credit limit, balance, next payment due.
- Do NOT disclose payment history beyond rating unless requested in writing.

---

End of ACME Manufacturing Policy Suite v1.0

