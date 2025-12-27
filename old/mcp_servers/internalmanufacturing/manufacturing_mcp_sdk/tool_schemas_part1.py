"""
Tool schema definitions for Manufacturing MCP Server - Part 1
"""

import mcp.types as types

def get_part1_tool_schemas() -> list[types.Tool]:
    """Return all tool schema definitions."""
    return [
        # Part 1 Tools
        types.Tool(
            name="get_mes_production_data",
            description="""Retrieve real-time and historical production, quality, and efficiency data from the Manufacturing Execution System (MES) for any production line, cell, or equipment.

This tool enables a manufacturing agent to:
• Get OEE (Overall Equipment Effectiveness) and its components (availability, performance, quality) for any line, cell, or plant-wide
• Analyze production rates, schedule adherence, completion percentages, and shift summaries
• Retrieve loss breakdowns (six big losses, downtime events, changeover times, minor stops)
• Access quality metrics (SPC status, process capability, FPY, OTIF)
• Drill down to station/equipment-level performance, cycle time, takt time, line balance, and operator loading
• Run specialized analyses: OEE, cycle time, shift summary, capacity check, constraint/bottleneck analysis, utilization, production variance, labor planning, and scheduling
• Compare multiple lines or equipment, or get plant-level KPIs
• Forecast product-specific consumption and identify projected shortages
• Update production order priorities or retrieve sync status with SAP/Middleware
• Retrieve labor plan and workforce gap analysis for a specific date

Example usages:
• Get OEE and downtime for "LINE-04" for the current shift: line_id="LINE-04", timeframe="current_shift", metrics=["oee", "downtime_events"]
• Compare OEE and product mix for "LINE-02,LINE-04": line_id="LINE-02,LINE-04", timeframe="current", metrics=["oee", "production_rate"]
• Get labor plan for a specific date: data_type="labor_plan", date="2025-06-04"
• Run constraint analysis for product family "A": analysis_type="constraint", product_family="A"
• Get cycle time analysis for "STATION-05" on "ASSEMBLY-LINE-01": analysis_type="cycle_time", equipment_id="STATION-05", line_id="ASSEMBLY-LINE-01"
• Update production order priority: action="update_priority", order_number="SO-445821", new_priority="expedite\"""",
            inputSchema={
                "type": "object",
                "properties": {
                    "line_id": {
                        "type": "string", 
                        "description": "Identifier for the production line, cell, or 'ALL' for plant-wide. Examples: 'LINE-01', 'CELL-07', 'ALL'"
                    },
                    "timeframe": {
                        "type": "string", 
                        "description": "Time period for analysis", 
                        "enum": ["current", "current_shift", "last_week", "last_30_days", "current_month", "yesterday", "shift_2", "current_day", "next_24_hours"],
                        "default": "current"
                    },
                    "metrics": {
                        "type": "array", 
                        "items": {"type": "string", "enum": ["oee", "availability", "performance", "quality", "six_big_losses", "downtime_events", "changeover_times", "minor_stops", "production_rate", "schedule_adherence", "completion_percentage", "spc_status", "process_capability", "fpy", "otif", "cycle_time", "takt_time", "line_balance", "operator_loading", "station_performance", "batch_completion"]}, 
                        "description": "List of metrics to retrieve. Options: oee, availability, performance, quality, six_big_losses, downtime_events, changeover_times, minor_stops, production_rate, schedule_adherence, completion_percentage, spc_status, process_capability, fpy, otif, cycle_time, takt_time, line_balance, operator_loading, station_performance, batch_completion"
                    },
                    "equipment_id": {
                        "type": "string", 
                        "description": "Specific equipment or station within a line/cell. Examples: 'STATION-05', 'ROBOT-001', 'COMP-A-CLASS', 'FANUC-ROBOTS'"
                    },
                    "analysis_type": {
                        "type": "string", 
                        "description": "Type of specialized analysis to perform",
                        "enum": ["oee", "cycle_time", "shift_summary", "capacity_check", "constraint", "utilization", "production_variance", "capacity", "scheduling", "labor", "dbr"]
                    },
                    "product_family": {
                        "type": "string", 
                        "description": "Product family for constraint/bottleneck analysis. Examples: 'A', 'B', 'C'"
                    },
                    "date": {
                        "type": "string", 
                        "description": "Date for labor planning or historical queries (format: 'YYYY-MM-DD')"
                    },
                    "data_type": {
                        "type": "string", 
                        "description": "Data scenario",
                        "enum": ["labor_plan", "variance", "capacity", "scheduling"]
                    },
                    "methodology": {
                        "type": "string", 
                        "description": "Analysis methodology",
                        "enum": ["theory_of_constraints", "DBR"]
                    },
                    "product_id": {"type": "string", "description": "For product-specific forecasts"},
                    "action": {"type": "string", "description": "For actions like 'update_priority'"},
                    "order_number": {"type": "string", "description": "Order number for priority updates"},
                    "new_priority": {"type": "string", "description": "New priority for order (e.g., 'expedite')"},
                    "shift": {"type": "string", "description": "For shift-specific queries"},
                    "station_id": {"type": "string", "description": "For station-level analysis"},
                    "include_sync_status": {"type": "boolean", "description": "For SAP/Middleware sync status"},
                    "check_missing_orders": {"type": "boolean", "description": "For SAP/Middleware sync status"},
                    "equipment_type": {"type": "string", "description": "For filtering by equipment type (e.g., 'robots')"},
                    "quantity_requested": {"type": "integer", "description": "Quantity requested"},
                    "product": {"type": "string", "description": "Product identifier"},
                    "include_certifications": {"type": "boolean", "description": "Include certification data"},
                    "analysis": {"type": "string", "description": "Analysis parameter"}
                },
                "required": []
            }
        ),
        types.Tool(
            name="manage_sap_production",
            description="""Integrate with SAP ERP to manage and analyze production, inventory, order, and maintenance operations for manufacturing.

This tool enables a manufacturing agent to perform a wide range of SAP-connected operations, including:
• Checking material requirements and availability for production or sales orders
• Verifying preventive maintenance (PM) kit parts staging for equipment
• Retrieving and updating production or sales order status, including cycle time, schedule adherence, and expedite analysis
• Performing cost, variance, and root cause analyses for production, inventory, and logistics
• Scheduling and rescheduling production, changeovers, and shipments
• Managing inventory, tool life, calibration, and procurement blocks
• Running spares, TMS (transportation), and DDMRP/forecasting analyses

Typical usage examples:
• Check material requirements for a production order: action="get_material_requirements", order_id="ORD-45678"
• Verify PM kit parts for equipment: action="check_parts", equipment="GA90VSD-03", pm_kit="PM-KIT-GA90"
• Get order status with customer filter: action="get_order_status", customer_filter="top_5_revenue"
• Run cost analysis for a specific equipment and period: action="cost_analysis", equipment_id="CNC-BAY-2", period="current_week", order_id="ORD-12345", analysis_type="cost"
• Analyze rush order performance: action="analyze_order_performance", order_type="rush"
• Reschedule changeover for a line: action="reschedule_changeover", line_id="LINE-04", new_time="2025-06-06T07:00:00Z"
• Get forecast accuracy for a customer and period: action="get_forecast_accuracy", customer="ABC Corp", period="6-month\"""",
            inputSchema={
                "type": "object",
                "properties": {
                    "action": {
                        "type": "string", 
                        "description": "The SAP operation to perform (REQUIRED)",
                        "enum": [
                            "get_material_requirements", "check_parts", "get_order_status", "update_order", 
                            "get_material_master", "get_orders", "get_production_order", "cost_analysis", 
                            "analyze_variance", "variance_analysis", "material_planning", "check_inventory", 
                            "inventory_check", "production_report", "schedule", "get_production_schedule", 
                            "reschedule_changeover", "reschedule_orders", "check_tool_life", 
                            "check_calibration_records", "tms_optimization", "get_cost_analysis", 
                            "order_management", "evaluate_rush_order", "validate_material_move", 
                            "check_partial_shipment", "check_procurement_block", "check_atp_ctp", 
                            "get_customer_impact", "update_planning_parameters", "get_forecast_accuracy", 
                            "expedite_orders", "get_material_pricing", "get_orders_overview", "get_status", 
                            "update_schedule", "check_middleware_status", "get_inventory_data", 
                            "check_rush_orders", "analyze_order_performance"
                        ]
                    },
                    "order_id": {
                        "type": "string", 
                        "description": "Production or sales order number (e.g., 'ORD-45678', '991002', 'Job-9945', '843322')"
                    },
                    "equipment": {
                        "type": "string", 
                        "description": "Equipment ID for PM kit or maintenance (e.g., 'GA90VSD-03')"
                    },
                    "pm_kit": {
                        "type": "string", 
                        "description": "Preventive maintenance kit identifier (e.g., 'PM-KIT-GA90')"
                    },
                    "line_id": {
                        "type": "string", 
                        "description": "Manufacturing line or cell identifier (e.g., 'LINE-05', 'CELL-A')"
                    },
                    "equipment_id": {
                        "type": "string", 
                        "description": "Equipment identifier (e.g., 'CNC-BAY-2')"
                    },
                    "period": {
                        "type": "string", 
                        "description": "Time period for analysis (e.g., 'Q2-2025', 'current_month', 'May', '2025-05', 'monthly', 'this_week', '2025-06-01 to 2025-06-16')"
                    },
                    "analysis_type": {
                        "type": "string", 
                        "description": "Type of analysis",
                        "enum": ["variance", "weibull", "expedite", "cost", "material", "inventory", "orders", "scheduling", "tool_life", "calibration", "tms", "otif_misses", "root_cause"]
                    },
                    "breakdown": {"type": "string", "description": "Breakdown analysis type (e.g., 'root_cause')"},
                    "analysis": {"type": "string", "description": "Alternative analysis parameter (e.g., 'weibull')"},
                    "equipment_class": {"type": "string", "description": "Equipment class for spares/optimization"},
                    "shipments": {"type": "integer", "description": "Number of shipments for TMS analysis"},
                    "customer_filter": {"type": "string", "description": "Filter for customer tier (e.g., 'top_5_revenue')"},
                    "include_cycle_time": {"type": "boolean", "description": "Include cycle time in order status"},
                    "material_id": {"type": "string", "description": "Material code for material-related actions (e.g., 'MAT-12345', 'SKU-88934', 'RM-SS316L')"},
                    "date": {"type": "string", "description": "Date or week for order queries (e.g., '2025-06-Week1')"},
                    "order": {"type": "string", "description": "Order identifier"},
                    "timeframe": {"type": "string", "description": "Timeframe for schedule queries (e.g., 'today')"},
                    "include_constraints": {"type": "boolean", "description": "Include constraints"},
                    "include_variance": {"type": "boolean", "description": "Include variance in cost analysis"},
                    "cost_type": {"type": "string", "description": "Cost analysis type (e.g., 'actual_vs_standard')"},
                    "new_time": {"type": "string", "description": "New scheduled time for changeover"},
                    "order_type": {"type": "string", "description": "Order type for management/analysis", "enum": ["rush"]},
                    "order_number": {"type": "string", "description": "Order number for status/cost analysis"},
                    "customer": {"type": "string", "description": "Customer name for impact/forecast"},
                    "apply_ddmrp": {"type": "boolean", "description": "Apply DDMRP buffer update"},
                    "material": {"type": "string", "description": "Material identifier"},
                    "quantity": {"type": "integer", "description": "Quantity for material or rush order"},
                    "deadline": {"type": "string", "description": "Deadline for rush order"},
                    "product": {"type": "string", "description": "Product code for rush order evaluation"},
                    "update_type": {"type": "string", "description": "Type of planning parameter update (e.g., 'safety_stock')"},
                    "week": {"type": "string", "description": "Week for order queries (e.g., 'current')"},
                    "shift": {"type": "string", "description": "Shift identifier for shift summary (e.g., 'Shift 2')"},
                    "reason": {"type": "string", "description": "Reason for rescheduling (e.g., 'demand_spike')"},
                    "from_location": {"type": "string", "description": "Source location for material move"},
                    "to_location": {"type": "string", "description": "Destination location for material move"},
                    "sku": {"type": "string", "description": "SKU for ATP/CTP check"},
                    "quantity_requested": {"type": "integer", "description": "Quantity requested for ATP/CTP or shipment"},
                    "total_quantity": {"type": "integer", "description": "Total quantity for partial shipment"},
                    "expedite_days": {"type": "integer", "description": "Number of days to expedite"},
                    "analyze_expedite": {"type": "boolean", "description": "Analyze expedite feasibility"},
                    "include_schedule": {"type": "boolean", "description": "Include schedule in order status"},
                    "job": {"type": "string", "description": "Job identifier"},
                    "system": {"type": "string", "description": "System identifier"},
                    "optimization_goal": {"type": "string", "description": "Optimization goal"},
                    "check_future_supply": {"type": "boolean", "description": "Check future supply"},
                    "check_allocation": {"type": "boolean", "description": "Check allocation"},
                    "source": {"type": "string", "description": "Source identifier"},
                    "metrics": {"type": "array", "items": {"type": "string"}, "description": "Metrics list"},
                    "include_risks": {"type": "boolean", "description": "Include risk data"},
                    "include_stock": {"type": "boolean", "description": "Include stock data"},
                    "include_root_cause": {"type": "boolean", "description": "Include root cause analysis"},
                    "status": {"type": "string", "description": "Status"},
                    "include_sync_status": {"type": "boolean", "description": "Include sync status"},
                    "check_missing_orders": {"type": "boolean", "description": "Check missing orders"},
                    "monitoring_system": {"type": "string", "description": "Monitoring system"},
                    "compliance_standard": {"type": "string", "description": "Compliance standard"},
                    "metric": {"type": "string", "description": "Metric identifier"}
                },
                "required": ["action"]
            }
        ),
        types.Tool(
            name="get_sap_material_master",
            description="""Retrieve detailed SAP material master data for a specific material code.

This tool provides manufacturing agents with all relevant information about a material in the SAP ERP system, including:
• Material description and classification (e.g., Raw Material, Finished Good, Semi-Finished Good, Packaging, Consumable)
• Stock status (if requested): stock_on_hand, available, dispatch_ready, free_stock
• Dispatch status (e.g., "Ready for Dispatch", "On Hold", "Dispatched", "Pending ASN")
• ASN (Advance Shipping Notice) number and ASN status (e.g., "Generated", "Pending", "Not Required")
• Shipping details: customer purchase order, planned ship date, and carrier information

Typical use cases:
• Check if a material is available and ready for dispatch before scheduling production or shipment
• Retrieve ASN and shipping details for outbound logistics planning
• Validate material type and description for BOM or procurement processes
• Integrate with warehouse or dispatch operations to confirm material readiness

Example: get_sap_material_master(material_id="Item-AL092", include_stock=True)""",
            inputSchema={
                "type": "object",
                "properties": {
                    "material_id": {
                        "type": "string", 
                        "description": "The SAP material code to look up (e.g., 'Item-AL092', 'MAT-12345'). Must be a valid code in the SAP system."
                    },
                    "include_stock": {
                        "type": "boolean", 
                        "description": "If true, include detailed stock status fields in the response. Set to false to omit stock details.", 
                        "default": True
                    }
                },
                "required": ["material_id"]
            }
        ),
        types.Tool(
            name="analyze_quality_data",
            description="""Analyze and report on manufacturing quality data, process capability, compliance, supplier quality, and related metrics.

This tool enables comprehensive quality analysis across manufacturing operations, including defect root cause analysis, process capability studies (Cpk/Ppk), supplier quality assessment, compliance verification, Statistical Process Control (SPC), and quality improvement planning. The tool supports a wide range of quality scenarios from real-time quality alerts to comprehensive audits.

Core capabilities include:
• **Defect Analysis**: Root cause analysis, Pareto charts, defect trending, First Time Right (FTR) analysis
• **Process Capability**: Cp/Cpk/Ppk studies, Six Sigma analysis, control effectiveness evaluation
• **Compliance Management**: ISO9001, IATF16949, RoHS, environmental compliance verification
• **Supplier Quality**: DPPM analysis, supplier risk assessment, performance evaluation
• **SPC Monitoring**: Control charts, capability studies, real-time process monitoring
• **Quality Holds**: NCR tracking, MRB disposition, lot release management
• **Corrective Actions**: 8D methodology, CAR tracking, improvement plan monitoring
• **Customer Quality**: OTIF analysis, customer satisfaction correlation, complaint analysis
• **Audit Support**: Calibration status, documentation compliance, audit readiness

The tool integrates with quality management systems, laboratory information systems, and enterprise quality databases to provide comprehensive quality intelligence for manufacturing operations.

Examples:
- Defect analysis: analysis_type="defect_analysis", product_id="PN-874", date_range="last_30_days"
- Compliance check: analysis_type="compliance", standard="ISO9001"
- Supplier quality: analysis_type="supplier_quality", supplier_id="SUP-A-001", period="Q2-2025"
- Process capability: analysis_type="process_capability", product_id="Widget-X", operation="Op-12"
- SPC analysis: analysis_type="spc_analysis", product_id="SKU-123", part_number="PART-456"
""",
            inputSchema={
                "type": "object",
                "properties": {
                    "analysis_type": {
                        "type": "string", 
                        "description": "The type of quality analysis to perform (REQUIRED)",
                        "enum": [
                            "defects", "defect_analysis", "compliance", "supplier_quality", "spc", "spc_analysis",
                            "capability_study", "process_capability", "six_sigma", "quality_hold_analysis", "pareto",
                            "improvement_plan", "root_cause", "recovery_actions", "otif_performance", "calibration_status",
                            "lot_tracking", "traceability", "quality_hold_status", "lab_availability", "line_performance",
                            "ncr_status", "ncr_tracking", "corrective_action", "part_trace", "customer_satisfaction",
                            "historical", "dashboard_summary", "safety_quality_stop", "ftr", "reject_rate",
                            "comprehensive", "ppm_trend", "control_effectiveness", "otif_recovery", "aql_sampling",
                            "cost_of_quality", "real_time_alert", "environmental_compliance"
                        ]
                    },
                    "product_id": {
                        "type": "string", 
                        "description": "Product identifier for product-level analyses (e.g., 'Widget-X', 'PN-874', 'SKU-123', 'B0012', 'PRODUCT-X'). Required for most product-level analyses."
                    },
                    "sku": {
                        "type": "string", 
                        "description": "Alternative SKU identifier for product-level analyses when product_id is not available"
                    },
                    "line_id": {
                        "type": "string", 
                        "description": "Production line or cell identifier (e.g., 'LINE-04', 'LINE-06', 'CELL-03', 'LINE-03') for line-specific quality analysis"
                    },
                    "period": {
                        "type": "string", 
                        "description": "Time period for analysis",
                        "enum": ["last_7_days", "last_30_days", "current_month", "last_month", "Q2-2025", "Q2_2025", "YTD", "last_3_months", "MTD"]
                    },
                    "date_range": {
                        "type": "string", 
                        "description": "Alternative to 'period' for specifying analysis window",
                        "enum": ["last_7_days", "last_30_days", "current_month", "last_month", "Q2_2025", "current"]
                    },
                    "metrics": {
                        "type": "array", 
                        "items": {"type": "string"}, 
                        "description": "List of quality metrics to include in the analysis",
                        "enum": ["defect_rate", "ppm", "cpk", "ppk", "fpy", "control_limits", "ftr", "customer_complaints"]
                    },
                    "standard": {
                        "type": "string", 
                        "description": "Compliance or quality standard to check against",
                        "enum": ["ISO9001", "ISO14001", "IATF16949", "RoHS", "ISO_IEC_17025", "AWS D17.1", "six_sigma_3_4_ppm", "ISO 2859-1"]
                    },
                    "lot_number": {
                        "type": "string", 
                        "description": "Lot number for lot-level quality analysis, hold analysis, or traceability (e.g., 'LOT-2024-001')"
                    },
                    "part_number": {
                        "type": "string", 
                        "description": "Part number for part-level SPC analysis or defect analysis (e.g., 'PART-456', 'PN-123')"
                    },
                    "operation": {
                        "type": "string", 
                        "description": "Operation identifier for operation-level capability or defect analysis (e.g., 'Op-12', 'Op-45')"
                    },
                    "supplier_id": {
                        "type": "string", 
                        "description": "Supplier identifier for supplier quality analysis (e.g., 'SUP-A-001', 'SUPPLIER-123')"
                    },
                    "risk_standard": {
                        "type": "string", 
                        "description": "Risk assessment standard for supplier evaluation",
                        "enum": ["ISO_28000"]
                    },
                    "car_number": {
                        "type": "string", 
                        "description": "Corrective Action Request (CAR) number for 8D methodology tracking"
                    },
                    "customer": {
                        "type": "string", 
                        "description": "Customer identifier for customer satisfaction analysis and quality correlation"
                    },
                    "cell_id": {
                        "type": "string", 
                        "description": "Manufacturing cell identifier for cell-level quality analysis"
                    },
                    "process_id": {
                        "type": "string", 
                        "description": "Process identifier for process-level SPC and capability analysis"
                    },
                    "query": {
                        "type": "string", 
                        "description": "Search query for generic SPC queries or quality data searches"
                    },
                    "action": {
                        "type": "string", 
                        "description": "Specific action to perform (e.g., lot release, quality hold, emergency stop)"
                    },
                    "current_performance": {
                        "type": "number", 
                        "description": "Current performance metric value for OTIF recovery planning (e.g., 85.5)"
                    },
                    "target_metric": {
                        "type": "number", 
                        "description": "Target metric value for capability studies or performance analysis"
                    },
                    "target_value": {
                        "type": "number", 
                        "description": "Target value for process control or capability analysis"
                    },
                    "target": {
                        "type": "number", 
                        "description": "Alternative target specification for quality metrics"
                    },
                    "dimension": {
                        "type": "string", 
                        "description": "Dimension parameter for dimensional analysis or measurement studies"
                    },
                    "ppap_level": {
                        "type": "integer", 
                        "description": "Production Part Approval Process (PPAP) level for automotive quality (1-5)"
                    },
                    "include_root_cause": {
                        "type": "boolean", 
                        "description": "Include root cause analysis in the quality assessment results"
                    },
                    "include_top_defects": {
                        "type": "boolean", 
                        "description": "Include top defects analysis in part-level or product-level analysis"
                    },
                    "include_8d_status": {
                        "type": "boolean", 
                        "description": "Include 8D problem-solving methodology status in corrective action analysis"
                    },
                    "include_data_quality_check": {
                        "type": "boolean", 
                        "description": "Include data quality verification in the analysis results"
                    },
                    "line": {
                        "type": "string", 
                        "description": "Line identifier for line performance or reject rate analysis"
                    },
                    "location": {
                        "type": "string", 
                        "description": "Physical location for site-specific quality analysis"
                    },
                    "metric": {
                        "type": "string", 
                        "description": "Specific metric identifier for focused quality analysis"
                    },
                    "timeframe": {
                        "type": "string", 
                        "description": "Timeframe specification for dashboard summary (e.g., 'mtd', 'ytd')"
                    },
                    "control_plan": {
                        "type": "string", 
                        "description": "Control plan identifier for process control effectiveness analysis"
                    },
                    "correlate_with": {
                        "type": "string", 
                        "description": "Parameter to correlate quality data with (e.g., environmental conditions, operator shifts)"
                    },
                    "shift_issues": {
                        "type": "string", 
                        "description": "Shift-specific quality issues for shift-based analysis"
                    },
                    "root_causes": {
                        "type": "string", 
                        "description": "Known root causes for validation or historical analysis"
                    },
                    "data_source": {
                        "type": "string", 
                        "description": "Data source specification for multi-system quality analysis"
                    }
                },
                "required": ["analysis_type"]
            }
        ),
        types.Tool(
            name="execute_maximo_maintenance",
            description="""Execute maintenance operations and retrieve maintenance data from IBM Maximo CMMS.

This tool allows a manufacturing agent to manage and analyze maintenance activities for plant equipment, including work order creation, preventive maintenance (PM) scheduling, reliability and failure analysis, spare parts checks, and compliance tasks.

Supports operations such as:
• PM schedule queries and deferral analysis
• Work order creation for corrective/preventive maintenance
• Reliability metrics (MTBF, MTTR, availability) analysis
• Failure mode analysis and FMEA checks
• LOTO status verification and spare parts availability
• Equipment status monitoring and maintenance history

Examples:
- Create corrective work order: action="create_work_order", equipment_id="GA90VSD-03", maintenance_type="corrective", priority="high"
- Get PM schedule: action="get_pm_schedule", equipment_ids=["GA22VSD-02", "KAESER-67"]
- Check reliability metrics: action="get_reliability_metrics", equipment_id="RECOIL-LINE-02", analysis_type="reliability"
- Perform Weibull analysis: action="weibull_analysis", equipment_class="A-class-compressors"
""",
            inputSchema={
                "type": "object",
                "properties": {
                    "action": {
                        "type": "string", 
                        "description": "The maintenance operation to perform",
                        "enum": [
                            "query_pm", "query_history", "create_work_order", "get_reliability_metrics",
                            "get_failure_analysis", "check_fmea_requirements", "evaluate_pm_deferral",
                            "check_loto_status", "check_edi_validation", "weibull_analysis",
                            "create_rfid_repair", "get_maintenance_schedule", "get_maintenance_status",
                            "check_parts_availability", "get_pm_schedule", "get_equipment_status",
                            "reliability_analysis", "fmea_analysis", "analyze_deferral", "check_loto"
                        ]
                    },
                    "equipment_id": {"type": "string", "description": "Equipment identifier (e.g., GA90VSD-03, MOTOR-1823, PACK-LINE-01)"},
                    "equipment": {"type": "string", "description": "Alternative equipment name or code"},
                    "maintenance_type": {
                        "type": "string", 
                        "description": "Type of maintenance",
                        "enum": ["preventive", "corrective", "predictive", "firmware_update"]
                    },
                    "priority": {
                        "type": "string", 
                        "description": "Work order priority",
                        "enum": ["urgent", "high", "medium", "low"]
                    },
                    "equipment_class": {"type": "string", "description": "Equipment class or group (e.g., A-class-compressors, A, B, C)"},
                    "analysis_type": {
                        "type": "string", 
                        "description": "Type of analysis",
                        "enum": ["reliability", "pareto", "mtbf_mttr", "rcm2", "weibull", "fmea"]
                    },
                    "availability_target": {"type": "number", "description": "Target availability percentage (e.g., 95.0)"},
                    "equipment_type": {"type": "string", "description": "Equipment category (e.g., compressor, rfid_tag, motor, asset_hierarchy)"},
                    "location": {"type": "string", "description": "Physical location of the equipment"},
                    "ticket_number": {"type": "string", "description": "Ticket or reference number for RFID or other work orders"},
                    "issue": {"type": "string", "description": "Issue description for FMEA (e.g., noise)"},
                    "pm_type": {"type": "string", "description": "PM service level (1000_hour, PM-A, PM-B)"},
                    "include_pm_schedule": {"type": "boolean", "description": "Include next PM in maintenance status"},
                    "include_work_orders": {"type": "boolean", "description": "Include open work orders in maintenance status"},
                    "work_order": {"type": "string", "description": "Work order number for parts availability check"},
                    "equipment_ids": {"type": "array", "items": {"type": "string"}, "description": "List of equipment IDs for PM schedule queries"},
                    "history_type": {"type": "string", "description": "Filter type for maintenance history (e.g., bearing_replacement)"},
                    "metric_type": {"type": "string", "description": "Specific metric type (e.g., mtbf_mttr)"},
                    "period": {"type": "string", "description": "Time period for analysis (e.g., last_year, last_6_months)"},
                    "include_trend": {"type": "boolean", "description": "Include trend analysis in results"},
                    "shipment_type": {"type": "string", "description": "Shipment type for EDI validation"},
                    "alert_reference": {"type": "string", "description": "Reference to alert/incident for work order creation"},
                    "include_availability": {"type": "boolean", "description": "Include availability data for equipment status"},
                    "include_hours_remaining": {"type": "boolean", "description": "Include remaining hours until next maintenance"},
                    "include_reliability_metrics": {"type": "boolean", "description": "Include comprehensive reliability metrics"},
                    "time_period": {"type": "string", "description": "Alternative time period specification"},
                    "trigger_condition": {"type": "string", "description": "Condition that triggered predictive maintenance"},
                    "description": {"type": "string", "description": "Additional description for work order creation"}
                },
                "required": ["action"]
            }
        ),
        types.Tool(
            name="generate_analytics_reports",
            description="""Generate comprehensive analytics and operational reports for manufacturing performance, business intelligence, and compliance across all production lines and systems.

This tool creates detailed reports across multiple manufacturing domains including:
• Production analytics: OEE, cycle times, downtime analysis, production variance, capacity utilization
• Quality analytics: defect rates, SPC trends, customer complaints, supplier quality, PPAP status
• Supply chain analytics: inventory turnover, supplier performance, procurement analytics, material shortages
• Maintenance analytics: equipment reliability, PM compliance, MTTR/MTBF trends, maintenance costs
• Financial analytics: operations costing, variance analysis, activity-based costing, profitability analysis
• Compliance and audit reports: EHS metrics, regulatory compliance, internal audit findings
• TOC analysis: constraint identification, throughput optimization, bottleneck analysis
• Energy management: consumption analysis, peak demand, efficiency metrics, cost optimization

Report types include executive dashboards, detailed operational reports, compliance documentation, and specialized analytics for specific processes or equipment. Supports multiple output formats (PDF, Excel, PowerBI), automated scheduling, and integration with enterprise systems.

Examples:
- OEE report: report_type="oee_analysis", line_id="LINE-03", period="last_30_days"
- Quality summary: report_type="quality_analytics", analysis_type="defect_analysis", include_variance=True
- Maintenance metrics: report_type="maintenance_analytics", equipment_type="CNC", include_recommendations=True
- Supply chain analysis: report_type="supplier_performance", metrics=["quality", "delivery", "cost"]
""",
            inputSchema={
                "type": "object",
                "properties": {
                    "report_type": {
                        "type": "string", 
                        "description": "Type of analytics report to generate",
                        "enum": [
                            "oee_analysis", "quality_analytics", "maintenance_analytics", "supplier_performance",
                            "inventory_analysis", "production_variance", "cost_analysis", "compliance_report",
                            "toc_analysis", "energy_analysis", "scor_metrics", "executive_dashboard",
                            "procurement_analytics", "equipment_utilization", "downtime_analysis",
                            "throughput_optimization", "capacity_planning", "performance_dashboard"
                        ]
                    },
                    "period": {
                        "type": "string", 
                        "description": "Reporting period",
                        "default": "current_month",
                        "enum": ["current_month", "last_30_days", "quarter", "year_to_date", "custom"]
                    },
                    "focus_areas": {
                        "type": "array", 
                        "items": {"type": "string"}, 
                        "description": "Specific focus areas to emphasize in the report",
                        "enum": ["quality", "efficiency", "cost", "safety", "compliance", "throughput"]
                    },
                    "constraint": {"type": "string", "description": "TOC constraint to analyze (e.g., bottleneck equipment, resource limitation)"},
                    "product_family": {"type": "string", "description": "Product family for focused analysis (e.g., automotive, electronics)"},
                    "analysis_type": {
                        "type": "string", 
                        "description": "Specific analysis methodology",
                        "enum": ["defect_analysis", "trend_analysis", "variance_analysis", "root_cause", "comparative"]
                    },
                    "line_id": {"type": "string", "description": "Production line identifier (e.g., LINE-03, ASSEMBLY-01)"},
                    "analysis_period": {"type": "string", "description": "Alternative period specification"},
                    "order": {"type": "string", "description": "Work order or production order for detailed analysis"},
                    "include_scor_metrics": {"type": "boolean", "description": "Include SCOR (Supply Chain Operations Reference) model metrics"},
                    "expect_mock_response": {"type": "boolean", "description": "For testing - return mock data"},
                    "dashboard_config": {"type": "object", "description": "Configuration for dashboard-style reports"},
                    "building": {"type": "string", "description": "Building or facility identifier for site-specific reports"},
                    "metrics": {
                        "type": "array", 
                        "items": {"type": "string"}, 
                        "description": "Specific KPIs and metrics to include",
                        "enum": ["oee", "quality", "delivery", "cost", "safety", "energy", "throughput"]
                    },
                    "parameters": {"type": "object", "description": "Additional report-specific parameters"},
                    "rfq_id": {"type": "string", "description": "Request for Quote identifier for procurement analytics"},
                    "equipment_id": {"type": "string", "description": "Equipment identifier for equipment-specific reports"},
                    "include_recommendations": {"type": "boolean", "description": "Include AI-generated improvement recommendations"},
                    "customer": {"type": "string", "description": "Customer identifier for customer-specific analytics"},
                    "data_source": {"type": "string", "description": "Primary data source (e.g., MES, ERP, SCADA)"},
                    "edi_transmission": {"type": "boolean", "description": "Include EDI transmission status in supply chain reports"},
                    "equipment_type": {"type": "string", "description": "Equipment category (e.g., CNC, Assembly, Packaging)"},
                    "filter": {"type": "string", "description": "Additional filter criteria"},
                    "line": {"type": "string", "description": "Alternative line identifier"},
                    "format": {
                        "type": "string", 
                        "description": "Output format for the report",
                        "enum": ["pdf", "excel", "powerbi", "json", "csv"]
                    },
                    "material_type": {"type": "string", "description": "Material category for material-focused analysis"},
                    "operation": {"type": "string", "description": "Specific operation or process step"},
                    "part_number": {"type": "string", "description": "Part number for part-specific analysis"},
                    "process_id": {"type": "string", "description": "Process identifier"},
                    "sku": {"type": "string", "description": "Stock Keeping Unit for product-specific reports"},
                    "standard": {"type": "string", "description": "Compliance standard (e.g., ISO 9001, TS 16949)"},
                    "template_category": {"type": "string", "description": "Report template category"},
                    "timeframe": {"type": "string", "description": "Alternative timeframe specification"},
                    "include_ddmrp": {"type": "boolean", "description": "Include Demand Driven Material Requirements Planning analysis"},
                    "include_action_items": {"type": "boolean", "description": "Include recommended action items and next steps"},
                    "include_variance": {"type": "boolean", "description": "Include variance analysis against targets/budgets"},
                    "top_n": {"type": "integer", "description": "Show top N items (e.g., top 10 defects, top 5 suppliers)"},
                    "include_gaps": {"type": "boolean", "description": "Include performance gap analysis"},
                    "include_abnormal_variations": {"type": "boolean", "description": "Include detection of abnormal process variations"},
                    "deadline": {"type": "string", "description": "Report deadline for delivery tracking"},
                    "include_audit_readiness": {"type": "boolean", "description": "Include audit readiness assessment"},
                    "include_performance_metrics": {"type": "boolean", "description": "Include detailed performance KPIs"},
                    "optimization_target": {"type": "string", "description": "Optimization focus (e.g., cost_reduction, quality_improvement)"},
                    "visualizations": {
                        "type": "array", 
                        "items": {"type": "string"}, 
                        "description": "Chart types to include",
                        "enum": ["charts", "graphs", "heatmaps", "dashboards"]
                    },
                    "kpi_threshold": {"type": "object", "description": "KPI threshold values for red/yellow/green indicators"}
                },
                "required": ["report_type"]
            }
        ),
        types.Tool(
            name="search_sharepoint_knowledge",
            description="""Search and retrieve manufacturing knowledge, documentation, and compliance records from SharePoint repositories.

This tool enables a manufacturing agent to locate and access a wide range of documents and knowledge resources required for safe, compliant, and efficient operations. It supports targeted searches for specific procedures, standards, and best practices, as well as broad queries for general knowledge.

Typical use cases include:
• Safety protocols: BBS checklists, LOTO procedures, incident response, emergency procedures
• Quality procedures: ISO 9001 corrective action plans, audit checklists, quality standards  
• Maintenance documentation: calibration requirements, preventive maintenance guides, equipment manuals
• Training materials: onboarding guides, operator instructions, work instructions
• Regulatory compliance: RoHS, EPA, OSHA, RICE NESHAP documents, compliance certificates
• Process documentation: SOPs, standardized work, SMED implementation guides

Examples:
- "BBS behavior based safety forklift pedestrian" - Find behavior-based safety checklists
- "Assembly Station 5 standardized work SMED" - Locate standardized work and SMED guides
- "OSHA 1910.178 PIT certification requirements" - Get forklift certification procedures
- "ISO 9001 internal audit checklist" - Find quality audit documentation
- "material transfer procedures warehouse" - Locate material handling SOPs
""",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string", 
                        "description": "Search terms, keywords, or phrases describing the information or document needed. Can be specific document title, compliance requirement, process name, or general topic."
                    },
                    "limit": {
                        "type": "integer", 
                        "description": "Maximum number of documents to return. If not specified, all relevant documents are returned."
                    },
                    "topic": {
                        "type": "string", 
                        "description": "Document topic category to filter results",
                        "enum": ["safety", "quality", "maintenance", "training", "compliance"]
                    },
                    "doc_type": {
                        "type": "string", 
                        "description": "Type of document to filter results",
                        "enum": ["procedure", "guideline", "standard", "checklist", "CAP"]
                    },
                    "document_type": {
                        "type": "string", 
                        "description": "Alternative document type specification",
                        "enum": ["procedure", "guideline", "standard", "checklist", "CAP"]
                    }
                },
                "required": ["query"]
            }
        ),
        types.Tool(
            name="send_notifications",
            description="""Send notifications and alerts to individuals or groups through supported communication channels for manufacturing operations.

This tool enables a manufacturing agent to:
• Notify teams or individuals about quality alerts (e.g., Cpk/SPC threshold violations)
• Escalate safety incidents and urgent EHS events
• Communicate production delays, schedule changes, or critical maintenance issues
• Broadcast general announcements or targeted alerts to specific roles

Examples:
- Quality alert: channel="teams", recipients=["quality_head@company.com"], priority="high", subject="Cpk Below Threshold for Part B0012"
- Safety incident: channel="sms", recipients=["+15551234567"], priority="critical", subject="Safety Incident: Chemical Spill"
- Production delay: channel="email", recipients=["ops_manager@company.com"], priority="medium", subject="LINE-03 Delay Notification"
""",
            inputSchema={
                "type": "object",
                "properties": {
                    "channel": {
                        "type": "string", 
                        "description": "Communication channel to use for notification",
                        "enum": ["teams", "email", "sms", "all"]
                    },
                    "recipients": {
                        "type": "array", 
                        "items": {"type": "string"}, 
                        "description": "List of recipient email addresses, usernames, or phone numbers"
                    },
                    "priority": {
                        "type": "string", 
                        "description": "Urgency level of the notification",
                        "enum": ["low", "medium", "high", "critical"]
                    },
                    "subject": {
                        "type": "string", 
                        "description": "Subject or title of the notification (e.g., 'Cpk Below Threshold for Part B0012', 'Production Delay on LINE-03')"
                    },
                    "message": {
                        "type": "string", 
                        "description": "Detailed content of the notification, including relevant context, instructions, or escalation steps"
                    }
                },
                "required": ["channel", "recipients", "priority", "subject", "message"]
            }
        ),
        types.Tool(
            name="analyze_spc_trends",
            description="""Analyze Statistical Process Control (SPC) trends, process capability, and compliance for manufacturing processes and products.

This tool enables a manufacturing agent to:
• Retrieve real-time and historical SPC metrics for a specific process, operation, or product
• Monitor control charts (X-bar, R, etc.) and detect abnormal process variations or shifts
• Analyze process capability indices (Cp, Cpk) and their trends over time
• Correlate SPC violations with defect spikes or quality issues
• Check QMS compliance for specific lots or batches, including approval and audit trail requirements

Examples:
- Monitor Cpk trend: process_id="Part-7745", characteristic="3.250±0.005", time_period="current_month"
- Check defect correlation: process_id="SKN-2007-OP45", analysis_type="defect_correlation", time_period="Q2_2025"
- Verify lot compliance: lot_number="RJ-9923", compliance_check=True
""",
            inputSchema={
                "type": "object",
                "properties": {
                    "process_id": {
                        "type": "string", 
                        "description": "Identifier for the process, operation, or step to analyze (e.g., Part-7745, Op-12, PROC-001, SKN-2007-OP45)"
                    },
                    "product_id": {"type": "string", "description": "Product identifier related to the process (e.g., SKU-123, PROD-001)"},
                    "characteristic": {"type": "string", "description": "Critical dimension or specification to analyze (e.g., 3.250±0.005)"},
                    "time_period": {
                        "type": "string", 
                        "description": "Timeframe for analysis",
                        "enum": ["current_month", "last_7_days", "last_30_days", "Q2_2025"]
                    },
                    "part_number": {"type": "string", "description": "Alternate product or part identifier (e.g., PN-3287)"},
                    "operation": {"type": "string", "description": "Specific operation within the process (e.g., Op20, Op-12)"},
                    "lot_number": {"type": "string", "description": "Lot or batch number for compliance or capability checks (e.g., RJ-9923, B5547)"},
                    "analysis_type": {
                        "type": "string", 
                        "description": "Type of SPC analysis to perform",
                        "enum": ["cpk_trend", "defect_correlation", "control_chart"]
                    },
                    "compliance_check": {"type": "boolean", "description": "Set to True to trigger QMS compliance verification for a lot or batch"},
                    "include_abnormal_variations": {"type": "boolean", "description": "If True, include detection and reporting of abnormal process shifts or trends"},
                    "date_range": {"type": "string", "description": "Alternative to time_period for specifying a custom date range (e.g., 2025-05-01 to 2025-05-31)"},
                    "include_control_violations": {"type": "boolean", "description": "If True, include details of control limit violations"},
                    "include_trend_analysis": {"type": "boolean", "description": "If True, provide detailed trend analysis of process metrics"}
                },
                "required": ["process_id"]
            }
        ),
        types.Tool(
            name="analyze_qms_quality",
            description="""Analyze and retrieve Quality Management System (QMS) data, including quality documentation, test results, and compliance status for manufactured products.

This tool enables a manufacturing agent to:
• Retrieve Certificates of Analysis (CoA) for specific products and batches
• Access laboratory test results for a product over a defined period
• Check regulatory and internal compliance status for a product
• Obtain results of quality audits performed on a product

Examples:
- Get CoA: product_id="SKU-123", analysis_type="certificate_of_analysis", date_range="last_7_days"
- Check test results: product_id="SKU-456", analysis_type="test_results", date_range="current_month", metrics=["purity", "dimensions"]
- Verify compliance: product_id="SKU-789", analysis_type="compliance_status", date_range="last_30_days"
""",
            inputSchema={
                "type": "object",
                "properties": {
                    "product_id": {
                        "type": "string", 
                        "description": "Unique identifier for the product to analyze (e.g., SKU-123, SKU-456)"
                    },
                    "analysis_type": {
                        "type": "string", 
                        "description": "Type of QMS analysis to perform",
                        "default": "certificate_of_analysis",
                        "enum": ["certificate_of_analysis", "quality_audit", "compliance_status", "test_results"]
                    },
                    "date_range": {
                        "type": "string", 
                        "description": "Time period for the analysis",
                        "default": "last_7_days",
                        "enum": ["last_7_days", "last_30_days", "current_month"]
                    },
                    "metrics": {
                        "type": "array", 
                        "items": {"type": "string"}, 
                        "description": "Specific quality metrics to include in the analysis (e.g., [\"moisture_content\", \"purity\", \"dimensions\"])"
                    }
                },
                "required": ["product_id"]
            }
        ),
        types.Tool(
            name="generate_powerbi_dashboard",
            description="""Generate interactive Power BI dashboards and visualizations for manufacturing analytics, KPI monitoring, and business intelligence reporting.

This tool creates comprehensive Power BI dashboards that integrate data from multiple manufacturing systems (MES, ERP, SCADA, WMS, QMS) to provide real-time and historical insights. Supports both standard templates and custom dashboard configurations based on specific operational requirements.

Dashboard types include:
• Executive dashboards: High-level KPIs, OEE summaries, financial metrics, compliance status
• Operations dashboards: Real-time production status, line performance, quality metrics, equipment status
• Quality dashboards: SPC charts, defect analysis, supplier quality, customer complaints, audit results
• Maintenance dashboards: Equipment health, PM compliance, work order status, reliability metrics
• Supply chain dashboards: Inventory levels, supplier performance, delivery tracking, cost analysis
• Energy management: Consumption monitoring, demand analytics, efficiency tracking, sustainability metrics
• Safety dashboards: Incident tracking, compliance metrics, training status, environmental monitoring

Features include automated data refresh, drill-down capabilities, mobile optimization, role-based access, and integration with Teams for collaborative analysis. Supports various chart types, KPI cards, maps, and custom visuals.

Examples:
- Executive summary: dashboard_type="executive", scope="plant_level", data_sources=["mes", "erp", "qms"]
- Line performance: dashboard_type="operations", line_id="LINE-03", include_movement_analytics=True
- Quality monitoring: dashboard_type="quality", process_id="ASSEMBLY", chart_types=["spc", "pareto"]
""",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string", 
                        "description": "Dashboard name or title (e.g., 'Production Overview', 'Quality Metrics Q2 2025')"
                    },
                    "data_sources": {
                        "type": "array", 
                        "items": {"type": "string"}, 
                        "description": "Data sources to include",
                        "enum": ["mes", "erp", "scada", "wms", "qms", "azure_iot", "maximo", "powerbi_templates"]
                    },
                    "visuals": {
                        "type": "array", 
                        "items": {"type": "string"}, 
                        "description": "Visual components to include",
                        "enum": ["kpi_cards", "charts", "tables", "maps", "gauges", "slicers"]
                    },
                    "dashboard_type": {
                        "type": "string", 
                        "description": "Type of dashboard to create",
                        "enum": [
                            "executive", "operations", "quality", "maintenance", "supply_chain", 
                            "energy", "safety", "financial", "custom"
                        ]
                    },
                    "scope": {
                        "type": "string", 
                        "description": "Organizational scope of the dashboard",
                        "enum": ["plant_level", "line_level", "department", "equipment", "process"]
                    },
                    "line_id": {
                        "type": "string", 
                        "description": "Production line identifier for line-specific dashboards (e.g., LINE-03, ASSEMBLY-01)"
                    },
                    "process_id": {
                        "type": "string", 
                        "description": "Process identifier for process-specific analytics (e.g., ASSEMBLY, PACKAGING)"
                    },
                    "operation": {
                        "type": "string", 
                        "description": "Specific operation within a process (e.g., welding, testing, painting)"
                    },
                    "part_number": {
                        "type": "string", 
                        "description": "Part number for product-specific dashboards"
                    },
                    "include_movement_analytics": {
                        "type": "boolean", 
                        "description": "Include material movement and flow analytics in the dashboard"
                    },
                    "chart_types": {
                        "type": "array", 
                        "items": {"type": "string"}, 
                        "description": "Specific chart types to include",
                        "enum": [
                            "line_charts", "bar_charts", "pie_charts", "scatter_plots", "heatmaps", 
                            "spc", "pareto", "trend_analysis", "waterfall", "funnel"
                        ]
                    }
                },
                "required": []
            }
        ),
        types.Tool(
            name="analyze_mttr_mtbf",
            description="""Analyze Mean Time To Repair (MTTR) and Mean Time Between Failures (MTBF) reliability metrics for manufacturing equipment to support maintenance planning and asset management.

This tool calculates and analyzes key reliability metrics that are essential for maintenance optimization, spare parts planning, and equipment lifecycle management. Provides historical trends, benchmarking against industry standards, and predictive insights for maintenance planning.

Key metrics analyzed:
• MTTR (Mean Time To Repair): Average time required to repair failed equipment
• MTBF (Mean Time Between Failures): Average time between equipment failures
• MTBR (Mean Time Between Repairs): Time between repair events
• Availability: Percentage of time equipment is operational
• Reliability trends: Failure rate patterns over time
• Maintenance efficiency: Repair time optimization opportunities

Analysis includes failure mode analysis, root cause trends, maintenance cost impact, and recommendations for preventive maintenance scheduling. Supports comparison across equipment types, identification of chronic reliability issues, and optimization of maintenance strategies.

Use cases:
• Maintenance planning: Optimize PM schedules based on reliability data
• Spare parts management: Forecast parts demand based on failure patterns
• Capital planning: Identify equipment requiring replacement or upgrade
• Benchmarking: Compare equipment performance against industry standards

Examples:
- Equipment analysis: equipment_id="CNC-MILL-05", period="last_90_days", analysis_type="comprehensive"
- Fleet comparison: equipment="compressors", time_period="year_to_date", analysis_type="fleet_analysis"
- Trend analysis: equipment_id="PUMP-A12", period="last_12_months", analysis_type="trend_analysis"
""",
            inputSchema={
                "type": "object",
                "properties": {
                    "equipment_id": {
                        "type": "string", 
                        "description": "Unique identifier for the specific equipment to analyze (e.g., CNC-MILL-05, PUMP-A12, MOTOR-1823)"
                    },
                    "period": {
                        "type": "string", 
                        "description": "Time period for the reliability analysis",
                        "default": "last_30_days",
                        "enum": [
                            "last_30_days", "last_90_days", "last_6_months", "last_12_months", 
                            "year_to_date", "custom"
                        ]
                    },
                    "time_period": {
                        "type": "string", 
                        "description": "Alternative time period specification for backwards compatibility"
                    },
                    "equipment": {
                        "type": "string", 
                        "description": "Equipment type or category for fleet analysis (e.g., 'compressors', 'pumps', 'cnc_machines')"
                    },
                    "analysis_type": {
                        "type": "string", 
                        "description": "Type of reliability analysis to perform",
                        "enum": [
                            "comprehensive", "trend_analysis", "fleet_analysis", "benchmarking", 
                            "failure_mode_analysis", "maintenance_optimization"
                        ]
                    }
                },
                "required": ["equipment_id"]
            }
        ),
        types.Tool(
            name="send_teams_notification",
            description="""Send targeted notifications and alerts through Microsoft Teams for manufacturing operations, quality issues, safety incidents, and maintenance events.

This tool enables real-time communication and escalation within manufacturing teams through Microsoft Teams integration. Supports various notification types including automated alerts, manual messages, incident escalations, and routine updates. 

Notification categories:
• Quality alerts: SPC violations, defect escalations, customer complaints, supplier quality issues
• Safety notifications: Incident reports, near-miss alerts, emergency procedures, training reminders
• Production alerts: Line stoppages, schedule changes, material shortages, equipment breakdowns
• Maintenance notifications: Work order assignments, PM reminders, equipment failures, parts requests
• Escalation workflows: Management notifications, cross-functional alerts, customer notifications

Features include adaptive messaging, automatic escalation based on severity, integration with incident management systems, and support for both individual and group notifications. Messages can include rich content, attachments, and action buttons for immediate response.

Examples:
- Quality alert: message="Cpk below threshold for Part B0012", priority="high", notification_type="quality_alert"
- Safety incident: message="Equipment malfunction on CNC-005", priority="critical", incident_id="2025-0123"
- Maintenance request: message="PM due for MOTOR-1823", work_order_id="WO-45678", priority="medium"
- Equipment vibration: message="High vibration detected", equipment_id="PUMP-A12", vibration_level="high"
""",
            inputSchema={
                "type": "object",
                "properties": {
                    "message": {
                        "type": "string", 
                        "description": "Core message content to send. Should be clear, actionable, and include relevant context."
                    },
                    "channel": {
                        "type": "string", 
                        "description": "Target Teams channel",
                        "enum": ["production", "quality", "maintenance", "safety", "management", "engineering"]
                    },
                    "recipients": {
                        "type": "array", 
                        "items": {"type": "string"}, 
                        "description": "List of individual recipients (usernames, email addresses, or @mentions)"
                    },
                    "priority": {
                        "type": "string", 
                        "description": "Message urgency level",
                        "enum": ["low", "medium", "high", "critical", "urgent"]
                    },
                    "notification_type": {
                        "type": "string", 
                        "description": "Category of notification for routing and formatting",
                        "enum": [
                            "quality_alert", "safety_incident", "production_alert", "maintenance_notification",
                            "schedule_change", "equipment_alert", "supply_chain_alert", "compliance_notification",
                            "training_reminder", "escalation", "general_announcement"
                        ]
                    },
                    "incident_id": {
                        "type": "string", 
                        "description": "Related incident identifier for tracking and follow-up (e.g., 2025-0123, EHS-2025-049)"
                    },
                    "message_type": {
                        "type": "string", 
                        "description": "Formatting and urgency level",
                        "enum": ["alert", "notification", "update", "reminder"]
                    },
                    "work_order_id": {
                        "type": "string", 
                        "description": "Related work order for maintenance notifications (e.g., WO-45678)"
                    },
                    "employee_id": {
                        "type": "string", 
                        "description": "Employee identifier for personnel-specific notifications"
                    },
                    "equipment_id": {
                        "type": "string", 
                        "description": "Equipment identifier for asset-related alerts (e.g., CNC-005, PUMP-A12, MOTOR-1823)"
                    },
                    "vibration_level": {
                        "type": "string", 
                        "description": "Equipment vibration status for condition monitoring alerts",
                        "enum": ["normal", "elevated", "high", "critical"]
                    },
                    "incident_count": {
                        "type": "integer", 
                        "description": "Number of related incidents for escalation context"
                    },
                    "incidents": {
                        "type": "array", 
                        "items": {"type": "string"}, 
                        "description": "List of incident IDs for summary notifications"
                    },
                    "escalation_reason": {
                        "type": "string", 
                        "description": "Reason for escalation (e.g., 'repeated_failures', 'safety_risk', 'customer_impact')"
                    }
                },
                "required": ["message"]
            }
        ),
    ]
