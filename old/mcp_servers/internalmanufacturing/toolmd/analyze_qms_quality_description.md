# analyze_qms_quality

Analyze and retrieve Quality Management System (QMS) data, including quality documentation, test results, and compliance status for manufactured products.

    This tool enables a manufacturing agent to:
    - Retrieve Certificates of Analysis (CoA) for specific products and batches.
    - Access laboratory test results for a product over a defined period.
    - Check regulatory and internal compliance status for a product.
    - Obtain results of quality audits performed on a product.

    Required Parameters:
    - product_id (str, REQUIRED): Unique identifier for the product to analyze (e.g., "SKU-123", "SKU-456").
    - analysis_type (str, REQUIRED): Type of QMS analysis to perform. Must be one of:
        * "certificate_of_analysis" - Retrieve Certificate of Analysis (CoA) documentation for the product.
        * "quality_audit" - Retrieve results of QMS quality audits for the product.
        * "compliance_status" - Check regulatory or internal compliance status for the product.
        * "test_results" - Retrieve laboratory test results for the product.
    - date_range (str, REQUIRED): Time period for the analysis. Must be one of:
        * "last_7_days" - Analyze data from the last 7 days.
        * "last_30_days" - Analyze data from the last 30 days.
        * "current_month" - Analyze data from the current month to date.

    Optional Parameters:
    - metrics (list of str, optional): Specific quality metrics to include in the analysis (e.g., ["moisture_content", "purity", "dimensions"]).

    Returns:
    - For "certificate_of_analysis":
        * batch_id (str): Production batch identifier.
        * test_lab (str): Name of the testing laboratory.
        * results (str): Summary of test results.
        * certificate_available (bool): Whether a CoA is available.
        * document_path (str): Path to the CoA document.
    - For "test_results":
        * batch_id (str): Batch identifier.
        * test_lab (str): Laboratory name.
        * results (dict or str): Detailed or summary test results.
        * document_path (str, optional): Path to supporting documentation.
    - For "compliance_status":
        * compliance_status (str): Compliance result ("Compliant", "Non-compliant", etc.).
        * details (str): Additional compliance information.
    - For "quality_audit":
        * audit_id (str): Audit identifier.
        * findings (str or dict): Summary of audit findings.
        * corrective_actions (list, optional): Required corrective actions.

    Example usage:
    - Retrieve CoA for SKU-123 for the last 7 days:
        analyze_qms_quality(product_id="SKU-123", analysis_type="certificate_of_analysis", date_range="last_7_days")
    - Get test results for SKU-456 for the current month:
        analyze_qms_quality(product_id="SKU-456", analysis_type="test_results", date_range="current_month", metrics=["purity", "dimensions"])
    - Check compliance status for SKU-789 for the last 30 days:
        analyze_qms_quality(product_id="SKU-789", analysis_type="compliance_status", date_range="last_30_days")

    All parameters must be provided as specified above to ensure correct routing and retrieval of QMS data.
