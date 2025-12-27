# get_azure_iot_analytics

Retrieve analytics and monitoring data from Azure IoT sensors and devices in a manufacturing environment.

    This tool enables agents to access real-time and historical analytics for a wide range of manufacturing use cases, including predictive maintenance, environmental monitoring, vibration and temperature analysis, energy management, equipment monitoring, reliability assessment, incident verification, pallet tracking, and system diagnostics. The function automatically routes the request based on the provided parameters and returns the most relevant analytics or monitoring data.

    Parameters:
    - analysis_type (required, str): The type of analysis to perform. Must be one of:
        * "predictive_maintenance" - Predictive maintenance analytics for equipment. Typically requires equipment_id and include_sensors.
        * "environmental" - Environmental monitoring analytics. Use device (e.g., "Chemical Storage Area A") for location-specific data.
        * "vibration" - Vibration analysis for equipment or device. Requires equipment_id or device.
        * "temperature" - Temperature monitoring analytics. Requires device or equipment_id.
        * "energy" - Energy management analytics. Requires device (e.g., "BLDG-05") and sensor="energy".
        * "equipment_monitoring" - Real-time equipment monitoring. Requires equipment_id and include_sensors.
        * "reliability" - Reliability analysis for equipment. Optionally provide equipment_type (e.g., "compressor"), equipment_class (e.g., "A"), and equipment_id.
        * "incident_verification" - Incident or anomaly verification. Requires equipment_id.
        * "pallet_tracking" - Pallet movement and tracking analytics.
        * "system_diagnostics" - System diagnostics analytics. Requires system name via the 'system' keyword argument.
    - device (str, optional): The device identifier (e.g., "BLDG-05", "TANK-A2", "MOTOR-1823", "Chemical Storage Area A").
    - sensor (str, optional): The sensor type. Must be one of: "energy", "vibration", "temperature", "pallet_movement".
    - equipment_id (str, optional): The equipment identifier for equipment or SCADA queries (e.g., "KAESER-GA75", "STATION-4", "DOCK-03").
    - include_sensors (bool, optional): Set to True to include detailed sensor data in the response (required for some equipment_monitoring and predictive_maintenance queries).
    - timeframe (str, optional): The time period for analysis (e.g., "last_24h", "7d", "2024-06-01T00:00:00Z/2024-06-07T23:59:59Z").
    - system (str, keyword-only, optional): The system name for system diagnostics (e.g., system="HVAC").
    - equipment_type (str, keyword-only, optional): Used for reliability analysis (e.g., "compressor").
    - equipment_class (str, keyword-only, optional): Used for reliability analysis (e.g., "A").

    How to use:
    - For predictive maintenance, set analysis_type="predictive_maintenance", provide equipment_id, and set include_sensors=True.
    - For environmental monitoring, set analysis_type="environmental" and provide device (e.g., "Chemical Storage Area A").
    - For vibration analysis, set analysis_type="vibration" and provide equipment_id or device.
    - For energy management, set analysis_type="energy", device="BLDG-05", and sensor="energy".
    - For equipment monitoring, set analysis_type="equipment_monitoring", provide equipment_id, and set include_sensors=True.
    - For reliability, set analysis_type="reliability" and provide equipment_type, equipment_class, and equipment_id as needed.
    - For incident verification, set analysis_type="incident_verification" and provide equipment_id.
    - For pallet tracking, set analysis_type="pallet_tracking".
    - For system diagnostics, set analysis_type="system_diagnostics" and provide system as a keyword argument.

    Returns:
    - A dictionary containing analytics results, monitoring data, or error messages depending on the parameters and analysis_type.

    Notes:
    - analysis_type is required and must be one of the supported options above.
    - For some analysis types, additional parameters (such as device, equipment_id, sensor, or include_sensors) are required for correct routing.
    - For system diagnostics, pass the system name as a keyword argument: system="...".
    - For reliability analysis, pass equipment_type and equipment_class as keyword arguments.
    - If required parameters are missing or invalid, an error message will be returned.

    Example calls:
    get_azure_iot_analytics(analysis_type="energy", device="BLDG-05", sensor="energy")
    get_azure_iot_analytics(analysis_type="predictive_maintenance", equipment_id="STATION-4", include_sensors=True)
    get_azure_iot_analytics(analysis_type="system_diagnostics", system="HVAC")
