# search_sharepoint_knowledge

Search and retrieve manufacturing knowledge, documentation, and compliance records from SharePoint repositories.

    This tool enables a manufacturing agent to locate and access a wide range of documents and knowledge resources required for safe, compliant, and efficient operations. It supports targeted searches for specific procedures, standards, and best practices, as well as broad queries for general knowledge.

    Typical use cases include:
    - Locating safety protocols, BBS (Behavior-Based Safety) checklists, and LOTO (Lockout/Tagout) procedures
    - Retrieving quality procedures, ISO 9001 corrective action plans, and audit checklists
    - Accessing maintenance documentation, calibration requirements, and preventive maintenance guides
    - Finding training materials, onboarding guides, and operator instructions
    - Obtaining regulatory compliance documents (e.g., RoHS, EPA, OSHA, RICE NESHAP)
    - Searching for emergency response procedures, chemical safety data sheets (SDS), and incident investigation forms
    - Comparing product specifications or verifying compliance certificates

    Parameters:
    - query (str, REQUIRED): The search terms, keywords, or phrases describing the information or document needed. This can be a specific document title, a compliance requirement, a process name, or a general topic.
    - limit (int, optional): Maximum number of documents to return. If not specified, all relevant documents are returned (default: all).
    - topic (str, optional): Document topic category. Must be one of:
        * "safety" - Safety protocols, incident response, BBS, LOTO, SDS, etc.
        * "quality" - Quality procedures, ISO 9001, corrective actions, audits, etc.
        * "maintenance" - Maintenance guides, PM schedules, calibration, etc.
        * "training" - Training materials, onboarding, work instructions, etc.
        * "compliance" - Regulatory, environmental, RoHS, EPA, OSHA, certificates, etc.
    - doc_type (str, optional): Type of document. Must be one of:
        * "procedure" - Standard operating procedures (SOPs)
        * "guideline" - Best practice guides, implementation guides
        * "standard" - Official standards, compliance requirements
        * "checklist" - Audit or inspection checklists
        * "CAP" - Corrective Action Plans

    Returns:
    - status (str): "success" if documents were found, otherwise "success" with empty results and a message.
    - documents_found (int): Number of documents matching the query.
    - results (list): List of documents, each with fields such as:
        * title (str): Document title
        * summary (str): Short description or summary
        * url (str): SharePoint URL for direct access (if available)
        * relevance (float or str): Relevance score or qualitative match
        * document_id (str): Unique document identifier (if available)
        * last_updated (str): Last update date (if available)
        * status (str): Status for corrective action plans (e.g., "in_progress", "closed")
        * due_date (str): Due date for time-sensitive documents (if applicable)
        * key_points (list): Key points or highlights (if applicable)
        * content (str): Extracted content or key excerpt (if applicable)
        * additional fields as relevant to the document type
    - message (str, optional): Message if no documents are found or for additional context.

    Example queries:
    - "BBS behavior based safety forklift pedestrian"
    - "Assembly Station 5 standardized work SMED"
    - "OSHA 1910.178 PIT certification requirements"
    - "ISO 9001 internal audit checklist"
    - "material transfer procedures warehouse"
    - "oil spill emergency response procedures"
    - "RoHS compliance certificate AGM-5000"
    - "TPM and OEE best practices"
    - "corrective action plan calibration records"
    - "EPA Title V inspection checklist RICE NESHAP compliance"

    This tool supports both highly specific and broad queries. Use the topic and doc_type parameters to filter results if needed. If no documents are found, a message will be returned indicating no matches.
