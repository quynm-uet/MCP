# query_scada_system_data

Retrieve real-time and historical data from the Supervisory Control and Data Acquisition (SCADA) system for manufacturing operations.

    This tool enables a manufacturing agent to:
    - Monitor equipment status, sensor readings, and alarms for specific assets or production lines.
    - Access environmental monitoring data (e.g., VOC, temperature, humidity, particulates) for facility locations.
    - Perform PLC firmware audits, robot motion analysis, and anomaly detection.
    - Query for data availability, equipment criticality, and compliance information.
    - Retrieve camera/motion sensor events for facility areas such as docks.

    Arguments:
    - equipment_id (str, optional): Unique identifier for equipment or production line (e.g., "CELL-3", "LINE-02", "FANUC-M20iA-CELL14", "DOCK-03", "CNC-CELL-05", "VOC-SENSOR-01", "PRESS-07").
        Use this to get equipment status, sensor readings, alarms, or to trigger special queries (e.g., PLC audit, robot analysis).
    - location (str, optional): Facility area for environmental or compliance monitoring (e.g., "PAINT-01", "Chemical Storage").
    - parameter (str, optional): Environmental parameter to monitor. Options:
        - "VOC"
        - "temperature"
        - "humidity"
        - "particulates"
    - include_sensors (bool, optional): If True, include detailed sensor readings (temperature, pressure, vibration, speed, etc.).
    - time_range (dict, optional): Specify time window for data. Example: {"date": "today"} or {"start": "2025-01-01", "end": "2025-01-15"}.

    Additional keyword arguments (for advanced queries):
    - sensor_type (str, optional): Filter by sensor type. Options:
        - "vibration"
        - "temperature"
        - "pressure"
        - "flow"
    - alarm_level (str, optional): Filter alarms by severity. Options:
        - "warning"
        - "critical"
        - "fault"
    - include_trends (bool, optional): If True, include historical trend data.
    - data_availability (str, optional): Set to "check" to verify if data is available for a given equipment (use with equipment="lathe").
    - check_criticality (bool, optional): If True, return equipment criticality and maintenance status (use with equipment_id or equipment).
    - system_type (str, optional): For PLC audit, set to "plc".
    - include_firmware (bool, optional): If True and system_type="plc", include PLC firmware audit details.
    - data_type (str, optional): For robot analysis, set to "motion_profile".
    - metrics (list of str, optional): For dock/camera queries, include "camera" to get camera/motion sensor events.

    Typical usage patterns:
    - Get equipment status and sensors: equipment_id + include_sensors
    - Environmental monitoring: location + parameter + time_range
    - Alarm status: equipment_id (optionally with alarm_level)
    - PLC firmware audit: equipment_id + system_type="plc" + include_firmware=True
    - Robot motion analysis: equipment_id + data_type="motion_profile"
    - Data availability check: equipment="lathe" + data_availability="check"
    - Equipment criticality: equipment_id or equipment + check_criticality=True
    - Camera/motion event: equipment_id="DOCK-03" + metrics=["camera"]

    Returns:
    - For equipment queries: {
        "equipment_status": str,  # e.g., "Running", "Stopped", "Active", "Fault", "Maintenance"
        "sensor_readings": dict,  # e.g., {"temperature": float, "pressure": float, ...}
        "active_alarms": int,
        "alarm_details": list of alarms (type, description, timestamp, location)
      }
    - For environmental queries: {
        "location": str,
        "parameter": str,
        "current_reading": float,
        "units": str,
        "regulatory_limit": float,
        "regulation": str,
        "peak_today": dict,
        "rolling_average_3hr": float,
        "rto_efficiency": float,
        "compliance_status": str,
        "next_stack_test": str,
        "title_v_permit": str
      }
    - For PLC audit, robot analysis, anomaly detection, and other advanced queries, see the specific fields in the returned dictionary.

    Notes:
    - If both equipment_id and location are provided, equipment_id takes precedence.
    - If no matching data is found, a default equipment status and sensor reading is returned.
    - For best results, provide the most specific identifiers and relevant options for your use case.
