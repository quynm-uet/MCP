# get_mes_production_data

Retrieve real-time and historical production, quality, and efficiency data from the Manufacturing Execution System (MES) for any production line, cell, or equipment.

    This tool enables a manufacturing agent to:
      - Get OEE (Overall Equipment Effectiveness) and its components (availability, performance, quality) for any line, cell, or plant-wide.
      - Analyze production rates, schedule adherence, completion percentages, and shift summaries.
      - Retrieve loss breakdowns (six big losses, downtime events, changeover times, minor stops).
      - Access quality metrics (SPC status, process capability, FPY, OTIF).
      - Drill down to station/equipment-level performance, cycle time, takt time, line balance, and operator loading.
      - Run specialized analyses: OEE, cycle time, shift summary, capacity check, constraint/bottleneck analysis, utilization, production variance, labor planning, and scheduling.
      - Compare multiple lines or equipment, or get plant-level KPIs.
      - Forecast product-specific consumption and identify projected shortages.
      - Update production order priorities or retrieve sync status with SAP/Middleware.
      - Retrieve labor plan and workforce gap analysis for a specific date.

    Parameters:
      - line_id (str, REQUIRED for most queries): Identifier for the production line, cell, or "ALL" for plant-wide. Examples: "LINE-01", "CELL-07", "ALL".
      - timeframe (str, REQUIRED): Time period for analysis. Enum: "current", "current_shift", "last_week", "last_30_days", "current_month", "yesterday", "shift_2", "current_day", "next_24_hours", or a custom date.
      - metrics (List[str], REQUIRED for most queries): List of metrics to retrieve. Options include:
          * "oee", "availability", "performance", "quality"
          * "six_big_losses", "downtime_events", "changeover_times", "minor_stops"
          * "production_rate", "schedule_adherence", "completion_percentage"
          * "spc_status", "process_capability", "fpy", "otif"
          * "cycle_time", "takt_time", "line_balance", "operator_loading"
          * "station_performance", "batch_completion"
      - equipment_id (str, optional): Specific equipment or station within a line/cell. Examples: "STATION-05", "ROBOT-001", "COMP-A-CLASS", "FANUC-ROBOTS".
      - analysis_type (str, optional): Type of specialized analysis to perform. Enum:
          * "oee", "cycle_time", "shift_summary", "capacity_check", "constraint", "utilization", "production_variance", "capacity", "scheduling", "labor", "dbr"
      - product_family (str, optional): Product family for constraint/bottleneck analysis. Examples: "A", "B", "C".
      - date (str, optional): Date for labor planning or historical queries (format: "YYYY-MM-DD").
      - data_type (str, optional): Data scenario. Enum: "labor_plan", "variance", "capacity", "scheduling".
      - methodology (str, optional): Analysis methodology. Enum: "theory_of_constraints", "DBR".
      - Additional parameters:
          * product_id (str): For product-specific forecasts.
          * action (str): For actions like "update_priority".
          * order_number (str), new_priority (str): For order priority updates.
          * shift (str): For shift-specific queries.
          * station_id (str): For station-level analysis.
          * include_sync_status (bool), check_missing_orders (bool): For SAP/Middleware sync status.
          * equipment_type (str): For filtering by equipment type (e.g., "robots").
          * Any other scenario-specific parameter.

    Example usages:
      - Get OEE and downtime for "LINE-04" for the current shift:
          line_id="LINE-04", timeframe="current_shift", metrics=["oee", "downtime_events"]
      - Compare OEE and product mix for "LINE-02,LINE-04":
          line_id="LINE-02,LINE-04", timeframe="current", metrics=["oee", "production_rate"]
      - Get labor plan for a specific date:
          data_type="labor_plan", date="2025-06-04"
      - Run constraint analysis for product family "A":
          analysis_type="constraint", product_family="A"
      - Get cycle time analysis for "STATION-05" on "ASSEMBLY-LINE-01":
          analysis_type="cycle_time", equipment_id="STATION-05", line_id="ASSEMBLY-LINE-01"
      - Update production order priority:
          action="update_priority", order_number="SO-445821", new_priority="expedite"

    Returns:
      - Dictionary with requested production, quality, efficiency, or analysis data, or error/status information if the request is invalid.
