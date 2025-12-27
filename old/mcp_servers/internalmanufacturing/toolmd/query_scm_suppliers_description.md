# query_scm_suppliers

Query and analyze supplier and vendor information in the Supply Chain Management (SCM) system for manufacturing operations.

    This tool supports a wide range of supplier management and procurement scenarios, including:
    - Lead time checks for materials, SKUs, or orders
    - Supplier performance and quality analysis
    - Vendor Managed Inventory (VMI) details
    - Shipping and customer delivery constraints
    - Approved Vendor List (AVL) status and compliance
    - Vendor stocking agreements for spares and critical items
    - Total Cost of Ownership (TCO), risk, and cost analysis
    - Supplier management for critical or strategic suppliers

    Arguments:
    - action (str, optional): The SCM operation to perform. Must be one of:
        * "check_lead_times" - Get lead times for materials, SKUs, or orders (requires order_id or material_id or skus)
        * "get_supplier_performance" - Retrieve supplier performance metrics (requires supplier_id and period or performance_period)
        * "get_supplier_status" - Get detailed supplier status and risk (requires supplier_name parameter)
        * "get_lead_times" - Get lead times for a list of SKUs (requires skus parameter)
        * "get_vmi_details" - Get Vendor Managed Inventory details (requires supplier_name parameter)
        * "check_shipping_constraints" - Check customer shipping requirements (requires customer parameter)
        * "check_avl_status" - Check if a vendor is on the approved vendor list (requires supplier_id or vendor_id)
        * "vendor_stocking_agreements" or "vendor_stocking_agreement" - Review stocking agreements (requires item_type)
        * "vendor_management" - Get vendor management and AVL data
    - order_id (str, optional): Sales or purchase order identifier (e.g., "ORD-45678"). Used for lead time and order-specific queries.
    - period (str, optional): Performance evaluation period (e.g., "Q2-2025", "last_30_days").
    - metrics (List[str], optional): List of performance metrics to retrieve. Options include: "OTIF", "quality", "dppm", "perfect_order_rate".
    - supplier_tier (str, optional): Supplier classification. Options: "strategic", "preferred", "approved".
    - analysis_type (str, optional): Type of analysis to perform. Options: "tco" (total cost of ownership), "risk", "performance", "quality", "delivery", "cost".
    - item_type (str, optional): Type of item or material. Options: "long_lead_spares", "spares", "critical_components", or other material/component types.
    - criticality (str, optional): Criticality of the item or supplier. Options: "critical", "high", "medium", "low".
    - supplier_id (str, optional): Unique supplier identifier (e.g., "SUP-A-001").
    - performance_period (str, optional): Alternative to 'period' for specifying the time window for performance analysis.

    Additional parameters for advanced use cases:
    - rfq_id (str): Request for Quote identifier (for TCO analysis).
    - material (str): Material specification (for RFQ/TCO analysis).
    - material_id (str): Material identifier (for lead time checks).
    - skus (List[str]): List of SKU identifiers (for lead time checks).
    - customer (str): Customer identifier (for shipping constraint checks).
    - supplier_name (str): Supplier name (for status or VMI queries).

    Usage Examples:
    - Check lead times for an order: action="check_lead_times", order_id="ORD-45678"
    - Get supplier performance: action="get_supplier_performance", supplier_id="SUP-001", period="Q2-2025"
    - Analyze TCO for a material: analysis_type="tco", rfq_id="RFQ-2025-88", material="A36 steel"
    - Check AVL status: action="check_avl_status", supplier_id="V-99999"
    - Get VMI details: action="get_vmi_details", supplier_name="ThyssenKrupp"
    - Review vendor stocking agreements: action="vendor_stocking_agreements", item_type="spares"
    - Get lead times for SKUs: action="get_lead_times", skus=["SKU-7745", "SKU-2291"]

    Returns:
    - Lead time information (with expedite options if available)
    - Supplier performance metrics (OTIF %, DPPM, quality scores, open POs, next delivery)
    - TCO analysis (base price, freight, payment terms, annual savings)
    - Shipping constraints and EDI validation requirements
    - AVL status and compliance documentation
    - VMI and stocking agreement details
    - Supplier risk, quality trends, and CAPA status
    - Default: List of strategic suppliers and their key metrics

    Notes:
    - For most actions, at least one of the following is required: order_id, supplier_id, item_type, analysis_type, or a relevant keyword argument (see above).
    - If both 'period' and 'performance_period' are provided, 'performance_period' takes precedence.
    - For custom or advanced queries, provide additional context via parameters.
