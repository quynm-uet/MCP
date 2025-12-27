# send_notifications

Send notifications and alerts to individuals or groups through supported communication channels for manufacturing operations.

    This tool enables a manufacturing agent to:
    - Notify teams or individuals about quality alerts (e.g., Cpk/SPC threshold violations)
    - Escalate safety incidents and urgent EHS events
    - Communicate production delays, schedule changes, or critical maintenance issues
    - Broadcast general announcements or targeted alerts to specific roles

    Required Parameters:
    - channel (str, REQUIRED): Communication channel to use for notification. Must be one of:
        * "teams" - Microsoft Teams (supports mentions and direct messages)
        * "email" - Email notifications
        * "sms" - SMS/text message
        * "all" - Send via all available channels
    - recipients (List[str], REQUIRED): List of recipient email addresses, usernames, or phone numbers. For "teams", use Teams usernames or emails; for "email", use email addresses; for "sms", use phone numbers.
    - priority (str, REQUIRED): Urgency level of the notification. Must be one of:
        * "low" - Informational, no immediate action required
        * "medium" - Action recommended, but not urgent
        * "high" - Immediate attention required
        * "critical" - Emergency or incident escalation
    - subject (str, REQUIRED): Subject or title of the notification (e.g., "Cpk Below Threshold for Part B0012", "Production Delay on LINE-03").
    - message (str, REQUIRED): Detailed content of the notification, including relevant context, instructions, or escalation steps.

    Optional Parameters:
    - escalation_level (str, optional): Custom escalation level if not covered by priority.
    - notification_type (str, optional): Type of notification (e.g., "quality_alert", "safety_incident", "maintenance_alert", "production_delay").
    - follow_up_required (bool, optional): If True, indicates that a follow-up action or acknowledgment is required.
    - attachments (list, optional): List of file paths or URLs to include as attachments (supported for "email" and "teams").
    - cc (list, optional): Additional recipients to be copied on the notification (for "email" channel).
    - teams_mention (bool, optional): If True and channel is "teams", mention recipients directly in the Teams message.

    Returns:
    - status (str): "success" if notification was sent, otherwise "failed"
    - notification_sent (bool): True if the notification was successfully sent
    - message_id (str, optional): Unique identifier for the sent message (if available)
    - channel (str): Channel used for notification
    - recipients (list): List of recipient delivery statuses and notification methods
    - delivery_status (str): Overall delivery status ("success", "partial", "failed")
    - escalation_level (str, optional): Escalation level applied
    - follow_up_required (bool, optional): Whether follow-up is required
    - timestamp (str): Time the notification was sent

    Example usage:
    - Send a high-priority Teams alert to quality and process engineers:
        send_notifications(
            channel="teams",
            recipients=["quality_head@company.com", "process_engineer@company.com"],
            priority="high",
            subject="Cpk Below Threshold for Part B0012",
            message="Immediate review required. Cpk dropped below 1.0 for Part B0012 on LINE-02."
        )
    - Send a critical SMS to EHS manager for a safety incident:
        send_notifications(
            channel="sms",
            recipients=["+15551234567"],
            priority="critical",
            subject="Safety Incident: Chemical Spill",
            message="Evacuate area immediately. Chemical spill detected in PAINT-01."
        )
