# Tools design

## Receiving null 

We have optional fields in our tools. Sometimes the agent can send null there instead of [] for example. That’s totally ok and our tool design should be ready to receive null and proceed without error (this means basically empty, the same stuff)

## Hard guards

Keep the hard guards in write tools as minimalistic as possible. Always lean to less hard guards. Implement only the minimal amount that will prevent that would break real world physics. 

Cause our goal is to leave as much space for the future agent to fail with his writes AND we need to be able to track it. Otherwise, the agent will just receive an error and that’s it - we won’t see an incorrect write action in Database. It is very important to keep hard guards and errors as minimal as possible.

# Zendesk

## Unstable fields

In Zendesk tickets fields subject and description are free-form (unstable), they should be marked accordingly to exclude from future DB comparison for reward calculation 

## Zendesk Custom Fields. Specific custom fields must be added to Zendesk ticket table. 

### Overview
The following custom fields have been added to the Zendesk tickets table beyond the standard Zendesk connector fields. They should be added as normal fields on the same level (NOT NESTED FIELDS). All custom fields must be optional. 

### Custom Fields List

#### Ticket Resolution & Categorization
- **closing_id** (string) - ID of user who closed the ticket
- **resolution_category** (enum) - How the ticket was resolved: `provisioned`, `approved`, `denied`, `information_provided`, `escalated`, `escalated_to_ops`, `backlogged`, `duplicate`, `cancelled`, `resolved_by_requester`
- **request_category** (enum) - Type of request: `access_management`, `it_core_infrastructure`, `business_applications`, `security_compliance`, `data_access`, `employee_infrastructure`, `incident_outage`, `process_workflow`, `other`

#### System & Access Fields
- **system_name** (enum) - Target system: `okta`, `aws`, `workday`, `github`, `salesforce`, `snowflake`, `looker`, `tableau`, `actimize`, `quantivate`, `admin_panel`, `splunk`, `slack`, `vpn`, `core_banking`, `card_platform`, `payment_processing`, `other`
- **access_type** (enum) - Type of access requested: `read_only`, `read_write`, `admin`, `api_key`, `vpn_access`, `temporary`, `role_change`, `removal`
- **data_sensitivity** (enum) - Data sensitivity level: `public`, `internal`, `confidential`, `customer_pii`, `financial_data`, `compliance_restricted`, `hr_sensitive`
- **access_duration** (enum) - Duration of access: `permanent`, `24_hours`, `7_days`, `30_days`, `90_days`, `until_date`
- **access_expiry_date** (datetime) - When temporary access expires

#### Approval Workflow
- **approval_required** (enum: yes_no) - Whether approval is needed: `yes`, `no`
- **approval_status** (enum) - Approval state: `not_required`, `pending`, `approved`, `rejected`, `escalated`
- **approver_id** (string) - ID of the approver
- **business_justification** (string) - Business reason for the request

#### Incident Management
- **incident_severity** (enum) - Severity level: `sev1_critical`, `sev2_high`, `sev3_medium`, `sev4_low`
- **customer_impact** (enum) - Customer impact: `yes_active`, `yes_potential`, `no_impact`

#### Compliance & Regulatory
- **compliance_case_id** (string) - Related compliance case ID 
- **regulatory_deadline** (datetime) - Regulatory deadline for completion

#### Asset & Hardware
- **asset_id** (string) - Related hardware asset ID

#### Data Export
- **data_export_format** (enum) - Requested format: `csv`, `json`, `excel`, `sql_query`, `api_access`, `dashboard_access`, `other`

#### Employee Context
- **employee_status** (enum) - Employee status: `active`, `new_hire`, `on_leave`, `contractor`, `departing`

#### SLA Management
- **sla_exception** (enum) - SLA exception reason: `none`, `executive_priority`, `customer_impacting`, `regulatory_deadline`, `security_incident`

## Zendesk articles

        {
          "id": "ART-00001",
          "title": "Access Control Policy Matrix",
          "body": "## Approval Requirements by System Sensitivity\n\n**Public Systems** (Slack, Confluence, Jira): Auto-approved for all employees.\n\n**Internal Systems** (Salesforce, Tableau, Looker, GitHub read-only): IC (Level 1-4) requires manager approval; Manager+ (Level 5+) auto-approved.\n\n**Confidential Systems** (Admin Panel read-only, Snowflake read-only): Manager approval required for all levels.\n\n**Customer PII Systems** (Admin Panel write, Customer DB): IC requires Manager + Security approval; Manager+ requires Security approval.\n\n**Production Infrastructure** (AWS prod, Database write): IC requires Manager + Director + Security; Manager requires Director + Security; Director+ requires Security only. Emergency incidents: Temporary access granted immediately with post-facto notification.\n\n## Role-Based Default Access\n- Customer Support: Admin Panel (read) default; Tier 2+ has Admin Panel (write) and Customer PII default\n- Engineering: Snowflake DWH (depersonalized) default; Production DB temp only for SEV1/2\n- Compliance & Risk: Admin Panel (read/write), Customer PII, Snowflake DWH, Actimize, Quantivate default\n- Finance: Snowflake DWH (depersonalized) default\n- All departments: BI Dashboards (own dept) default",
          "created_at": "2024-01-15T09:00:00Z",
          "updated_at": "2024-11-01T14:30:00Z"
        },
        {
          "id": "ART-00002",
          "title": "Hardware Eligibility and Procurement",
          "body": "## Device Refresh Policies\n\n**Laptop Refresh:** Eligible after 36 months. Devices < 36 months require damage justification or manager approval.\n\n**Warranty Replacement:** Hardware failure on devices < 12 months old: auto-approved under warranty.\n\n## Role-Based Equipment Eligibility\n\n**Auto-approved (no manager approval):**\n- Developers, DevOps, DB admins, Data engineers: First monitor auto-approved\n- Remote employees: Home office equipment (monitor, docking station) auto-approved\n- Executives (Level 8+): All equipment auto-approved\n- All employees: First headset auto-approved\n\n**Requires Manager Approval:**\n- All other roles requesting monitor or docking station\n- Any role requesting second monitor\n- Premium laptop (MacBook Pro) requests\n\n**Not Eligible:**\n- Customer support agents: Cannot request laptop, monitor, or docking station (office equipment provided)\n- Receptionists: Cannot request laptop, monitor, or docking station\n\n## Procurement Lead Times\n- Laptops: 10 business days\n- Monitors: 10 business days\n- Accessories (docking station, headset): 5 business days\n\n## Inventory Locations\nSF, NYC, Austin warehouses. Remote employees ship from nearest warehouse.",
          "created_at": "2024-01-15T09:00:00Z",
          "updated_at": "2024-10-15T11:00:00Z"
        },
        {
          "id": "ART-00003",
          "title": "Incident Response Access Procedures",
          "body": "## Breaking Glass Procedures for Production Access\n\n**SEV1 - Critical** (customer-facing service down, payment failure, data breach):\n- Immediate temporary read-only access to production systems\n- Manager notified post-facto\n- Access duration: Until incident resolved (typically 4-24 hours)\n\n**SEV2 - High** (service degradation, feature partially broken, critical internal system down):\n- Fast-tracked manager approval (can be phone call)\n- Temporary read-only access\n- Access duration: 24 hours\n\n**SEV3 - Medium** (internal system issue, minor feature bug):\n- Standard manager approval required before access\n- Temporary access\n\n**SEV4 - Low** (minor bug, single user issue):\n- Standard access request process, no expedited handling\n\n## Required Documentation\n- Incident ticket ID\n- Customer impact statement\n- Systems requiring access\n\n## Access Expiration\nAll incident access expires after 24 hours. Extensions require new justification and manager re-approval.",
          "created_at": "2024-01-15T09:00:00Z",
          "updated_at": "2024-09-20T16:45:00Z"
        },
        {
          "id": "ART-00004",
          "title": "Employee Equipment Troubleshooting Guide",
          "body": "## Laptop Issues\n\n**Not turning on:** Charge for at least 15 minutes. Hold power button for 10 seconds, then try to turn on again.\n\n**Slow performance / freezing:** Restart the laptop. Close unnecessary applications.\n\n## Software Issues\n\n**Crashes / update errors / sync failures:** Relaunch the application. Reboot laptop. Check for latest version.\n\n## Monitor Issues\n\n**Flicker / no signal / color issues:** Check cable connection (unplug and replug). Turn monitor off and on.\n\n## Headset Issues\n\n**Mic not detected / poor sound / pairing issues:** Check connection (unplug and replug). Test on another device.\n\n## Printer Issues\n\n**Not visible in available printers:** Check if visible from another device. Confirm printer is on. Check power and network cables. Reboot laptop.\n\n## Office Wi-Fi Issues\n\n**Weak signal / connection drops:** Reboot laptop or switch to airplane mode for 1 minute. Close unused apps and unnecessary browser tabs.\n\n---\nIf troubleshooting does not resolve the issue, contact IT Support for further assistance or hardware replacement evaluation.",
          "created_at": "2024-01-15T09:00:00Z",
          "updated_at": "2024-08-10T10:15:00Z"
        },
        {
          "id": "ART-00005",
          "title": "System Directory and Provisioning Methods",
          "body": "## Access Provisioning Methods by System\n\n| System | Provisioning Tool | License Type | Turnaround |\n|--------|------------------|--------------|------------|\n| Slack | Okta | Unlimited | Immediate |\n| Confluence | Okta | Unlimited | Immediate |\n| Jira | Okta | Unlimited | Immediate |\n| Salesforce | Okta | Limited | 1-2 hours |\n| Tableau | Okta + License Mgmt | Limited (50) | 1-2 hours |\n| Looker | Okta | Unlimited | Immediate |\n| GitHub | Okta + GitHub API | Unlimited | Immediate |\n| Snowflake | Snowflake API | Unlimited | 1-2 hours |\n| Admin Panel | Admin Panel API | Unlimited | Immediate |\n| AWS | AWS IAM API | N/A | 1-2 hours |\n| Actimize | Actimize API | Unlimited | 2-4 hours |\n| Quantivate | Quantivate API | Unlimited | 2-4 hours |\n| Splunk | Okta | Limited | 1-2 hours |\n\n## VPN Profiles\n- standard_employee: Basic remote access\n- engineer_dev: Development environment access\n- engineer_prod: Production environment access (requires approval)\n- compliance: Compliance systems access\n- finance: Financial systems access\n\n## BI Dashboard Access Groups\nManaged via Okta groups: bi_marketing_viewers, bi_finance_viewers, bi_executive, bi_product_analytics, bi_operations, bi_compliance",
          "created_at": "2024-01-15T09:00:00Z",
          "updated_at": "2024-11-15T09:30:00Z"
        },
        {
          "id": "ART-00006",
          "title": "Compliance Investigation Data Access Procedures",
          "body": "## General Requirements\n\nAll compliance investigation data access requests MUST include a valid compliance case ID (format: COMP-#######). No data access granted without case reference.\n\n## AML Investigations\n\n**Data Access Scope:**\n- Transaction monitoring alerts (Actimize)\n- Customer account details and history\n- Transaction history and patterns\n\n**Approval:** Compliance team has default access to Actimize and depersonalized data. PII access requires Manager approval.\n\n## Fraud Investigations\n\n**Data Access Scope:**\n- Fraud scoring data (Sift Science)\n- Customer device fingerprints\n- Transaction patterns and velocity\n- Account activity logs\n\n**Approval:** Compliance team has default access. Cross-department requests require Manager + Security approval.\n\n## Regulatory Audits\n\n**Data Export Procedures:**\n- CCO approval required for all regulatory data exports\n- Specific data scope must be documented in request\n- Secure transfer via encrypted channels only\n- All exports logged with case ID, requester, date, scope\n\n## Audit Logging & Retention\n\n- All data access logged with: employee ID, case ID, timestamp, data accessed\n- Logs retained for 7 years per regulatory requirements\n- Quarterly audit review of access patterns",
          "created_at": "2024-01-15T09:00:00Z",
          "updated_at": "2024-10-01T13:00:00Z"
        }
      ]

If some fields are missing in target articles json table - create them logically based on the content 
