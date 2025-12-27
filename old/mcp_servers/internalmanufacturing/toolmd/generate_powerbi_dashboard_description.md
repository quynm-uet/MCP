# generate_powerbi_dashboard

Generate a PowerBI dashboard for manufacturing operations, quality, warehouse, or cost analysis.
    This tool creates interactive dashboards for real-time visualization, automated refresh, and alerting.
    Use this tool to generate dashboards for warehouse tracking, SPC (Statistical Process Control), cost analysis, or plant KPIs.

    Required Parameters:
    - name (str): Dashboard name or identifier. Common options:
        * "warehouse_operations" - Warehouse and inventory tracking dashboard
        * "op_12_spc_dashboard" - SPC control charts for operation 12
        * "Line B4 Cost Dashboard" - Cost analysis for Line B4
        * Custom names for other dashboards
    - data_sources (list of str): Data sources to include. Options:
        * "warehouse_location_data" - Real-time inventory locations
        * "pallet_movement_analytics" - Material flow tracking
        * "quality_spc_data" - Statistical process control data
        * "process_measurements" - Manufacturing process metrics
        * "Line_B4_costs" - Cost data for Line B4
        * "Line_B4_efficiency" - Efficiency metrics for Line B4
    - visuals (list of str): Visualizations to include. Options:
        * "inventory_location_map" - Interactive warehouse map
        * "pallet_movement_analytics" - Pallet movement flow charts
        * "rfid_tracking_status" - RFID tag monitoring
        * "x_bar_control_chart" - X-bar control charts (SPC)
        * "process_capability_analysis" - Cpk/Ppk trends
        * "abnormal_variation_alerts" - Quality alerts
        * "cost_breakdown_pie" - Cost distribution
        * "efficiency_trend_line" - Efficiency trends
        * "downtime_pareto" - Downtime analysis

    Optional Parameters:
    - dashboard_type (str): Dashboard category. Enum options:
        * "warehouse_operations" - Inventory and logistics dashboards
        * "spc_charts" - Quality control/SPC dashboards
        * "cost_analysis" - Financial/cost dashboards
        * "plant_kpis" - Plant-level KPI dashboards
    - process_id (str): Process identifier for SPC dashboards (e.g., "Op-12", "Op-45").
    - part_number (str): Part number for warehouse tracking (e.g., "A9925").
    - include_movement_analytics (bool): Whether to include material movement analytics.
    - chart_types (list of str): Specific chart types for SPC dashboards (e.g., ["x_bar_control_chart", "process_capability_analysis"]).
    - operation (str): Operation name or code for SPC dashboards (e.g., "Op-45").
    - line_id (str): Line identifier for cost dashboards (e.g., "Line_B4").
    - name (str): Used for cost analysis dashboard template lookup.
    - scope (str): If set to "plant", returns plant KPI dashboard.

    Returns:
    - For warehouse dashboards: location tracking, pallet movement, RFID status, and inventory analytics.
    - For SPC dashboards: control charts, process capability, alerts, and data quality issues.
    - For cost dashboards: cost breakdown, efficiency trends, downtime analysis, and insights.
    - For plant KPI dashboards: plant-wide performance metrics.
    - Common fields:
        * dashboard_url (str): URL to the PowerBI dashboard (if available)
        * dashboard_id (str): Unique dashboard identifier
        * report_generated (bool): Whether the dashboard was generated successfully
        * last_refresh (str): Last data refresh timestamp (ISO format)
        * embedded_view (bool): Whether an embedded view is available
        * charts (list): List of chart configurations and data
        * alerts (dict): Alerts for SPC dashboards
        * data_quality_issues (dict): Data quality issues for SPC dashboards
        * insights (list): Key insights for cost dashboards

    Example usage:
    - To generate a warehouse dashboard for part "A9925":
        name="warehouse_operations", data_sources=["warehouse_location_data"], visuals=["inventory_location_map"], dashboard_type="warehouse_operations", part_number="A9925"
    - To generate an SPC dashboard for Op-12:
        name="op_12_spc_dashboard", data_sources=["quality_spc_data"], visuals=["x_bar_control_chart"], dashboard_type="spc_charts", operation="Op-12"
    - To generate a cost dashboard for Line B4:
        name="Line B4 Cost Dashboard", data_sources=["Line_B4_costs"], visuals=["cost_breakdown_pie"], dashboard_type="cost_analysis", line_id="Line_B4"

    The tool will automatically select the correct dashboard template and return the configuration and data for embedding or further analysis.
