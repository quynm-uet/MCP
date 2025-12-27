# manage_ehs_compliance

Manage Environmental Health & Safety (EHS) compliance, reporting, and regulatory operations for manufacturing facilities.

    This tool supports a wide range of EHS and compliance workflows, including:
    - Incident reporting (safety, environmental, behavioral, near-miss, first aid, recordable, SIF_potential)
    - Root cause analysis (RCA) assignment and tracking
    - Safety and environmental audit management (OSHA, EPA, ISO, internal)
    - Certification and training compliance (e.g., PIT, LOTO, J-STD-001, confined space)
    - Environmental monitoring (air, water, VOC, emissions, waste)
    - Behavior-based safety (BBS) and corrective action plans
    - HR escalation for disciplinary action
    - Notification and alerting for compliance, incidents, and schedule changes

    Parameters:
    - action (str, required): The EHS operation to perform. Must be one of:
        * "create_incident" - Report a new incident (safety, environmental, behavioral, near_miss, first_aid, recordable, SIF_potential)
        * "assign_action" - Assign RCA or corrective actions to an incident
        * "get_compliance_status" - Retrieve compliance status for a standard/area
        * "get_environmental_data" - Get environmental metrics (air, noise, waste)
        * "review_compliance" - Review safety or environmental compliance for an area
        * "check_pit_certifications" - Verify powered industrial truck (PIT) certifications
        * "check_certifications" - Check operator or area certifications (e.g., J-STD-001)
        * "training_compliance" - Check or track safety training status
        * "get_safety_metrics" - Retrieve safety metrics dashboard
        * "report_near_miss" - Report a near-miss event
        * "audit" - Perform or retrieve audit results (e.g., cybersecurity, ISO)
        * "environmental_monitoring" - Monitor environmental parameters (air, water, VOC, etc.)
        * "safety_procedures" - Retrieve or update safety procedures
        * "loto_compliance" - Check lockout/tagout compliance
        * "send_alert" - Send compliance or cost variance alerts
        * "send_notification" - Send notifications (e.g., schedule change, expedite)
        * "get_shift_safety" - Get safety data for a shift/area
        * "get_incident_summary" - Get summary of incidents by type/period
        * "get_near_miss_data" - Get near-miss data for a zone/period
        * "get_status" - Retrieve status for incidents, monitoring, or compliance
        * "get_employee_incidents" - Get recent incidents for an employee
        * "check_limits" - Check regulatory limits for a parameter/location
        * "get_monthly_metrics" - Get monthly EHS metrics
        * "log_safety_violation" - Log a safety violation (e.g., LOTO)
        * "check_quality_compliance" - Check quality compliance status
        * "query_lockout_status" - Query lockout/tagout status for equipment
        * "verify_chemical_handling" - Verify chemical handling SOP compliance
        * "get_audit_checklist" - Retrieve audit checklist for a standard/type
        * "escalate_hr" - Escalate an incident to HR for review/discipline
        * "generate_environmental_report" - Generate environmental compliance report
        * "schedule_safety_audit" - Schedule a safety or ergonomic audit
        * "monitor_water_quality" - Monitor water quality at a location
        * "manage_osha_log" - Manage OSHA 300 log (summary, update)
        * "track_training_completion" - Track training completion for a department/type
        * "check_confined_space" - Check confined space entry/permit status

    - type (str, optional): Incident type. One of: "near_miss", "first_aid", "recordable", "SIF_potential", "behavioral", "environmental", "health", "forklift_incident", "chemical_exposure", "ergonomic_concern", "noise_exposure", "hr_safety_logs"
    - location (str, optional): Physical location or equipment (e.g., "DOCK-02", "Tank-A2", "PAINT-01", "Skin Pass Mill", "Furnace-2", "LINE-03", "outfall_002", "CNC-005")
    - area (str, optional): Facility area. One of: "production_floor", "warehouse", "maintenance_shop", "paint_shop", "assembly", "all_zones", or custom area.
    - incident_id (str, optional): Existing incident identifier for updates, RCA, or escalation (e.g., "2025-0342", "EHS-2025-049")
    - assignee (str, optional): Person assigned to RCA/action (e.g., "J.Smith")
    - incident_type (str, optional): Environmental or incident type. One of: "oil_spill", "chemical_release", "air_emission", "environmental", "trip_and_fall", "forklift_incident", "health", "behavioral", "hr_safety_logs"
    - severity (str, optional): Incident severity. One of: "low", "medium", "high", "critical", "SIF_potential"
    - standard (str, optional): Regulatory or audit standard. One of: "OSHA", "EPA", "ISO_14001", "ISO_45001", "ISO_9001_2015", "OSHA_1910_178", "EPA_Title_V", "EPA_regulations", "ICS-CERT", "J-STD-001"
    - certification_type (str, optional): Certification to check. One of: "forklift", "crane", "LOTO", "confined_space", "J-STD-001"
    - training_type (str, optional): Training category. One of: "BBS", "hazmat", "emergency_response", "J-STD-001", "HAZ-COM", or custom.
    - employee_id (str, optional): Employee identifier for certification/training/incident checks (e.g., "EMP-10234", "E4827")
    - Additional parameters:
        * "audit_type": "internal", "external", "cybersecurity", "ergonomic", etc.
        * "compliance_type": "safety", "environmental"
        * "chemical_id": For chemical info/handling
        * "space_id": For confined space checks
        * "shift": For shift safety queries
        * "department": For training/audit context
        * "parameter": For environmental/monitoring checks (e.g., "VOC", "pH")
        * "zone": For near-miss/incident stats
        * "period", "month", "report_type", "time_period": For reporting/metrics
        * "violation_type", "equipment": For safety violation logging
        * "alert_type", "notification_type", "recipients", "order_details": For alerts/notifications
        * "sop_number": For SOP compliance
        * "lockout_type": For lockout/tagout queries

    Returns:
    - Structured data relevant to the requested action, such as:
        * Incident details (incident_id, type, severity, status, corrective actions, RCA, BBS, notifications)
        * Compliance status and audit results (by area, standard, or department)
        * Certification/training status and expiring certifications
        * Environmental and safety metrics (air, water, VOC, noise, waste, near-miss stats)
        * HR escalation case details
        * Notification/alert delivery status
        * OSHA log summaries
        * Safety procedure and LOTO compliance data


    Example usage patterns:
    - Report a near-miss: action="create_incident", type="near_miss", location="DOCK-02"
    - Assign RCA: action="assign_action", incident_id="2025-0342", assignee="J.Smith"
    - Check PIT certifications: action="check_pit_certifications", standard="OSHA_1910_178"
    - Get environmental data: action="get_environmental_data", area="production_floor"
    - Escalate to HR: action="escalate_hr", incident_id="EHS-2025-049", employee_id="EMP-10234"
    - Track J-STD-001 training: action="track_training_completion", training_type="J-STD-001", department="SMT"
    - Monitor water quality: action="monitor_water_quality", location="outfall_002", parameter="pH"
    - Log LOTO violation: action="log_safety_violation", violation_type="LOTO_override_attempt", equipment="Machine-223"
    - Generate environmental report: action="generate_environmental_report", report_type="Q1_emissions"

    For best results, always specify the required parameters for the chosen action. Refer to the enum options above for valid values.
