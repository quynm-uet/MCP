# manage_sap_production

Integrate with SAP ERP to manage and analyze production, inventory, order, and maintenance operations for manufacturing.

    This tool enables a manufacturing agent to perform a wide range of SAP-connected operations, including:
      - Checking material requirements and availability for production or sales orders
      - Verifying preventive maintenance (PM) kit parts staging for equipment
      - Retrieving and updating production or sales order status, including cycle time, schedule adherence, and expedite analysis
      - Performing cost, variance, and root cause analyses for production, inventory, and logistics
      - Scheduling and rescheduling production, changeovers, and shipments
      - Managing inventory, tool life, calibration, and procurement blocks
      - Running spares, TMS (transportation), and DDMRP/forecasting analyses

    Parameters:
      - action (str, REQUIRED): The SAP operation to perform. Supported values (enum):
          * "get_material_requirements" - Check material requirements for an order
          * "check_parts" - Verify PM kit parts for equipment
          * "get_order_status" - Retrieve order status and analysis
          * "update_order" - Update order details or schedule
          * "get_material_master" - Get material master data
          * "get_orders" - Retrieve orders and KPIs for a period
          * "get_production_order" - Get production order setup/package
          * "cost_analysis" - Analyze production or expedite costs
          * "analyze_variance" / "variance_analysis" - Run variance analysis
          * "material_planning" - Material planning and MRP
          * "check_inventory" / "inventory_check" - Inventory status and alternatives
          * "production_report" - Get shift or production performance
          * "schedule" / "get_production_schedule" - Production scheduling
          * "reschedule_changeover" / "reschedule_orders" - Reschedule changeovers/orders
          * "check_tool_life" - Tool life monitoring
          * "check_calibration_records" - Calibration record management
          * "tms_optimization" - Transportation optimization
          * "get_cost_analysis" - Get cost analysis breakdown
          * "order_management" - Order management and rush order analysis
          * "evaluate_rush_order" - Rush order feasibility
          * "validate_material_move" - Validate material movement
          * "check_partial_shipment" - Validate partial shipment
          * "check_procurement_block" - Check procurement block for vendor
          * "check_atp_ctp" - Check available-to-promise/capable-to-promise
          * "get_customer_impact" - Analyze customer impact (e.g., OTIF misses)
          * "update_planning_parameters" - Update DDMRP or safety stock
          * "get_forecast_accuracy" - Forecast accuracy analysis
          * "expedite_orders" - Expedite order plan/status
          * "get_material_pricing" - Get material pricing
          * "get_orders_overview" - Orders overview for a period
          * "get_status" - Get material or order status
          * "update_schedule" - Update order schedule
          * "check_middleware_status" - Check middleware sync status
          * "get_inventory_data" - Get inventory data for a material
          * "check_rush_orders" - Analyze rush order performance
          * "analyze_order_performance" - Analyze order performance (rush/root cause)
      - order_id (str, optional): Production or sales order number (e.g., "ORD-45678", "991002", "Job-9945", "843322")
      - equipment (str, optional): Equipment ID for PM kit or maintenance (e.g., "GA90VSD-03")
      - pm_kit (str, optional): Preventive maintenance kit identifier (e.g., "PM-KIT-GA90")
      - line_id (str, optional): Manufacturing line or cell identifier (e.g., "LINE-05", "CELL-A")
      - equipment_id (str, optional): Equipment identifier (e.g., "CNC-BAY-2")
      - period (str, optional): Time period for analysis (e.g., "Q2-2025", "current_month", "May", "2025-05", "monthly", "this_week", "2025-06-01 to 2025-06-16")
      - analysis_type (str, optional): Type of analysis (enum: "variance", "weibull", "expedite", "cost", "material", "inventory", "orders", "scheduling", "tool_life", "calibration", "tms", "otif_misses", "root_cause")
      - breakdown (str, optional): Breakdown analysis type (e.g., "root_cause")
      - analysis (str, optional): Alternative analysis parameter (e.g., "weibull")
      - equipment_class (str, optional): Equipment class for spares/optimization
      - shipments (int, optional): Number of shipments for TMS analysis

    Additional recognized parameters for advanced scenarios:
      - material_id (str): Material code for material-related actions (e.g., "MAT-12345", "SKU-88934", "RM-SS316L")
      - customer_filter (str): Filter for customer tier (e.g., "top_5_revenue")
      - include_cycle_time (bool): Include cycle time in order status
      - date (str): Date or week for order queries (e.g., "2025-06-Week1")
      - week (str): Week for order queries (e.g., "current")
      - timeframe (str): Timeframe for schedule queries (e.g., "today")
      - order_type (str): Order type for management/analysis (enum: "rush")
      - reason (str): Reason for rescheduling (e.g., "demand_spike")
      - new_time (str): New scheduled time for changeover
      - cost_type (str): Cost analysis type (e.g., "actual_vs_standard")
      - include_variance (bool): Include variance in cost analysis
      - shift (str): Shift identifier for shift summary (e.g., "Shift 2")
      - product (str): Product code for rush order evaluation
      - quantity (int): Quantity for material or rush order
      - deadline (str): Deadline for rush order
      - from_location (str): Source location for material move
      - to_location (str): Destination location for material move
      - customer (str): Customer name for impact/forecast
      - apply_ddmrp (bool): Apply DDMRP buffer update
      - update_type (str): Type of planning parameter update (e.g., "safety_stock")
      - expedite_days (int): Number of days to expedite
      - include_schedule (bool): Include schedule in order status
      - analyze_expedite (bool): Analyze expedite feasibility
      - order_number (str): Order number for status/cost analysis
      - sku (str): SKU for ATP/CTP check
      - quantity_requested (int): Quantity requested for ATP/CTP or shipment
      - total_quantity (int): Total quantity for partial shipment
      - batch_number (str): Batch number for order status
      - etc.

    Typical usage examples:
      - Check material requirements for a production order:
          manage_sap_production(action="get_material_requirements", order_id="ORD-45678")
      - Verify PM kit parts for equipment:
          manage_sap_production(action="check_parts", equipment="GA90VSD-03", pm_kit="PM-KIT-GA90")
      - Get order status with customer filter:
          manage_sap_production(action="get_order_status", customer_filter="top_5_revenue")
      - Run cost analysis for a specific equipment and period:
          manage_sap_production(action="cost_analysis", equipment_id="CNC-BAY-2", period="current_week", order_id="ORD-12345", analysis_type="cost")
      - Analyze rush order performance:
          manage_sap_production(action="analyze_order_performance", order_type="rush")
      - Reschedule changeover for a line:
          manage_sap_production(action="reschedule_changeover", line_id="LINE-04", new_time="2025-06-06T07:00:00Z")
      - Get forecast accuracy for a customer and period:
          manage_sap_production(action="get_forecast_accuracy", customer="ABC Corp", period="6-month")

    Returns:
    - The response is a dictionary with the result of the requested SAP operation. Depending on the action, this may include:
          * Material requirements and shortages
          * PM kit parts staging and status
          * Order status, cycle time, and expedite analysis
          * Cost, variance, and root cause analysis
          * Inventory status and alternatives
          * Production and shift performance metrics
          * Scheduling and rescheduling results
          * Tool life and calibration data
          * Procurement block and compliance status
          * Customer impact and forecast accuracy
          * TMS and logistics optimization
          * Middleware and sync status
          * Other SAP production and manufacturing data

    For best results, always specify the action and provide the relevant parameters for your scenario. Refer to the action enum list and parameter descriptions above to construct your call.
