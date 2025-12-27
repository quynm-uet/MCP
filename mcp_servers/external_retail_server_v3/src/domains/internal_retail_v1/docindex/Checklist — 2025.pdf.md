# IT Hardware Lifecycle Checklist

## I. Overview and Purpose
This document provides a comprehensive checklist for managing the complete lifecycle of IT hardware at Hearthline Goods. It serves as a standardized guide for all stages of a device's journey, from procurement to disposal. This checklist is designed for use by all relevant personnel, including IT, People & Talent, and department leadership, to ensure consistent, secure, and compliant hardware management practices. The primary objective is to streamline processes, maintain the security of company data, and ensure adherence to all corporate policies.

> [IMAGE id='IMG-001'] A branded, high-level flowchart-style diagram visually representing the full hardware lifecycle. It starts with "Procurement," moves to "Assignment & Setup," then "In-Service Use," followed by "Return/Replacement," and ends with "Deprovisioning & Disposal." Simple icons like a shopping cart, a laptop with a checkmark, a user at a desk, a return arrow, and a recycling symbol are used for each stage.

## II. Device Deprovisioning
This section outlines the technical procedure for retiring a device from the corporate environment. Correct deprovisioning is critical for security and asset management. The process involves removing the device from our Mobile Device Management (MDM) platform, which enforces security policies, and our Identity Provider (IdP), which controls access to company applications. Following these steps ensures that all corporate data is securely wiped and access privileges are revoked, maintaining compliance with data privacy regulations like the California Consumer Privacy Act (CCPA). Each step must be logged in the corresponding IT service ticket for audit purposes.

Stepwise, the process is as follows:

1.  **Initiate Wipe Command:** From the MDM dashboard, locate the device by its asset tag or serial number. Issue the "Corporate Wipe" or "Full Wipe" command. This action will remotely erase all data on the device and remove its management profile. Verify the command is successfully received and executed by the device.
2.  **Remove from MDM:** Once the wipe is confirmed, delete the device record from the MDM console. This prevents the device from re-enrolling or appearing in active device reports.
3.  **Revoke IdP Sessions:** In the IdP admin portal, locate the user's account associated with the device. Revoke all active sessions and remove the device from their list of trusted endpoints. This step is crucial to prevent unauthorized access using cached credentials.
4.  **Update Asset Registry:** In the IT asset management system, change the device's status to "Retired," "Awaiting Disposal," or "RMA-Sent." Add a note in the device's history detailing the date of deprovisioning and the associated ticket number (e.g., INC-12345). This maintains an accurate inventory.

> [IMAGE id='IMG-002'] Screenshot-style mockup of a fictional MDM dashboard. A device named "HG-LT-1025" is selected. The "Wipe Device" and "Delete Device" buttons are highlighted with red boxes. The device status field, showing "Wipe Initiated," is also highlighted.

## III. RMA Logistics and Packaging Guidance
### Creating and Submitting RMA Tickets
Initiating the Return Merchandise Authorization (RMA) process correctly is a critical first step. All hardware returns require an approved service ticket before any item is shipped. Shipments without an associated ticket will not be processed.

- Use the main IT Service Portal to create a new ticket.
- Select the request type: "Hardware Return/Replacement."
- Fill in all the required fields: Asset Tag, Serial Number, User Name, and a clear reason for the return (e.g., "battery failure," "screen damage," "end-of-lease").
- If it's urgent, mark the priority as 'High' and add a comment explaining why. The IT team will review and approve the RMA, which generates the shipping label.

### Packaging Guidance
Proper packaging is essential to ensure devices are returned safely and without damage. A device that incurs further damage during transit can complicate the return or repair process. The original manufacturer's packaging is the preferred option for shipment. If the original box is unavailable, alternative materials must be used that provide adequate protection against physical shock and electrostatic discharge (ESD), which can damage electronic components.

Here are the best practices:

- Remove any personal stickers or decorations to prepare the device for processing.
- Place the device inside an anti-static sleeve or bag. This is very important for protecting the internal parts.
- Find a sturdy, double-wall cardboard box that is a bit larger than the device. You need space for padding on all sides.
- Add at least 2 inches of bubble wrap or foam padding on the bottom, top, and all four sides of the device. Make sure it cannot move around inside the box.
- Place the printed RMA form inside the box with the device. Seal the box securely with packing tape.
- Affix the shipping label to the top of the box, making sure the barcode is flat and easy to scan. Do not cover it with tape!

> [IMAGE id='IMG-003'] Photo-style mockup showing a laptop inside an anti-static sleeve, nestled securely in a double-wall cardboard box with bubble wrap on all sides. A printed RMA form is visible on top of the bubble wrap.

> [IMAGE id='IMG-004'] Close-up, annotated diagram of an RMA shipping label on a box. Callouts point to: (1) Sender Address (Hearthline Goods), (2) Recipient Address (Vendor/IT Depot), (3) Barcode (highlighted for clarity), and (4) RMA Number (clearly visible).

## IV. Device Assignment and Preparation
As per the established guidelines, the assignment of a new or replacement hardware asset is a procedure that must be executed with meticulous attention to detail to ensure compliance and maintain the integrity of our asset registry. The process commences with the selection of an appropriate device model from the company's approved inventory lists, which are maintained by the IT Procurement team. It is imperative that the selected device aligns with the employee's role requirements and departmental budget allocations. Kindly note that any deviation from the standard models requires formal approval from both the department head and the Chief Technology Officer.

Once a device has been selected, the following steps must be dutifully completed prior to its dispatch or collection. The asset tag, a unique identifier for all company property, must be physically affixed to the device and its serial number must be accurately recorded in our IT asset management system. The status of the device in the system is to be updated from "In Stock" to "Assigned," with the employee's name and ID correctly associated with the asset record. This step is of critical importance, as it forms the basis of our tracking and auditing capabilities, ensuring we can account for all hardware at any given time. This entire process ensures a transparent and accountable chain of custody for all company assets.

> [IMAGE id='IMG-005'] Screenshot-style mockup of an asset management system. The form shows fields for "Asset Tag" (e.g., HG-LT-1026), "Serial Number," "Model" (e.g., Dell Latitude 7420), "Status" (dropdown set to "Assigned"), and "Assigned To" (e.g., John Doe). The "Save" button is highlighted.

## V. Shipment and Pickup Scheduling
Efficient device shipment and pickup require coordination and adherence to the following procedures. Following these steps will prevent unnecessary delays.

#### Scheduling Shipments or Pickups
- For shipments, the approved service ticket will be forwarded to the fulfillment queue. The local DC or 3PL will handle packaging and shipping.
- For on-site pickups (Nevada and Ohio DCs only), the user must schedule a time slot via the link provided in their confirmation email.
- A valid, government-issued photo ID is required for all on-site pickups. No exceptions. The name on the ID must match the employee record.

> **Daily Shipping Cutoff:** All hardware requests fully approved in the system by **2:00 PM local time** will be shipped the same business day. Requests approved after this time will ship on the next business day.

#### Outgoing Hardware Package Contents
- The device itself (laptop, monitor, etc.).
- Power adapter and cable.
- A printed welcome letter with initial setup instructions.
- No other peripherals (mice, keyboards) are included unless specifically requested in the ticket.

> [CHART id='CHRT-001'] A simple vertical bar chart titled "Weekly Device Shipment Volume (Q4 2024 Average)." The X-axis shows days of the week (Monday to Friday). The Y-axis shows "Number of Devices Shipped." The bars show: Monday (65), Tuesday (80), Wednesday (75), Thursday (50), Friday (30). Tuesday is the highest peak.

## VI. Zero-Touch Enrollment & Initial Setup
Our device deployment leverages zero-touch enrollment to streamline setup for new and replacement hardware. This automated process configures the device with all necessary applications, policies, and security settings without requiring manual intervention from IT. The user simply needs to unbox the device, power it on, and connect to a network. The system uses the device's factory-registered serial number to automatically pull our corporate configuration from the vendor's enrollment program (e.g., Apple Business Manager, Windows Autopilot) and apply our MDM profile. This ensures consistency and security across all endpoints from the very first boot.

The user will be guided through the following automated steps:

1.  **Power On and Connect:** The user powers on the device and connects it to a secure Wi-Fi or Ethernet network.
2.  **SSO Authentication:** The device will automatically display the Hearthline Goods login screen. The user authenticates using their standard company credentials and Multi-Factor Authentication (MFA). This Single Sign-On (SSO) action verifies their identity.
3.  **MDM Profile Installation:** After successful authentication, the MDM profile downloads and installs automatically. This process may take 5-10 minutes and the device may restart.
4.  **Application Deployment:** Once the MDM profile is active, a baseline set of applications (e.g., Microsoft Office, Slack, VPN client) will be installed in the background. A compliance check runs to ensure security settings (e.g., disk encryption, firewall) are enabled.

In summary, if the user encounters an error during this process, they should first try restarting the device and reconnecting to the network. If the issue persists after a second attempt, they must contact the IT Help Desk via a support ticket or phone call, providing the device's asset tag and a description of the error message. IT will then troubleshoot remotely or schedule a new device shipment if necessary.

> [IMAGE id='IMG-006'] A sequence of four simple illustrations. 1: A laptop screen showing a Wi-Fi selection menu. 2: A screen with the Hearthline Goods logo and a username/password prompt. 3: A screen showing a progress bar labeled "Installing Company Profile." 4: A final screen showing the standard corporate desktop with application icons.

## VII. Closeout and Confirmation Procedures
The finalization of the hardware lifecycle process, whether for a new assignment or a return, requires a formal closeout procedure to be followed. This ensures that all associated records are updated accurately and that the user has been successfully provisioned or deprovisioned. It is the responsibility of the assigned IT technician or department lead to complete these steps. A successful closeout is confirmed only when the service ticket is resolved and all related asset management records reflect the final status of the hardware. This documentation is subject to periodic internal audits for compliance purposes.

#### Checklist for Final Verification:
- It must be verified that the user can successfully log in to the device with their corporate credentials.
- Access to core systems, including company email and the corporate Virtual Private Network (VPN), should be confirmed as functional.
- For a replacement, the original asset's ticket must be updated to reflect that the old device has been received by our logistics partner (if applicable), and its status in the asset registry must be changed to "RMA-Received."
- A confirmation notification, as per the approved template, is to be sent to the user and their manager.
- The primary service ticket associated with the hardware request must be updated with all relevant notes and set to "Resolved."

> [IMAGE id='IMG-007'] A screenshot of a sample email. The subject is "Confirmation: Your Hearthline Goods Hardware is Ready." The body includes fields for Employee Name, Asset Tag of the new device, and a checklist confirming that login, email, and VPN access have been verified. It also includes a link to the IT Help Desk for any issues.

## VIII. Quick Reference Tables and Visual Aids
The following tables provide a quick reference for key actions, contacts, and deadlines associated with the hardware lifecycle.

#### Key Actions by Lifecycle Stage
| Stage | Key Action | System/Tool | Primary Contact |
|---|---|---|---|
| Device Request | Submit hardware request ticket | IT Service Portal | User's Manager |
| Assignment | Update asset status to "Assigned" | Asset Management System | IT Support |
| Shipment | Package and ship device | Shipping System (DC/3PL) | Supply Chain |
| Return (RMA) | Wipe and deprovision device | MDM / IdP | IT Support |
| Closeout | Resolve ticket and confirm with user | IT Service Portal | IT Support |

> **Critical Deadlines:**
> - **Shipping Cutoff:** 2:00 PM local time for same-day shipment.
> - **End-of-Lease Returns:** Must be initiated 30 days before lease expiration date.

> [CHART id='CHRT-002'] A clean flowchart diagram showing escalation paths. Starts with "User experiences issue." Arrow to "Contact IT Help Desk (Tier 1)." If unresolved, arrow to "Escalate to IT Support (Tier 2)." From there, two branches: for hardware failure, arrow to "Hardware Procurement Team," and for network/access issues, arrow to "Infrastructure Team."

## IX. Contacts and Support Resources
For assistance or questions regarding the hardware lifecycle process, contact the appropriate team using the channels listed below. Directing inquiries to the correct team ensures a timely and effective resolution.

#### Internal Contacts for Escalation
- **General IT Support & Troubleshooting:** IT Help Desk (it-support@hearthline.goods or ext. 4357)
- **Hardware Procurement & Approvals:** IT Procurement Team (procurement.it@hearthline.goods)
- **Shipment & Logistics Issues:** Supply Chain Operations (fulfillment.ops@hearthline.goods)
- **Onboarding/Offboarding Coordination:** People & Talent Team (people@hearthline.goods)

#### Internal Resources
- **Asset Management Portal:** [Link to Internal Asset Portal]
- **RMA & Service Ticket System:** [Link to IT Service Portal]
- **Company Asset Management Policy:** [Link to Policy Document on Intranet]

## X. Revision and Compliance Notes
Kindly be advised that this document is subject to periodic review and revision to ensure its continued alignment with evolving company policies, technological platforms, and regulatory requirements. The version control history is maintained internally by the IT department. All procedures outlined herein are mandatory and have been designed to comply with Hearthline Goods' internal Data Privacy and Asset Management policies. Adherence to this checklist is essential for safeguarding company data, maintaining an accurate inventory of assets, and ensuring operational efficiency across all departments. Feedback for improvement is welcome and should be directed to the IT Support team via a service ticket for consideration in the next revision cycle.

> [CHART id='CHRT-003'] A pie chart titled "Hardware Return Compliance (Q4 2024)." The chart shows three slices: "Compliant - Data Wiped & Ticket Closed" (85%, green), "Minor Exception - Late Ticket Update" (10%, yellow), and "Non-Compliant - No Wipe Confirmation" (5%, red).