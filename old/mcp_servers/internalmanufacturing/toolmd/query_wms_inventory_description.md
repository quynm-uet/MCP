# query_wms_inventory

Query and analyze inventory and warehouse data from the Warehouse Management System (WMS).

    This tool provides comprehensive inventory visibility, stock level monitoring, pallet and bin location management,
    traceability verification, tooling and job-related inventory checks, and warehouse operations analytics.
    It supports all major inventory categories (raw materials, finished goods, work-in-progress, tooling),
    and enables advanced queries such as demand forecasting, inventory turnover, material holds, and movement tracking.

    Typical use cases include:
    - Locating inventory by SKU, material, or material_id in a specific warehouse, zone, rack, or bin.
    - Checking current stock levels, available-to-promise (ATP), and reserved/consignment inventory.
    - Verifying traceability for compliance (e.g., heat numbers, expiry dates, GS1 barcodes).
    - Analyzing inventory by ABC/XYZ classification, turnover rate, or stock aging.
    - Tracking pallet movements, RFID status, and resolving RFID/manual location issues.
    - Tooling and fixture availability checks for production jobs.
    - Material hold and quality status checks, including alternative material options.
    - Retrieving inventory balances over a time range for financial or operational reporting.

    Arguments:
        sku (str, optional): Stock Keeping Unit identifier (e.g., "SKU-9982", "SKU-001").
        material (str, optional): Material name (e.g., "A36 steel", "aluminum_sheet").
        material_id (str, optional): Unique material or product identifier (e.g., SAP code, "Item-AL092", "FG-9823").
        action (str, optional): WMS operation to perform.
            Options:
                - "get_stock_levels": Retrieve current and reserved stock, ATP/CTP, and location breakdowns.
                - "locate_inventory": Find the physical location(s) of a SKU/material/pallet.
                - "check_availability": Check if a material or tool is available for a job/order.
                - "get_inventory_analysis": Run inventory analytics (e.g., ABC/XYZ, turnover).
                - "get_inventory_balance": Get inventory value and balance over a time range.
                - "check_tool_availability": Check tool/fixture availability for a BOM/job.
                - "check_material_holds": List materials on hold for specific orders.
        location_type (str, optional): Type of storage location.
            Options: "warehouse", "raw_material_store", "finished_goods", "zone", "rack", "bin".
        analysis_type (str, optional): Type of analysis to perform.
            Options:
                - "inventory_levels": Stock levels and location breakdown.
                - "stock_aging": Age of inventory by lot/batch.
                - "turnover_rate": Inventory turnover metrics.
                - "abc_xyz": ABC/XYZ classification.
                - "material_holds": Materials on quality or compliance hold.
        item_type (str, optional): Inventory category.
            Options: "raw_materials", "finished_goods", "work_in_progress", "tooling", "part_location".
        pallet_id (str, optional): Pallet identifier for tracking or movement queries (e.g., "LP-445789").
        job (str, optional): Job or work order number for tooling/material requests (e.g., "JOB-8834").
        locate_method (str, optional): Method used to locate items.
            Options: "rfid", "barcode", "manual".
        rfid_issue (bool, optional): Set to True to flag RFID-related tracking issues.
        location (str, optional): Storage location identifier (e.g., "Zone-C", "WH1", "W3-B12-S4", "Rack-B4").
        include_stock (bool, optional): If True, include current stock level information.
        include_forecasts (bool, optional): If True, include demand forecasting data.
        check_traceability (bool, optional): If True, verify material traceability (e.g., heat numbers, expiry, GS1).
        Additional parameters:
            - skus (list of str): List of SKUs for multi-SKU queries.
            - include_turnover (bool): Include turnover rate in multi-SKU queries.
            - orders (list of str): List of order numbers for material hold checks.
            - include_alternatives (bool): Include alternative material options for holds.
            - time_range (dict): For inventory balance queries, e.g., {"start": "YYYY-MM-DD", "end": "YYYY-MM-DD"}.
            - bom_id (str): Bill of Materials ID for tool/fixture availability.
            - include_reserved (bool): Include reserved stock in location inventory.
            - include_movements (bool): Include recent pallet movements.
            - include_movement_data (bool): Include movement analytics for part locations.
            - material_type (str): Used for analysis_type queries (e.g., "raw_materials").

    Returns:
        dict:
            - Inventory location details (zone, rack, bin, warehouse)
            - Stock levels (on hand, reserved, available, consignment)
            - Pallet and RFID tracking information
            - Tooling and fixture availability for jobs
            - Forecast demand and reorder points
            - Traceability status and missing compliance data
            - Inventory analytics (ABC/XYZ, turnover, aging)
            - Material holds and alternative options
            - Movement history and cycle count data
            - Default: summary of inventory data with timestamp

    Example calls:
        - query_wms_inventory(sku="SKU-9982", analysis_type="inventory_levels")
        - query_wms_inventory(material="A36 steel", action="get_stock_levels", include_forecasts=True)
        - query_wms_inventory(material_id="Item-AL092", item_type="finished_goods", location="Zone-C")
        - query_wms_inventory(action="get_inventory_analysis", analysis_type="abc_xyz", item_type="raw_materials")
        - query_wms_inventory(action="check_tool_availability", bom_id="BOM-T-9945")
        - query_wms_inventory(action="check_material_holds", orders=["RO-2025-1834"], include_alternatives=True)
