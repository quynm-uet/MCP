# execute_maximo_maintenance

Execute maintenance operations and retrieve maintenance data from IBM Maximo CMMS.

    This tool allows a manufacturing agent to manage and analyze maintenance activities for plant equipment, including work order creation, preventive maintenance (PM) scheduling, reliability and failure analysis, spare parts checks, and compliance tasks. Use the parameters below to specify the operation and context.

    Parameters:
    - action (str, REQUIRED): The maintenance operation to perform. Must be one of:
        * "query_pm" - Retrieve preventive maintenance schedule for a specific equipment.
        * "query_history" - Get maintenance history for an equipment (optionally filter by history_type).
        * "create_work_order" - Create a new work order for an equipment (requires equipment_id, maintenance_type, and optionally priority, description, alert_reference, trigger_condition).
        * "get_reliability_metrics" - Retrieve reliability metrics (MTBF, MTTR, availability) for an equipment or line.
        * "get_failure_analysis" - Get Pareto analysis of failure modes for an equipment.
        * "check_fmea_requirements" - Check FMEA (Failure Mode and Effects Analysis) requirements for an equipment and issue.
        * "evaluate_pm_deferral" - Assess the impact and requirements for deferring a PM (requires equipment or equipment_id).
        * "check_loto_status" - Verify lock-out/tag-out (LOTO) status for an equipment.
        * "check_edi_validation" - Check EDI (Electronic Data Interchange) compliance for maintenance-related shipments.
        * "weibull_analysis" - Perform Weibull or RCM2 reliability analysis for spares optimization (requires equipment_class).
        * "create_rfid_repair" - Create a work order for RFID tag repair (requires ticket_number or equipment_id).
        * "get_maintenance_schedule" - Retrieve maintenance schedule for an equipment or equipment_class.
        * "get_maintenance_status" - Get current maintenance status for an equipment (optionally include PM schedule and open work orders).
        * "check_parts_availability" - Check spare parts availability for a work order and PM type.
        * "get_pm_schedule" - Retrieve PM schedules for multiple equipment (requires equipment_ids parameter).
        * "get_equipment_status" - Get status and availability for all or a class of equipment (requires equipment_id="ALL" and include_availability).
        * "reliability_analysis" - Retrieve comprehensive reliability metrics for an equipment or class.
        * "fmea_analysis" - Retrieve FMEA analysis for an equipment.
        * "analyze_deferral" - Analyze maintenance deferral for an equipment.
        * "check_loto" - Check LOTO procedure for an equipment.

    - equipment_id (str): The unique identifier for the equipment (e.g., "GA90VSD-03", "MOTOR-1823", "PACK-LINE-01").
    - equipment (str): Alternative equipment name or code (used in some actions).
    - maintenance_type (str): Type of maintenance. Must be one of:
        * "preventive" - Scheduled preventive maintenance.
        * "corrective" - Breakdown or repair maintenance.
        * "predictive" - Condition-based or predictive maintenance.
        * "firmware_update" - Firmware or software update.
    - priority (str): Work order priority. Must be one of: "urgent", "high", "medium", "low".
    - equipment_class (str): Equipment class or group (e.g., "A-class-compressors", "A", "B", "C").
    - analysis_type (str): Type of analysis. Must be one of:
        * "reliability" - Reliability metrics (MTBF, MTTR, availability).
        * "pareto" - Failure mode Pareto analysis.
        * "mtbf_mttr" - Time-based reliability metrics.
        * "rcm2" - Reliability Centered Maintenance (RCM2) analysis.
        * "weibull" - Weibull distribution analysis.
        * "fmea" - FMEA analysis.
    - availability_target (float): Target availability percentage (e.g., 95.0).
    - equipment_type (str): Equipment category (e.g., "compressor", "rfid_tag", "motor", "asset_hierarchy").
    - location (str): Physical location of the equipment (optional, used for filtering).
    - ticket_number (str): Ticket or reference number for RFID or other work orders.
    - Additional parameters:
        * history_type (str): For "query_history", specify type (e.g., "bearing_replacement").
        * metric_type (str): For metric-specific queries (e.g., "mtbf_mttr").
        * period (str): Time period for analysis (e.g., "last_year", "last_6_months").
        * include_trend (bool): Include trend analysis in results.
        * include_sensors (bool): Include sensor data in analysis.
        * pm_type (str): PM service level ("1000_hour", "PM-A", "PM-B").
        * equipment_ids (list): For "get_pm_schedule", list of equipment IDs.
        * alert_reference (str): For work order creation, reference to alert/incident.
        * trigger_condition (str): For predictive maintenance triggers.
        * issue (str): For FMEA, specify the issue (e.g., "noise").
        * include_pm_schedule (bool): For "get_maintenance_status", include next PM.
        * include_work_orders (bool): For "get_maintenance_status", include open work orders.
        * work_order (str): For "check_parts_availability", specify work order number.

    Returns:
        A dictionary with maintenance data, which may include:
        - work_order_id: Created or existing work order number.
        - maintenance_schedule: PM or maintenance schedule details.
        - reliability_metrics: MTBF, MTTR, and availability data.
        - failure_modes: Failure mode analysis and Pareto breakdown.
        - spare_parts: Required parts and their availability.
        - oil_analysis: Oil condition and trend (for compressors).
        - lockout_procedure: LOTO procedure details.
        - fmea_analysis: FMEA results and requirements.
        - deferral_analysis: Deferral risk and requirements.
        - open_work_orders: List of open work orders for equipment.
        - pm_schedules: List of PM schedules for multiple equipment.
        - status: Operation status ("success", "created", etc.).
        - Any other relevant fields depending on the action.

    Example usage:
        - To create a corrective work order for a compressor: set action="create_work_order", equipment_id="GA90VSD-03", maintenance_type="corrective", priority="high".
        - To get PM schedule for multiple compressors: set action="get_pm_schedule", equipment_ids=["GA22VSD-02", "KAESER-67"].
        - To check LOTO status: set action="check_loto_status", equipment="Machine-223".
        - To perform Weibull analysis for spares: set action="weibull_analysis", equipment_class="A-class-compressors".
