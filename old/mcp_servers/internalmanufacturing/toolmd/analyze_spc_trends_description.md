# analyze_spc_trends

Analyze Statistical Process Control (SPC) trends, process capability, and compliance for manufacturing processes and products.

    This tool enables a manufacturing agent to:
    - Retrieve real-time and historical SPC metrics for a specific process, operation, or product.
    - Monitor control charts (X-bar, R, etc.) and detect abnormal process variations or shifts.
    - Analyze process capability indices (Cp, Cpk) and their trends over time.
    - Correlate SPC violations with defect spikes or quality issues.
    - Check QMS compliance for specific lots or batches, including approval and audit trail requirements.

    Required Parameters:
    - process_id (str, REQUIRED): Identifier for the process, operation, or step to analyze (e.g., "Part-7745", "Op-12", "PROC-001", "SKN-2007-OP45").

    Optional Parameters:
    - product_id (str): Product identifier related to the process (e.g., "SKU-123", "PROD-001").
    - characteristic (str): Critical dimension or specification to analyze (e.g., "3.250±0.005").
    - time_period (str): Timeframe for analysis. Options:
        * "current_month"
        * "last_7_days"
        * "last_30_days"
        * "Q2_2025"
        * Any custom period supported by the system.
    - lot_number (str): Lot or batch number for compliance or capability checks (e.g., "RJ-9923", "B5547").
    - part_number (str): Alternate product or part identifier (e.g., "PN-3287").
    - operation (str): Specific operation within the process (e.g., "Op20", "Op-12").
    - analysis_type (str): Type of SPC analysis to perform. Options:
        * "cpk_trend" - Analyze Cpk trend over the selected period.
        * "defect_correlation" - Correlate SPC violations with defect rates.
        * "control_chart" - Provide control chart (X-bar, R) analysis.
    - date_range (str): Alternative to time_period for specifying a custom date range (e.g., "2025-05-01 to 2025-05-31").
    - compliance_check (bool): Set to True to trigger QMS compliance verification for a lot or batch.
    - include_abnormal_variations (bool): If True, include detection and reporting of abnormal process shifts or trends.
    - include_control_violations (bool): If True, include details of control limit violations.
    - include_trend_analysis (bool): If True, provide detailed trend analysis of process metrics.

    Returns:
    - For control chart and capability analysis:
        * control_limits: UCL, LCL, mean/centerline values.
        * process_capability: Cp, Cpk, and related indices.
        * out_of_control_points: Number of points outside control limits.
        * trend_detected: Boolean indicating process shifts or trends.
        * abnormal_variations: Details of detected shifts, rule violations, and detection delays (if requested).
    - For Cpk trend analysis:
        * cpk_trend: Daily or period-based Cpk values, trend direction, and rate.
        * intervention_needed: Boolean if process is trending below threshold.
    - For defect correlation:
        * control_violations: List of violations with defect correlation details.
        * defect_correlation: Correlation strength and statistics.
        * recommendations: Actions to address detected issues.
    - For compliance checks:
        * qms_status: Compliance result ("Compliant", "Non-compliant", etc.).
        * required_approval: Any required approvals or emergency procedures.
        * audit_trail_impact: Impact on audit trail or release status.
    - All responses include process_id, characteristic, time_period, and a timestamp.

    Example usage scenarios:
    - Monitor Cpk trend for a process over the last 7 days.
    - Check for abnormal process shifts in a specific operation.
    - Correlate control chart violations with recent defect spikes.
    - Verify QMS compliance for a specific lot before release.
