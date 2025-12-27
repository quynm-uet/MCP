"""Data loader utility for accessing mock manufacturing data."""

import json
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class DataLoader:
    """Utility class for loading mock data from JSON files."""
    
    def __init__(self, base_path: Path):
        """Initialize data loader with base path to data files."""
        self.base_path = Path(base_path)
        self._cache: Dict[str, Any] = {}
        
    def load_json_file(self, filename: str) -> Dict[str, Any]:
        """Load a JSON file from the data directory."""
        if filename in self._cache:
            return self._cache[filename]
            
        file_path = self.base_path / filename
        try:
            with open(file_path, 'r') as f:
                data = json.load(f)
                self._cache[filename] = data
                return data
        except FileNotFoundError:
            logger.error(f"Data file not found: {file_path}")
            return {}
        except json.JSONDecodeError as e:
            logger.error(f"Error parsing JSON file {file_path}: {e}")
            return {}
    
    def get_mes_production_data(self) -> List[Dict[str, Any]]:
        """Get MES production data."""
        data = self.load_json_file("mes_production_data.json")
        return data.get("production_lines", [])
    
    def get_mes_operations_data(self) -> List[Dict[str, Any]]:
        """Get MES operations data."""
        data = self.load_json_file("mes_operations_data.json")
        return data.get("operations", [])
    
    def get_sap_production_data(self) -> List[Dict[str, Any]]:
        """Get SAP production data."""
        data = self.load_json_file("sap_production.json")
        return data.get("production_orders", [])
    
    def get_sap_order_status(self) -> List[Dict[str, Any]]:
        """Get SAP order status data."""
        data = self.load_json_file("sap_order_status.json")
        return data.get("orders", [])
    
    def get_sap_material_master(self) -> List[Dict[str, Any]]:
        """Get SAP material master data."""
        data = self.load_json_file("sap_material_master.json")
        return data.get("materials", [])
    
    def get_qms_quality_data(self) -> List[Dict[str, Any]]:
        """Get QMS quality data."""
        data = self.load_json_file("qms_quality_data.json")
        return data.get("quality_records", [])
    
    def get_spc_analysis_data(self) -> List[Dict[str, Any]]:
        """Get SPC analysis data."""
        data = self.load_json_file("spc_analysis_data.json")
        return data.get("spc_data", [])
    
    def get_maximo_maintenance_data(self) -> List[Dict[str, Any]]:
        """Get Maximo maintenance data."""
        data = self.load_json_file("maximo_maintenance.json")
        return data.get("work_orders", [])
    
    def get_azure_iot_sensor_data(self) -> List[Dict[str, Any]]:
        """Get Azure IoT sensor data."""
        data = self.load_json_file("azure_iot_sensor_data.json")
        return data.get("sensor_readings", [])
    
    def get_scada_system_data(self) -> List[Dict[str, Any]]:
        """Get SCADA system data."""
        data = self.load_json_file("scada_system_data.json")
        return data.get("equipment_status", [])
    
    def get_wms_location_data(self) -> List[Dict[str, Any]]:
        """Get WMS location data."""
        data = self.load_json_file("wms_location_data.json")
        return data.get("warehouse_locations", [])
    
    def get_scm_supplier_data(self) -> List[Dict[str, Any]]:
        """Get SCM supplier data."""
        data = self.load_json_file("scm_supplier_data_enhanced.json")
        return data.get("suppliers", [])
    
    def get_ehs_incident_data(self) -> List[Dict[str, Any]]:
        """Get EHS incident data."""
        data = self.load_json_file("ehs_incident_data.json")
        return data.get("incidents", [])
    
    def get_costing_analysis_data(self) -> List[Dict[str, Any]]:
        """Get costing analysis data."""
        data = self.load_json_file("costing_analysis_data.json")
        return data.get("cost_data", [])
    
    def get_powerbi_dashboard_data(self) -> List[Dict[str, Any]]:
        """Get PowerBI dashboard data."""
        data = self.load_json_file("powerbi_dashboard_data.json")
        return data.get("dashboards", [])
    
    def get_bi_analytics_data(self) -> List[Dict[str, Any]]:
        """Get BI analytics data."""
        data = self.load_json_file("bi_analytics_data.json")
        return data.get("analytics", [])
    
    def get_sharepoint_knowledge(self) -> List[Dict[str, Any]]:
        """Get SharePoint knowledge base data."""
        data = self.load_json_file("sharepoint_knowledge.json")
        return data.get("documents", [])
    
    def get_teams_notification_data(self) -> List[Dict[str, Any]]:
        """Get Teams notification data."""
        data = self.load_json_file("teams_notification_data.json")
        return data.get("channels", [])
    
    def get_training_records_data(self) -> List[Dict[str, Any]]:
        """Get training records data."""
        data = self.load_json_file("training_records_data.json")
        return data.get("training_records", [])
    
    def get_mttr_mtbf_data(self) -> List[Dict[str, Any]]:
        """Get MTTR/MTBF data."""
        data = self.load_json_file("mttr_mtbf_data.json")
        return data.get("reliability_metrics", [])