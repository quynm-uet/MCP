# get_sap_material_master

Retrieve detailed SAP material master data for a specific material code.

    This tool provides manufacturing agents with all relevant information about a material in the SAP ERP system, including:
      - Material description and classification (e.g., Raw Material, Finished Good, Semi-Finished Good, Packaging, Consumable)
      - Stock status (if requested):
          * stock_on_hand: Total inventory quantity in SAP
          * available: Quantity available for allocation
          * dispatch_ready: Quantity ready for shipment
          * free_stock: Uncommitted inventory
      - Dispatch status (e.g., "Ready for Dispatch", "On Hold", "Dispatched", "Pending ASN")
      - ASN (Advance Shipping Notice) number and ASN status (e.g., "Generated", "Pending", "Not Required")
      - Shipping details: customer purchase order, planned ship date, and carrier information

    Parameters:
      - material_id (str, REQUIRED): The SAP material code to look up (e.g., "Item-AL092", "MAT-12345"). This must be a valid code in the SAP system.
      - include_stock (bool, default=True): If True, include detailed stock status fields in the response. Set to False to omit stock details.

    Typical use cases:
      - Check if a material is available and ready for dispatch before scheduling production or shipment.
      - Retrieve ASN and shipping details for outbound logistics planning.
      - Validate material type and description for BOM or procurement processes.
      - Integrate with warehouse or dispatch operations to confirm material readiness.

    Example enum values for fields in the response:
      - type: "Raw Material", "Finished Good", "Semi-Finished Good", "Packaging", "Consumable"
      - dispatch_status: "Ready for Dispatch", "On Hold", "Dispatched", "Pending ASN"
      - asn_status: "Generated", "Pending", "Not Required"

    Returns:
      - Dictionary with all relevant material master data, including stock and shipping details as described above.

    Example call:
      get_sap_material_master(material_id="Item-AL092", include_stock=True)
