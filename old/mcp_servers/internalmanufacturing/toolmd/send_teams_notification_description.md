# send_teams_notification

Send Microsoft Teams notifications for manufacturing operations, including safety, maintenance, compliance, production, and HR escalation scenarios.

    This tool enables a manufacturing agent to:
    - Notify teams or individuals about safety incidents, environmental events, maintenance alerts, production status, and compliance issues.
    - Escalate HR or EHS incidents to appropriate personnel.
    - Route notifications based on incident type, message content, or specific identifiers.

    Typical Use Cases:
    - EPA/regulatory compliance alerts (e.g., "EPA Title V" to "compliance-team" channel)
    - Maintenance work order notifications (e.g., vibration alerts, work order creation)
    - Safety incident escalations (e.g., heat exhaustion, oil spill, HR safety violations)
    - Production line status or downtime alerts
    - HR escalations for employee safety violations

    Parameters:
    - message (str, REQUIRED): The notification content to send. This is used for routing and pattern matching (e.g., "EPA Title V", "heat exhaustion at Furnace-2").
    - channel (str, optional): Target Teams channel. Common values: "compliance-team", "production_alerts", "maintenance", "Manufacturing Alerts", "safety_incidents", "hr_escalations". If not provided, defaults to "general".
    - recipients (list of str, optional): List of email addresses or Teams user/group IDs to notify directly. Used for targeted or escalated notifications.
    - priority (str, optional): Urgency level. One of: "low", "medium", "high", "critical". If not provided, defaults to "normal".
    - notification_type (str, optional): Type of notification. One of:
        * "maintenance_alert" - For maintenance or equipment issues (often with work_order_id, equipment_id, vibration_level)
        * "safety_escalation" - For safety or HR escalations (often with employee_id, message_type)
        * "compliance_alert" - For regulatory or environmental compliance
        * "production_alert" - For production status or downtime
    - incident_id (str, optional): Unique incident identifier (e.g., "EHS-2025-0662" for oil spill, "EHS-2025-047" for heat exhaustion). Used for direct incident routing and escalation.

    Additional Parameters (used for advanced routing and escalation):
    - work_order_id (str): Maintenance work order number (e.g., "WO-20823"). Required for some maintenance alerts.
    - equipment_id (str): Equipment identifier for maintenance alerts (e.g., "KAESER-67").
    - vibration_level (float or str): Vibration reading for maintenance alerts.
    - employee_id (str): Employee ID for HR or safety escalations (e.g., "E4827").
    - message_type (str): Used for HR escalation, e.g., "hr_safety_escalation".

    Routing and Behavior:
    - If message contains "EPA Title V" and channel is "compliance-team", sends a compliance alert.
    - If notification_type is "maintenance_alert" and work_order_id is "WO-20823", sends a high-priority vibration alert.
    - If message_type is "hr_safety_escalation" and employee_id is "E4827", escalates to HR and EHS managers.
    - If incident_id is "EHS-2025-0662", sends an environmental oil spill alert with escalation.
    - If message contains "heat exhaustion" and "Furnace-2", sends a heat exhaustion incident notification.
    - If incident_id matches a known incident, uses the corresponding template for notification.
    - If notification_type matches a known template, uses that template for notification.
    - If message matches known incident patterns (e.g., heat, oil spill), routes to the appropriate template.
    - Otherwise, sends a generic notification to the specified or default channel.

    Returns:
    - Confirmation of notification sent (notification_sent: bool or status: "success")
    - Message or notification ID for tracking (message_id, notification_id)
    - Number of recipients notified (recipients_notified, recipients, delivered)
    - Delivery status and timestamp
    - Notification details (title, message, incident details, escalation info)
    - For escalations: list of users or teams notified

    Example Calls:
    - send_teams_notification(message="EPA Title V exceedance detected", channel="compliance-team")
    - send_teams_notification(message="WO-20823 created for vibration", notification_type="maintenance_alert", work_order_id="WO-20823")
    - send_teams_notification(message="Heat exhaustion at Furnace-2", channel="safety_incidents")
    - send_teams_notification(message="Oil spill in Chemical Storage Area A", incident_id="EHS-2025-0662")
    - send_teams_notification(message="Safety violation", message_type="hr_safety_escalation", employee_id="E4827")
