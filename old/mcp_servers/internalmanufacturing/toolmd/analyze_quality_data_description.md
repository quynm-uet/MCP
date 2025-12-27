# analyze_quality_data

Analyze and report on manufacturing quality data, process capability, compliance, supplier quality, and related metrics.

    This tool enables a manufacturing agent to perform a wide range of quality and compliance analyses, including defect root cause, process capability (Cpk/Ppk), supplier quality, compliance to standards, SPC charting, and more. The agent must specify the type of analysis and provide the required identifiers and context for the scenario.

    Parameters:
     - analysis_type (str, REQUIRED): The type of quality analysis to perform. Must be one of:
        * "defects" - Analyze defect rates, Pareto, and defect trends for a product, SKU, or period.
        * "defect_analysis" - Perform detailed defect root cause analysis for a product, part, lot, or operation.
        * "compliance" - Assess compliance to standards (see 'standard' parameter).
        * "supplier_quality" - Evaluate supplier performance, risk, and DPPM for a supplier or period.
        * "spc" - Retrieve or analyze statistical process control (SPC) data for a product or part.
        * "spc_analysis" - Generate SPC charts and control limits.
        * "capability_study" or "process_capability" - Analyze process capability (Cp, Cpk, Ppk) for a product, part, or operation.
        * "six_sigma" - Perform Six Sigma gap analysis for a product and standard.
        * "quality_hold_analysis" - Analyze quality holds for a specific lot.
        * "pareto" - Generate plant or product-level defect Pareto for a given period.
        * "improvement_plan" - Retrieve improvement or recovery plans for a line or cell.
        * "root_cause" - Root cause analysis for downtime or quality issues.
        * "recovery_actions" - Recommend actions for schedule or quality recovery.
        * "otif_performance" - Analyze on-time-in-full (OTIF) performance for a period.
        * "calibration_status" - Check calibration status for lab instruments (requires standard).
        * "lot_tracking" or "traceability" - Perform lot or material traceability.
        * "quality_hold_status" - Get status of a quality hold (NCR, MRB, etc.).
        * "lab_availability" - Check lab or resource availability.
        * "line_performance" - Analyze line or cell performance.
        * "ncr_status" or "ncr_tracking" - Get NCR status and disposition.
        * "corrective_action" - Retrieve corrective action request (CAR/8D) status.
        * "part_trace" - Trace part or serial number range.
        * "customer_satisfaction" - Analyze customer satisfaction and quality correlation.
        * "historical" - Analyze historical defect reduction or trends.
        * "dashboard_summary" - Get plant or line-level quality dashboard summary.
        * "safety_quality_stop" - Emergency quality stop and containment actions.
        * "ftr" - First time right/rework analysis.
        * "reject_rate" - Reject rate analysis for a line.
        * "comprehensive" - Comprehensive quality analysis for a line or product.
        * "ppm_trend" - PPM trending for a product.
        * "control_effectiveness" - Evaluate effectiveness of quality controls.
        * "otif_recovery" - Retrieve OTIF recovery plan.
        * "aql_sampling" - Get AQL sampling plan for a lot size.
        * "cost_of_quality" - Analyze cost of quality (COQ) breakdown.
        * "real_time_alert" - Get real-time quality or process alerts.
        * "environmental_compliance" - Analyze environmental compliance for a line and period.

    - product_id (str): Product identifier (e.g., "Widget-X", "PN-874", "SKU-123", "B0012", "PRODUCT-X"). Required for most product-level analyses.
    - sku (str): Alternative SKU identifier for product-level analyses.
    - line_id (str): Production line or cell identifier (e.g., "LINE-04", "LINE-06", "CELL-03", "LINE-03").
    - period (str): Time period for analysis. Common values: "last_7_days", "last_30_days", "current_month", "last_month", "Q2-2025", "Q2_2025", "YTD", "last_3_months", "MTD".
    - date_range (str): Alternative to 'period' for specifying analysis window. Accepts: "last_7_days", "last_30_days", "current_month", "last_month", "Q2_2025", "current".
    - metrics (List[str]): List of quality metrics to include in the analysis. Options include:
        * "defect_rate", "ppm", "cpk", "ppk", "fpy", "control_limits", "ftr", "customer_complaints"
    - standard (str): Compliance or quality standard to check. Options include:
        * "ISO9001", "ISO14001", "IATF16949", "RoHS", "ISO_IEC_17025", "AWS D17.1", "six_sigma_3_4_ppm", "ISO 2859-1"
    - Additional context via parameters:
        * lot_number (str): For lot-level or hold analyses.
        * operation (str): For operation-level capability or defect analysis (e.g., "Op-12", "Op-45").
        * part_number (str): For part-level SPC or defect analysis.
        * supplier_id (str): For supplier quality analysis.
        * risk_standard (str): For supplier risk assessment (e.g., "ISO_28000").
        * car_number (str): For corrective action request status.
        * ncr_id (str): For NCR status.
        * cell_id (str): For cell-level analyses.
        * line (str): For line performance or reject rate.
        * customer (str): For customer satisfaction analysis.
        * comparison (str): For historical trend analysis (e.g., "6_month").
        * timeframe (str): For dashboard summary (e.g., "mtd").
        * emergency (bool): For safety/quality stop.
        * lot_size (int): For AQL sampling.
        * resource (str), department (str): For lab/resource availability.
        * serial_range (dict): For part trace (must include "start" key).
        * include_top_defects (bool): To include top defects in part analysis.
        * current_performance (float): For OTIF recovery plan.
        * metric (str), line_group (str): For recovery actions.
        * process_id (str): For process-level analysis.
        * query (str): For generic SPC queries.
        * action (str): For lot release or other special actions.

    Usage notes:
    - At least 'analysis_type' must be provided. Most analyses require 'product_id', 'sku', 'line_id', or 'period' depending on the scenario.
    - For compliance checks, specify 'standard' and optionally 'product_id'.
    - For supplier quality, provide 'supplier_id' or relevant period.
    - For lot/hold analysis, provide 'lot_number'.
    - For operation/part analysis, provide 'operation' or 'part_number'.
    - For dashboard or summary, use 'analysis_type' with 'timeframe' or 'period'.
    - For AQL, provide 'lot_size'.
    - For traceability, provide 'serial_range' or 'lot_number'.

    Returns:
    - A dictionary with analysis results, which may include defect rates, Cpk/Ppk, compliance status, root causes, improvement plans, SPC data, Pareto charts, hold status, customer satisfaction, cost of quality, and more, depending on the analysis_type and parameters provided.
