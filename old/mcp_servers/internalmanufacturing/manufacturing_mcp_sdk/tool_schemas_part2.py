"""
Tool schema definitions for Manufacturing MCP Server - Part 2
"""

import mcp.types as types

def get_part2_tool_schemas() -> list[types.Tool]:
    """Return Part 2 tool schema definitions."""
    return [
        # Part 2 Tools
        types.Tool(
            name="get_azure_iot_analytics",
            description="""Retrieve analytics and monitoring data from Azure IoT sensors and devices in a manufacturing environment.

This tool enables agents to access real-time and historical analytics for a wide range of manufacturing use cases, including predictive maintenance, environmental monitoring, vibration and temperature analysis, energy management, equipment monitoring, reliability assessment, incident verification, pallet tracking, and system diagnostics. The function automatically routes the request based on the provided parameters and returns the most relevant analytics or monitoring data.

How to use:
• For predictive maintenance: set analysis_type="predictive_maintenance", provide equipment_id, and set include_sensors=True
• For environmental monitoring: set analysis_type="environmental" and provide device (e.g., "Chemical Storage Area A")
• For vibration analysis: set analysis_type="vibration" and provide equipment_id or device
• For energy management: set analysis_type="energy", device="BLDG-05", and sensor="energy"
• For equipment monitoring: set analysis_type="equipment_monitoring", provide equipment_id, and set include_sensors=True
• For reliability: set analysis_type="reliability" and provide equipment_type, equipment_class, and equipment_id as needed
• For incident verification: set analysis_type="incident_verification" and provide equipment_id
• For pallet tracking: set analysis_type="pallet_tracking"
• For system diagnostics: set analysis_type="system_diagnostics" and provide system

Example calls:
• get_azure_iot_analytics(analysis_type="energy", device="BLDG-05", sensor="energy")
• get_azure_iot_analytics(analysis_type="predictive_maintenance", equipment_id="STATION-4", include_sensors=True)
• get_azure_iot_analytics(analysis_type="system_diagnostics", system="HVAC")""",
            inputSchema={
                "type": "object",
                "properties": {
                    "analysis_type": {
                        "type": "string", 
                        "description": "The type of analysis to perform (REQUIRED)",
                        "enum": [
                            "predictive_maintenance", "environmental", "vibration", "temperature", 
                            "energy", "equipment_monitoring", "reliability", "incident_verification", 
                            "pallet_tracking", "system_diagnostics"
                        ]
                    },
                    "device": {
                        "type": "string", 
                        "description": "The device identifier (e.g., 'BLDG-05', 'TANK-A2', 'MOTOR-1823', 'Chemical Storage Area A')"
                    },
                    "sensor": {
                        "type": "string", 
                        "description": "The sensor type",
                        "enum": ["energy", "vibration", "temperature", "pallet_movement"]
                    },
                    "equipment_id": {
                        "type": "string", 
                        "description": "The equipment identifier for equipment or SCADA queries (e.g., 'KAESER-GA75', 'STATION-4', 'DOCK-03')"
                    },
                    "include_sensors": {
                        "type": "boolean", 
                        "description": "Set to true to include detailed sensor data in the response (required for some equipment_monitoring and predictive_maintenance queries)"
                    },
                    "timeframe": {
                        "type": "string", 
                        "description": "The time period for analysis (e.g., 'last_24h', '7d', '2024-06-01T00:00:00Z/2024-06-07T23:59:59Z')"
                    },
                    "analysis": {"type": "string", "description": "Alternative analysis parameter for backwards compatibility"},
                    "system": {
                        "type": "string", 
                        "description": "The system name for system diagnostics (e.g., 'HVAC')"
                    },
                    "equipment_type": {
                        "type": "string", 
                        "description": "Used for reliability analysis (e.g., 'compressor')"
                    },
                    "equipment_class": {
                        "type": "string", 
                        "description": "Used for reliability analysis (e.g., 'A', 'A-class-compressors')"
                    },
                    "include_recommendations": {"type": "boolean", "description": "Include recommendations in response"},
                    "days": {"type": "integer", "description": "Number of days for analysis (e.g., 60 for reliability analysis)"},
                    "metrics": {"type": "array", "items": {"type": "string"}, "description": "Metrics to analyze"},
                    "threshold": {"type": "number", "description": "Threshold value for analysis"},
                    "enms_compliance": {"type": "boolean", "description": "ENMS compliance check"},
                    "include_recent_alerts": {"type": "boolean", "description": "Include recent alerts in response"}
                },
                "required": []
            }
        ),
        types.Tool(
            name="query_wms_inventory",
            description="""Query and analyze inventory and warehouse data from the Warehouse Management System (WMS).

This tool provides comprehensive inventory visibility, stock level monitoring, pallet and bin location management, traceability verification, tooling and job-related inventory checks, and warehouse operations analytics. Supports all major inventory categories (raw materials, finished goods, work-in-progress, tooling), and enables advanced queries such as demand forecasting, inventory turnover, material holds, and movement tracking.

Typical use cases include:
• Locating inventory by SKU, material, or material_id in a specific warehouse, zone, rack, or bin
• Checking current stock levels, available-to-promise (ATP), and reserved/consignment inventory
• Verifying traceability for compliance (e.g., heat numbers, expiry dates, GS1 barcodes)
• Analyzing inventory by ABC/XYZ classification, turnover rate, or stock aging
• Tracking pallet movements, RFID status, and resolving RFID/manual location issues
• Tooling and fixture availability checks for production jobs
• Material hold and quality status checks, including alternative material options

Examples:
- Locate inventory: sku="SKU-9982", analysis_type="inventory_levels"
- Check stock: material="A36 steel", action="get_stock_levels", include_forecasts=True
- Find location: material_id="Item-AL092", item_type="finished_goods", location="Zone-C"
- Tool availability: action="check_tool_availability", bom_id="BOM-T-9945"
""",
            inputSchema={
                "type": "object",
                "properties": {
                    "sku": {"type": "string", "description": "Stock Keeping Unit identifier (e.g., SKU-9982, SKU-001)"},
                    "material": {"type": "string", "description": "Material name (e.g., A36 steel, aluminum_sheet)"},
                    "material_id": {"type": "string", "description": "Unique material or product identifier (e.g., SAP code, Item-AL092, FG-9823)"},
                    "action": {
                        "type": "string", 
                        "description": "WMS operation to perform",
                        "enum": ["get_stock_levels", "locate_inventory", "check_availability", "get_inventory_analysis", "get_inventory_balance", "check_tool_availability", "check_material_holds"]
                    },
                    "location_type": {
                        "type": "string", 
                        "description": "Type of storage location",
                        "enum": ["warehouse", "raw_material_store", "finished_goods", "zone", "rack", "bin"]
                    },
                    "analysis_type": {
                        "type": "string", 
                        "description": "Type of analysis to perform",
                        "enum": ["inventory_levels", "stock_aging", "turnover_rate", "abc_xyz", "material_holds"]
                    },
                    "item_type": {
                        "type": "string", 
                        "description": "Inventory category",
                        "enum": ["raw_materials", "finished_goods", "work_in_progress", "tooling", "part_location"]
                    },
                    "pallet_id": {"type": "string", "description": "Pallet identifier for tracking or movement queries (e.g., LP-445789)"},
                    "job": {"type": "string", "description": "Job or work order number for tooling/material requests (e.g., JOB-8834)"},
                    "locate_method": {
                        "type": "string", 
                        "description": "Method used to locate items",
                        "enum": ["rfid", "barcode", "manual"]
                    },
                    "rfid_issue": {"type": "boolean", "description": "Set to True to flag RFID-related tracking issues"},
                    "location": {"type": "string", "description": "Storage location identifier (e.g., Zone-C, WH1, W3-B12-S4, Rack-B4)"},
                    "include_stock": {"type": "boolean", "description": "If True, include current stock level information"},
                    "include_forecasts": {"type": "boolean", "description": "If True, include demand forecasting data"},
                    "check_traceability": {"type": "boolean", "description": "If True, verify material traceability (e.g., heat numbers, expiry, GS1)"},
                    "bom_id": {"type": "string", "description": "Bill of Materials ID for tool/fixture availability"},
                    "material_type": {"type": "string", "description": "Used for analysis_type queries (e.g., raw_materials)"},
                    "time_range": {"type": "object", "description": "For inventory balance queries, e.g., {\"start\": \"YYYY-MM-DD\", \"end\": \"YYYY-MM-DD\"}"},
                    "skus": {"type": "array", "items": {"type": "string"}, "description": "List of SKUs for multi-SKU queries"},
                    "include_turnover": {"type": "boolean", "description": "Include turnover rate in multi-SKU queries"},
                    "orders": {"type": "array", "items": {"type": "string"}, "description": "List of order numbers for material hold checks"},
                    "include_alternatives": {"type": "boolean", "description": "Include alternative material options for holds"},
                    "include_reserved": {"type": "boolean", "description": "Include reserved stock in location inventory"},
                    "include_movements": {"type": "boolean", "description": "Include recent pallet movements"},
                    "include_movement_data": {"type": "boolean", "description": "Include movement analytics for part locations"},
                    "movement_period": {"type": "string", "description": "Period for movement data"},
                    "period": {"type": "string", "description": "Time period for analysis"},
                    "type": {"type": "string", "description": "General type parameter"}
                },
                "required": []
            }
        ),
        types.Tool(
            name="manage_ehs_compliance",
            description="""Manage Environmental Health & Safety (EHS) compliance, reporting, and regulatory operations for manufacturing facilities.

This tool supports a wide range of EHS and compliance workflows, including:
• Incident reporting (safety, environmental, behavioral, near-miss, first aid, recordable, SIF_potential)
• Root cause analysis (RCA) assignment and tracking
• Safety and environmental audit management (OSHA, EPA, ISO, internal)
• Certification and training compliance (e.g., PIT, LOTO, J-STD-001, confined space)
• Environmental monitoring (air, water, VOC, emissions, waste)
• Behavior-based safety (BBS) and corrective action plans
• HR escalation for disciplinary action
• Notification and alerting for compliance, incidents, and schedule changes

Examples:
- Report near-miss: action="create_incident", type="near_miss", location="DOCK-02"
- Assign RCA: action="assign_action", incident_id="2025-0342", assignee="J.Smith"
- Check PIT certifications: action="check_pit_certifications", standard="OSHA_1910_178"
- Environmental monitoring: action="environmental_monitoring", standard="EPA_regulations", area="production_floor"
- Escalate to HR: action="escalate_hr", incident_id="EHS-2025-049", employee_id="EMP-10234"
""",
            inputSchema={
                "type": "object",
                "properties": {
                    "action": {
                        "type": "string", 
                        "description": "The EHS operation to perform",
                        "enum": [
                            "create_incident", "assign_action", "get_compliance_status", "get_environmental_data",
                            "review_compliance", "check_pit_certifications", "check_certifications", "training_compliance",
                            "get_safety_metrics", "report_near_miss", "audit", "environmental_monitoring",
                            "safety_procedures", "loto_compliance", "send_alert", "send_notification",
                            "get_shift_safety", "get_incident_summary", "get_near_miss_data", "get_status",
                            "get_employee_incidents", "check_limits", "get_monthly_metrics", "log_safety_violation",
                            "check_quality_compliance", "query_lockout_status", "verify_chemical_handling",
                            "get_audit_checklist", "escalate_hr", "generate_environmental_report",
                            "schedule_safety_audit", "monitor_water_quality", "manage_osha_log",
                            "track_training_completion", "check_confined_space"
                        ]
                    },
                    "type": {
                        "type": "string", 
                        "description": "Incident type",
                        "enum": ["near_miss", "first_aid", "recordable", "SIF_potential", "behavioral", "environmental", "health", "forklift_incident", "chemical_exposure", "ergonomic_concern", "noise_exposure", "hr_safety_logs"]
                    },
                    "location": {"type": "string", "description": "Physical location or equipment (e.g., DOCK-02, Tank-A2, PAINT-01, Skin Pass Mill, Furnace-2, LINE-03, outfall_002, CNC-005)"},
                    "area": {
                        "type": "string", 
                        "description": "Facility area",
                        "enum": ["production_floor", "warehouse", "maintenance_shop", "paint_shop", "assembly", "all_zones"]
                    },
                    "incident_id": {"type": "string", "description": "Existing incident identifier for updates, RCA, or escalation (e.g., 2025-0342, EHS-2025-049)"},
                    "assignee": {"type": "string", "description": "Person assigned to RCA/action (e.g., J.Smith)"},
                    "incident_type": {
                        "type": "string", 
                        "description": "Environmental or incident type",
                        "enum": ["oil_spill", "chemical_release", "air_emission", "environmental", "trip_and_fall", "forklift_incident", "health", "behavioral", "hr_safety_logs"]
                    },
                    "severity": {
                        "type": "string", 
                        "description": "Incident severity",
                        "enum": ["low", "medium", "high", "critical", "SIF_potential"]
                    },
                    "standard": {
                        "type": "string", 
                        "description": "Regulatory or audit standard",
                        "enum": ["OSHA", "EPA", "ISO_14001", "ISO_45001", "ISO_9001_2015", "OSHA_1910_178", "EPA_Title_V", "EPA_regulations", "ICS-CERT", "J-STD-001"]
                    },
                    "certification_type": {
                        "type": "string", 
                        "description": "Certification to check",
                        "enum": ["forklift", "crane", "LOTO", "confined_space", "J-STD-001"]
                    },
                    "training_type": {
                        "type": "string", 
                        "description": "Training category",
                        "enum": ["BBS", "hazmat", "emergency_response", "J-STD-001", "HAZ-COM"]
                    },
                    "employee_id": {"type": "string", "description": "Employee identifier for certification/training/incident checks (e.g., EMP-10234, E4827)"},
                    "description": {"type": "string", "description": "Incident or action description"},
                    "compliance_type": {
                        "type": "string", 
                        "description": "Type of compliance check",
                        "enum": ["safety", "environmental"]
                    },
                    "chemical_id": {"type": "string", "description": "Chemical identifier for handling/SDS checks"},
                    "include_sds": {"type": "boolean", "description": "Include Safety Data Sheet information"},
                    "include_handling": {"type": "boolean", "description": "Include chemical handling procedures"},
                    "metric_type": {"type": "string", "description": "Type of safety/environmental metric"},
                    "include_lti": {"type": "boolean", "description": "Include Lost Time Incident data"},
                    "audit_type": {
                        "type": "string", 
                        "description": "Type of audit",
                        "enum": ["internal", "external", "cybersecurity", "ergonomic"]
                    },
                    "monitoring_type": {"type": "string", "description": "Environmental monitoring type"},
                    "alert_type": {"type": "string", "description": "Type of alert to send"},
                    "notification_type": {"type": "string", "description": "Type of notification"},
                    "recipients": {"type": "array", "items": {"type": "string"}, "description": "List of notification recipients"},
                    "order_details": {"type": "object", "description": "Order details for notifications"},
                    "update_customer_portal": {"type": "boolean", "description": "Whether to update customer portal"},
                    "shift": {"type": "string", "description": "Work shift for safety data"},
                    "reporting_period": {"type": "string", "description": "Period for reporting"},
                    "zone": {"type": "string", "description": "Facility zone"},
                    "limit": {"type": "integer", "description": "Limit for data queries"},
                    "parameter": {"type": "string", "description": "Environmental parameter (e.g., VOC, pH)"},
                    "month": {"type": "string", "description": "Month for metrics"},
                    "period": {"type": "string", "description": "Time period"},
                    "department": {"type": "string", "description": "Department for training/audit context"},
                    "equipment": {"type": "string", "description": "Equipment identifier"},
                    "violation_type": {"type": "string", "description": "Type of safety violation"},
                    "lockout_type": {"type": "string", "description": "Type of lockout/tagout"},
                    "sop_number": {"type": "string", "description": "Standard Operating Procedure number"},
                    "space_id": {"type": "string", "description": "Confined space identifier"},
                    "report_type": {"type": "string", "description": "Type of report to generate"},
                    "time_period": {"type": "string", "description": "Time period for analysis"},
                    "reason": {"type": "string", "description": "Reason for action"},
                    "log_action": {"type": "string", "description": "OSHA log action"},
                    "year": {"type": "string", "description": "Year for reporting"},
                    "include_ansi_z10": {"type": "boolean", "description": "Include ANSI Z10 compliance"},
                    "include_gaps": {"type": "boolean", "description": "Include compliance gaps"},
                    "expect_mock_response": {"type": "boolean", "description": "For testing purposes"},
                    "date": {"type": "string", "description": "Specific date"},
                    "include_permits": {"type": "boolean", "description": "Include permit information"},
                    "include_rice_neshap": {"type": "boolean", "description": "Include RICE NESHAP compliance"},
                    "message": {"type": "string", "description": "Message content"},
                    "immediate_actions": {"type": "boolean", "description": "Whether immediate actions are required"},
                    "channels": {"type": "array", "items": {"type": "string"}, "description": "Communication channels"},
                    "priority": {"type": "string", "description": "Priority level"},
                    "audit_id": {"type": "string", "description": "Audit identifier"}
                },
                "required": ["action"]
            }
        ),
        types.Tool(
            name="query_scm_suppliers",
            description="""Query and analyze Supply Chain Management (SCM) supplier data, performance metrics, and procurement analytics for manufacturing operations.

This tool provides comprehensive supplier management capabilities including performance monitoring, quality assessment, delivery tracking, cost analysis, and risk evaluation. Supports supplier development initiatives, vendor selection processes, and supply chain optimization through data-driven insights.

Key capabilities:
• Supplier performance: On-time delivery, quality ratings, cost competitiveness, responsiveness
• Quality metrics: Incoming inspection results, supplier certifications, corrective actions, audit scores
• Financial analysis: Payment terms, cost trends, total cost of ownership, pricing negotiations
• Risk assessment: Supplier stability, geographic risks, supply chain disruptions, compliance status
• Procurement analytics: RFQ management, sourcing recommendations, contract performance, spend analysis
• Supplier development: Capability assessments, improvement programs, partnership opportunities

Supports multi-tier supplier analysis, critical item tracking, approved vendor list (AVL) management, and supplier scorecards. Integrates with ERP systems for real-time data and provides alerts for performance issues or supply risks.

Examples:
- Supplier performance: action="get_supplier_performance", supplier_id="SUP-12345", metrics=["quality", "delivery", "cost"]
- Quality assessment: action="quality_analysis", supplier_name="AcmeCorp", include_quality_metrics=True
- Risk evaluation: action="risk_assessment", supplier_tier="tier_1", include_risk_assessment=True
- Procurement analytics: action="procurement_analysis", rfq_id="RFQ-2025-001", analysis_type="cost_comparison"
""",
            inputSchema={
                "type": "object",
                "properties": {
                    "action": {
                        "type": "string", 
                        "description": "SCM operation to perform",
                        "enum": [
                            "get_supplier_performance", "quality_analysis", "delivery_tracking", "cost_analysis",
                            "risk_assessment", "procurement_analysis", "supplier_search", "contract_performance",
                            "spend_analysis", "avl_management", "supplier_scorecard", "sourcing_recommendations"
                        ]
                    },
                    "order_id": {"type": "string", "description": "Purchase order identifier for order-specific analysis"},
                    "period": {
                        "type": "string", 
                        "description": "Analysis period",
                        "enum": ["current_month", "last_3_months", "last_6_months", "year_to_date", "custom"]
                    },
                    "metrics": {
                        "type": "array", 
                        "items": {"type": "string"}, 
                        "description": "Performance metrics to analyze",
                        "enum": ["quality", "delivery", "cost", "responsiveness", "compliance", "innovation"]
                    },
                    "supplier_tier": {
                        "type": "string", 
                        "description": "Supplier classification tier",
                        "enum": ["tier_1", "tier_2", "tier_3", "strategic", "critical", "standard"]
                    },
                    "analysis_type": {
                        "type": "string", 
                        "description": "Type of supply chain analysis",
                        "enum": ["performance_review", "cost_comparison", "risk_analysis", "quality_assessment", "sourcing_optimization"]
                    },
                    "item_type": {
                        "type": "string", 
                        "description": "Material or item category",
                        "enum": ["raw_materials", "components", "MRO", "services", "packaging", "critical_items"]
                    },
                    "criticality": {
                        "type": "string", 
                        "description": "Item criticality level",
                        "enum": ["critical", "important", "standard", "low_impact"]
                    },
                    "supplier_id": {"type": "string", "description": "Unique supplier identifier (e.g., SUP-12345, VENDOR-001)"},
                    "performance_period": {"type": "string", "description": "Performance evaluation timeframe"},
                    "rfq_id": {"type": "string", "description": "Request for Quote identifier (e.g., RFQ-2025-001)"},
                    "material": {"type": "string", "description": "Material name or description"},
                    "material_id": {"type": "string", "description": "Material identifier or SAP code"},
                    "skus": {"type": "array", "items": {"type": "string"}, "description": "List of SKUs for multi-item analysis"},
                    "customer": {"type": "string", "description": "Customer identifier for customer-specific supplier requirements"},
                    "supplier_name": {"type": "string", "description": "Supplier company name (e.g., AcmeCorp, GlobalSupply Inc)"},
                    "include_quality_metrics": {"type": "boolean", "description": "Include detailed quality performance metrics"},
                    "include_performance": {"type": "boolean", "description": "Include comprehensive performance analytics"},
                    "include_risk_assessment": {"type": "boolean", "description": "Include supply chain risk evaluation"}
                },
                "required": []
            }
        ),
        types.Tool(
            name="update_mes_operations",
            description="""Update and manage Manufacturing Execution System (MES) operations including work order management, production scheduling, resource allocation, and operational optimization.

This tool provides comprehensive MES management capabilities for real-time production control and optimization. Enables dynamic adjustments to production schedules, work order priorities, resource assignments, and operational parameters based on changing conditions and requirements.

Key operational functions:
• Work order management: Create, modify, prioritize, and track production orders
• Production scheduling: Optimize schedules, adjust sequences, manage capacity, handle disruptions
• Resource allocation: Assign equipment, personnel, and materials to operations
• Quality control: Manage quality checkpoints, inspection requirements, and compliance tracking
• Performance monitoring: Track KPIs, analyze metrics, identify bottlenecks, optimize throughput
• Issue management: Report and resolve production issues, equipment problems, quality concerns

Supports real-time updates, constraint-based optimization, priority management, and integration with ERP systems for seamless production flow. Includes automated notifications, escalation procedures, and performance analytics.

Examples:
- Schedule update: action="update_schedule", order_id="WO-12345", priority="high", estimated_completion="2025-01-15"
- Resource optimization: action="optimize_resources", line_id="LINE-03", optimization_criteria=["throughput", "efficiency"]
- Issue reporting: action="report_issue", equipment="CNC-005", issue_type="mechanical", severity="high"
- Status update: action="update_status", order="ORDER-789", status="in_progress", scheduled_start="2025-01-10T08:00"
""",
            inputSchema={
                "type": "object",
                "properties": {
                    "action": {
                        "type": "string", 
                        "description": "MES operation to perform",
                        "enum": [
                            "update_schedule", "optimize_resources", "update_status", "prioritize_orders",
                            "assign_resources", "report_issue", "track_progress", "manage_queue",
                            "update_routing", "allocate_materials", "schedule_maintenance", "monitor_performance"
                        ]
                    },
                    "order": {"type": "string", "description": "Work order or production order identifier"},
                    "line_id": {"type": "string", "description": "Production line identifier (e.g., LINE-03, ASSEMBLY-01)"},
                    "operation_sequence": {
                        "type": "array", 
                        "items": {"type": "object"}, 
                        "description": "Sequence of operations with timing and resource requirements"
                    },
                    "priority": {
                        "type": "string", 
                        "description": "Order priority level",
                        "enum": ["low", "medium", "high", "urgent", "expedite"]
                    },
                    "status": {
                        "type": "string", 
                        "description": "Order or operation status",
                        "enum": ["planned", "released", "in_progress", "completed", "on_hold", "cancelled"]
                    },
                    "estimated_completion": {
                        "type": "string", 
                        "description": "Estimated completion date/time (ISO 8601 format: 2025-01-15T14:30:00)"
                    },
                    "scheduled_start": {
                        "type": "string", 
                        "description": "Scheduled start date/time (ISO 8601 format: 2025-01-10T08:00:00)"
                    },
                    "product": {"type": "string", "description": "Product or part number being manufactured"},
                    "order_id": {"type": "string", "description": "Alternative order identifier (e.g., WO-12345, ORDER-789)"},
                    "optimization_criteria": {
                        "type": "array", 
                        "items": {"type": "string"}, 
                        "description": "Optimization objectives",
                        "enum": ["throughput", "efficiency", "cost", "quality", "delivery", "utilization"]
                    },
                    "constraints": {
                        "type": "array", 
                        "items": {"type": "string"}, 
                        "description": "Operational constraints to consider",
                        "enum": ["capacity", "materials", "personnel", "equipment", "tools", "quality_requirements"]
                    },
                    "equipment": {"type": "string", "description": "Equipment identifier for equipment-specific operations (e.g., CNC-005)"},
                    "issue_type": {
                        "type": "string", 
                        "description": "Type of production issue",
                        "enum": ["mechanical", "electrical", "quality", "material_shortage", "personnel", "tooling"]
                    },
                    "severity": {
                        "type": "string", 
                        "description": "Issue severity level",
                        "enum": ["low", "medium", "high", "critical"]
                    },
                    "metric": {"type": "string", "description": "Performance metric to monitor or update"},
                    "period": {"type": "string", "description": "Time period for performance monitoring"}
                },
                "required": ["action"]
            }
        ),
        types.Tool(
            name="calculate_operations_cost",
            description="""Calculate and analyze comprehensive operations costs for manufacturing lines, equipment, and processes to support financial planning and optimization decisions.

This tool provides detailed cost analysis capabilities including activity-based costing, variance analysis, scenario modeling, and cost optimization recommendations. Integrates data from multiple sources to deliver accurate cost insights for strategic and operational decision-making.

Cost analysis capabilities:
• Direct costs: Labor, materials, energy, tooling, maintenance, depreciation
• Indirect costs: Overhead allocation, facility costs, quality costs, setup costs
• Activity-based costing: Cost driver analysis, resource consumption, process optimization
• Variance analysis: Actual vs. budgeted costs, trend analysis, root cause identification
• Scenario modeling: What-if analysis, cost optimization scenarios, investment evaluation
• Total cost of ownership: Equipment lifecycle costs, maintenance planning, replacement analysis

Supports cost benchmarking, profitability analysis, make-vs-buy decisions, and continuous improvement initiatives. Provides automated cost tracking, exception reporting, and management dashboards for real-time cost visibility.

Examples:
- Line cost analysis: line_id="LINE-03", time_period="current_month", include_breakdown=True, analyze_drivers=True
- Equipment costing: equipment_id="CNC-MILL-05", cost_categories=["maintenance", "energy", "depreciation"]
- Scenario analysis: scenario="automation_upgrade", scenario_details="ROI analysis for robotic cell", analysis_type="investment_analysis"
- Downtime impact: line_id="ASSEMBLY-01", downtime_hours=8.5, analysis_type="cost_impact"
""",
            inputSchema={
                "type": "object",
                "properties": {
                    "line_id": {
                        "type": "string", 
                        "description": "Production line identifier for line-specific cost analysis (e.g., LINE-03, ASSEMBLY-01, PACKAGING-02)"
                    },
                    "time_period": {
                        "type": "string", 
                        "description": "Time period for cost calculation",
                        "default": "current_month",
                        "enum": ["current_month", "last_3_months", "quarter", "year_to_date", "custom"]
                    },
                    "cost_elements": {
                        "type": "array", 
                        "items": {"type": "string"}, 
                        "description": "Specific cost components to analyze",
                        "enum": ["labor", "materials", "energy", "maintenance", "tooling", "overhead", "quality", "depreciation"]
                    },
                    "include_breakdown": {
                        "type": "boolean", 
                        "description": "Include detailed cost breakdown by category and time period"
                    },
                    "analyze_drivers": {
                        "type": "boolean", 
                        "description": "Analyze cost drivers and their impact on total costs"
                    },
                    "scenario": {
                        "type": "string", 
                        "description": "Cost scenario to analyze",
                        "enum": ["baseline", "automation_upgrade", "efficiency_improvement", "capacity_expansion", "lean_implementation"]
                    },
                    "analysis_type": {
                        "type": "string", 
                        "description": "Type of cost analysis to perform",
                        "enum": ["standard_costing", "activity_based", "variance_analysis", "investment_analysis", "cost_impact", "benchmarking"]
                    },
                    "equipment_type": {
                        "type": "string", 
                        "description": "Equipment category for equipment-specific cost analysis",
                        "enum": ["cnc", "assembly", "packaging", "material_handling", "quality_inspection"]
                    },
                    "equipment": {"type": "string", "description": "Equipment name or category for cost allocation"},
                    "data_availability": {"type": "string", "description": "Data source availability for cost calculation"},
                    "check_criticality": {"type": "boolean", "description": "Include criticality assessment in cost analysis"},
                    "system_type": {"type": "string", "description": "System type for cost allocation"},
                    "include_firmware": {"type": "boolean", "description": "Include firmware/software costs in analysis"},
                    "data_type": {"type": "string", "description": "Type of data to include in cost calculation"},
                    "equipment_id": {
                        "type": "string", 
                        "description": "Specific equipment identifier for detailed cost analysis (e.g., CNC-MILL-05, ROBOT-ARM-02)"
                    },
                    "include_sensors": {"type": "boolean", "description": "Include sensor and monitoring costs"},
                    "metrics": {
                        "type": "array", 
                        "items": {"type": "string"}, 
                        "description": "Cost metrics to calculate",
                        "enum": ["cost_per_unit", "cost_per_hour", "total_cost", "cost_variance", "cost_trend"]
                    },
                    "cost_categories": {
                        "type": "array", 
                        "items": {"type": "string"}, 
                        "description": "Cost categories to include in analysis",
                        "enum": ["direct", "indirect", "fixed", "variable", "maintenance", "energy", "labor", "materials"]
                    },
                    "downtime_hours": {
                        "type": "number", 
                        "description": "Number of downtime hours for cost impact analysis"
                    },
                    "scenario_details": {
                        "type": "string", 
                        "description": "Detailed description of the cost scenario being analyzed (e.g., 'ROI analysis for robotic cell', 'Impact of 15% efficiency improvement')"
                    }
                },
                "required": ["line_id"]
            }
        ),
        types.Tool(
            name="query_scada_system_data",
            description="""Query SCADA (Supervisory Control and Data Acquisition) system data for real-time equipment monitoring, process control, and industrial automation analytics.

This tool provides comprehensive access to SCADA data including real-time process variables, historical trends, alarm management, and system diagnostics. Supports critical manufacturing operations by enabling monitoring of distributed control systems, PLCs, and industrial equipment across the facility.

SCADA data capabilities:
• Real-time monitoring: Process variables, equipment status, production metrics, environmental conditions
• Historical data: Trend analysis, performance tracking, pattern recognition, baseline establishment
• Alarm management: Active alarms, alarm history, acknowledgment status, escalation tracking
• System diagnostics: Communication status, device health, network connectivity, firmware versions
• Process control: Setpoint monitoring, control loop performance, manual/auto mode status
• Asset management: Equipment runtime, cycle counts, maintenance indicators, performance metrics

Supports integration with MES, ERP, and maintenance systems for comprehensive operational visibility. Includes data validation, quality checks, and secure access controls for critical infrastructure protection.

Examples:
- Equipment monitoring: equipment_id="COMPRESSOR-01", include_sensors=True, include_trends=True
- Process analysis: location="Tank_Farm", parameter="pressure", time_range={"start": "2025-01-01", "end": "2025-01-07"}
- Alarm analysis: alarm_level="high", include_trends=True, system_type="safety_systems"
- System diagnostics: equipment_type="plc", include_firmware=True, check_criticality=True
""",
            inputSchema={
                "type": "object",
                "properties": {
                    "equipment_id": {
                        "type": "string", 
                        "description": "Unique equipment identifier in SCADA system (e.g., COMPRESSOR-01, PUMP-A12, TANK-T001)"
                    },
                    "location": {
                        "type": "string", 
                        "description": "Physical location or system area (e.g., Tank_Farm, Compressor_Room, Control_Room, Building_A)"
                    },
                    "parameter": {
                        "type": "string", 
                        "description": "Process parameter to monitor",
                        "enum": ["pressure", "temperature", "flow", "level", "vibration", "power", "speed", "position"]
                    },
                    "include_sensors": {
                        "type": "boolean", 
                        "description": "Include detailed sensor data and instrumentation information"
                    },
                    "time_range": {
                        "type": "object", 
                        "description": "Time range for historical data query (e.g., {\"start\": \"2025-01-01T00:00:00\", \"end\": \"2025-01-07T23:59:59\"})"
                    },
                    "alarm_level": {
                        "type": "string", 
                        "description": "Alarm severity level to filter",
                        "enum": ["low", "medium", "high", "critical", "emergency"]
                    },
                    "include_trends": {
                        "type": "boolean", 
                        "description": "Include historical trend data and pattern analysis"
                    },
                    "data_availability": {
                        "type": "string", 
                        "description": "Data source availability status",
                        "enum": ["online", "offline", "partial", "unknown"]
                    },
                    "check_criticality": {
                        "type": "boolean", 
                        "description": "Include criticality assessment of monitored systems"
                    },
                    "system_type": {
                        "type": "string", 
                        "description": "Type of SCADA system or subsystem",
                        "enum": ["process_control", "safety_systems", "utilities", "environmental", "energy_management"]
                    },
                    "include_firmware": {
                        "type": "boolean", 
                        "description": "Include firmware version and system diagnostics information"
                    },
                    "data_type": {
                        "type": "string", 
                        "description": "Type of data to retrieve",
                        "enum": ["real_time", "historical", "alarms", "events", "diagnostics"]
                    },
                    "equipment": {
                        "type": "string", 
                        "description": "Equipment name or category for broader queries"
                    },
                    "metrics": {
                        "type": "array", 
                        "items": {"type": "string"}, 
                        "description": "Specific metrics to retrieve",
                        "enum": ["availability", "utilization", "efficiency", "performance", "health_status"]
                    },
                    "equipment_type": {
                        "type": "string", 
                        "description": "Category of equipment being monitored",
                        "enum": ["plc", "hmi", "drives", "sensors", "controllers", "communication_modules"]
                    },
                    "include_path_data": {
                        "type": "boolean", 
                        "description": "Include communication path and network topology data"
                    }
                },
                "required": []
            }
        )
        
    ] 