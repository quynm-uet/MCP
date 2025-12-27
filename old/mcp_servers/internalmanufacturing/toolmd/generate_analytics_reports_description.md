# generate_analytics_reports

Generate analytics reports, dashboards, and business intelligence for manufacturing operations, quality, supply chain, finance, and maintenance.

    This tool enables a manufacturing agent to request a wide range of automated analytics, summary dashboards, and detailed business intelligence reports for plant, line, or enterprise-level decision support. Reports can be tailored by time period, focus area, and specific business or compliance needs.

    Parameters:
    - report_type (str, REQUIRED): The type of report or dashboard to generate. Must be one of:
        * "supplier_scorecard" - Supplier performance (SCOR metrics)
        * "expedite_notification" - Order expedite alerts
        * "yamazumi_chart" - Value-added time and non-value-added breakdown
        * "tco_analysis" - Total cost of ownership for sourcing/RFQ
        * "rcm_analysis" - Reliability centered maintenance
        * "summary" - Executive summary dashboard
        * "energy_optimization" - Energy efficiency and ENMS review
        * "shipping_summary" - Shipping and EDI documentation
        * "variance_corrective_actions" - Cost variance and corrective actions
        * "dbr_implementation" - Drum-Buffer-Rope (TOC) planning
        * "demand_forecast" - Demand prediction and S&OP
        * "line_balancing_analysis" - Production line balancing
        * "abc_xyz_matrix" - Inventory ABC-XYZ classification
        * "compliance_readiness" - Regulatory compliance status
        * "forecast_accuracy" - Forecast performance (MAPE, bias)
        * "robot_optimization" - Robotic cell utilization and optimization
        * "financial_dashboard" - Financial P&L and cost metrics
        * "warehouse_summary" - Warehouse and inventory movement
        * "quality_analysis" - Quality metrics and process capability
        * "cost_analysis" - Detailed cost breakdown and drivers
        * "powerbi_dashboard" - PowerBI dashboard creation
        * "spc_quality_analysis" - Statistical process control (SPC) analysis
        * "cost_variance" - Cost variance report
        * "customer_analytics" - Top customer and revenue analysis
        * "dashboard_template" - Available dashboard templates
        * "inventory_analysis" - Inventory turnover and SKU analysis
        * "production" - Production analytics
        * "maintenance" - Maintenance analytics
        * "energy" - Energy analytics
        * "quality" - Quality analytics
        * "compliance_audit" - Compliance audit report
        * "safety" - Safety metrics and TRIR

    - period (str, REQUIRED): The time period for the analysis. Must be one of:
        * "current_month" (default)
        * "Q2-2025", "Q1-2025", etc. (specific quarter)
        * "last_7_days", "last_30_days" (rolling periods)
        * "immediate" (real-time)
        * "next_30_days" (forward-looking)
        * "monthly", "daily", "current_quarter", "current_year", "May", "2025-05", etc.

    - focus_areas (list of str, optional): Specific focus areas for the report. Examples:
        * For variance: ["material", "labor", "overhead"]
        * For energy: ["compressors", "hvac", "production"]
        * For robots: ["utilization", "cycle_time", "path_optimization"]

    - constraint (str, optional): Constraint for DBR or other planning (e.g., "oven_capacity").
    - product_family (str, optional): Product family for focused analysis.
    - analysis_type (str, optional): Type of analysis, e.g.:
        * "inventory", "production", "quality", "maintenance", "energy", "enms_review"
    - line_id (str, optional): Production line or cell identifier.
    - analysis_period (str, optional): Alternate period for analysis.
    - order (str, optional): Order number for expedite or shipping reports.

    Additional parameters for advanced or report-specific options:
    - include_scor_metrics (bool): Include SCOR metrics in supplier scorecard.
    - include_recommendations (bool): Add actionable recommendations.
    - include_ddmrp (bool): Include Demand Driven MRP analysis.
    - format (str): Output format. Options: "S&OP_presentation", "executive_summary", "detailed".
    - standard (str): Compliance standard. Options: "ISO9001", "ISO_9001_2015", "EPA_Title_V", etc.
    - equipment_type (str): Equipment category for optimization.
    - sku (str): Product SKU for demand or inventory analysis.
    - material_type (str): Material category for ABC-XYZ.
    - optimization_target (str): Target metric for optimization.
    - dashboard_config (dict): PowerBI dashboard configuration (e.g., {"name": "Plant-Level KPI Dashboard"}).
    - rfq_id (str): RFQ identifier for TCO analysis.
    - equipment_id (str): Equipment identifier for RCM or maintenance analysis.
    - process_id (str): Process identifier for SPC analysis.
    - customer (str): Customer name for forecast accuracy.
    - part_number (str): Part number for warehouse summary.
    - operation (str): Operation code for quality analysis.
    - filter (str): Filter for inventory analysis (e.g., "top_revenue_skus").
    - metrics (list of str): Metrics to include in dashboard or analysis.
    - template_category (str): Dashboard template category (e.g., "production").
    - parameters (dict): Additional parameters for cost analysis.

    Returns:
    - A dictionary containing report data. Depending on report_type, may include:
        * report_generated (bool): Success indicator
        * report_id (str): Unique report identifier
        * dashboard_url (str): URL for dashboards
        * metrics, findings, trends, recommendations, visualizations, and action items
        * For mock/test cases: {"status": "success", "data": "Mock response for Generate_Analytics_Reports"}

    Example usage:
        generate_analytics_reports(
            report_type="supplier_scorecard",
            period="Q2-2025",
            include_scor_metrics=True
        )
