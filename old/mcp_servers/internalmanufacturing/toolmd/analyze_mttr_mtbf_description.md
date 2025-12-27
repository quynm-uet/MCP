# analyze_mttr_mtbf

Analyze equipment or fleet reliability using MTBF (Mean Time Between Failures) and MTTR (Mean Time To Repair) metrics.
    This tool provides detailed reliability analytics, failure predictions, availability calculations, and maintenance optimization recommendations for both individual assets and equipment fleets.

    Use this tool to:
    - Retrieve MTBF, MTTR, and availability for a specific equipment, group, or fleet.
    - Compare reliability trends over different timeframes.
    - Assess the impact of preventive maintenance (PM) deferral.
    - Analyze failure patterns and common failure modes.
    - Perform fleet-wide reliability benchmarking.

    Parameters:
    - equipment_id (str, REQUIRED): Identifier for the equipment, group, or fleet to analyze.
        * Examples for individual equipment: "LATHE-001", "MOTOR-1823", "PRESS-07"
        * For fleet or group analysis: "FANUC-FLEET", "COMP-A-CLASS", "RECOIL-LINE-02"
        * If you have an alternative parameter named "equipment", it will be treated as equipment_id.
    - period (str, REQUIRED): Timeframe for the analysis. Must be one of:
        * "last_30_days" - Analyze the last 30 days (default)
        * "last_12_months" - Analyze the last 12 months
        * "last_quarter" - Analyze the last completed quarter
        * "current_month" - Analyze the current month to date
    - analysis_type (str, optional): Specialized analysis mode. Options:
        * "deferral_impact" - Assess risk and impact of PM deferral
        * "failure_patterns" - Analyze failure modes and patterns
        * "fleet_reliability" - Compare reliability across multiple units in a fleet

    Returns:
    - For individual equipment:
        * mtbf_hours (float): Mean time between failures (hours)
        * mttr_hours (float): Mean time to repair (hours)
        * availability (float): Availability percentage
        * reliability_trend (str): "Stable", "Improving", or "Degrading"
        * next_failure_prediction (str): Predicted time window for next failure
    - For fleets or groups:
        * breakdown (dict): MTBF, MTTR, and failure modes by equipment type or unit
        * common_failure_modes (list): Most frequent failure types
    - For specialized analysis:
        * deferral_risk (str): Risk assessment for PM deferral
        * failure_mode_analysis (dict): Failure pattern statistics
        * fleet_comparison (dict): Reliability comparison across units

    Example usage:
    - Analyze a single asset: equipment_id="LATHE-001", period="last_30_days"
    - Fleet reliability: equipment_id="FANUC-FLEET", period="last_12_months", analysis_type="fleet_reliability"
    - Failure pattern analysis: equipment_id="PRESS-07", period="last_quarter", analysis_type="failure_patterns"
    - PM deferral impact: equipment_id="MOTOR-1823", period="current_month", analysis_type="deferral_impact"
