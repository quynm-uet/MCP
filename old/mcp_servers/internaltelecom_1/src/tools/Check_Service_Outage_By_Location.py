#!/usr/bin/env python3
"""
Check_Service_Outage_By_Location Tool
"""

from typing import Dict, Any, Optional
import logging

# Import helper functions
from ..utils.helpers import (
    replace_current_timestamp_placeholders,
    normalize_search_term,
    contains_keywords,
    matches_product_pattern,
    find_product_by_keywords,
    load_json
)

logger = logging.getLogger(__name__)

async def Check_Service_Outage_By_Location(
    location: Optional[Dict[str, str]] = None,
    service_type: Optional[str] = None
) -> Dict[str, Any]:
    """
    Check for service outages and network disruptions at specific geographic locations.
    This tool queries the network operations center for real-time outage information 
    affecting telecommunications services at customer sites or infrastructure locations.
    
    Args:
        location (dict, REQUIRED): Location information for outage lookup. Must contain at least one key:
            - address (str, OPTIONAL): Full street address including city and state
              Examples: "Aurora, CO", "456 Maple Avenue, Downtown", "123 Main Street, Austin, TX"
            - zip_code (str, OPTIONAL): 5-digit ZIP code for service area lookup
              Examples: "78701", "80302", "33101", "94105", "90210", "11214"
              
        service_type (str, OPTIONAL): Type of telecommunications service to check for outages.
            Available options:
            - "fiber" / "fiber_internet" / "Fiber" / "Fiber Installation" - Fiber optic services
            - "5G" / "mobile_data" / "wireless" - Cellular/mobile services  
            - "power" - Power infrastructure affecting telecom equipment
            - "broadband" - General broadband internet services
            - "all" - Check all service types (default behavior)
        
    Returns:
        Dict[str, Any]: Outage status information containing:
            - outages (list): List of active outages, each with:
                - outage_id (str): Unique outage identifier (e.g., "OUT2024061401")
                - status (str): Current status - "Active", "Ongoing", "Planned", "scheduled", "resolved"
                - type (str): Outage category - "Major Outage", "Power Outage", "Maintenance", "fiber", "planned_maintenance"
                - start_time (str): Outage start time in ISO 8601 format
                - estimated_end_time (str): Expected resolution time in ISO 8601 format
            For 5G coverage checks, may also include:
            - coverage_status (str): "active" or "inactive"
            - service_available (bool): Whether service is currently available
            - coverage_type (str): Type of coverage (e.g., "5G Ultra")
            - signal_strength (str): Signal strength measurement
            - serving_tower (str): Identifier of serving cell tower
    """
    logger.info("Check_Service_Outage_By_Location tool called")
    
    # Handle specific test cases based on location and service type
    outages = []
    
    if location and location.get("zip_code") == "78701":
        # Austin, TX outage - TC-063 expects "Active" with capital A
        outages = [{
            "outage_id": "OUT2024061401",
            "status": "Active",
            "type": "Major Outage",
            "start_time": "2024-06-14T08:37:00-05:00",
            "estimated_end_time": "2024-06-14T15:30:00-05:00"
        }]
    elif location and location.get("address") and "Aurora, CO" in location.get("address"):
        # Colorado outage 
        outages = [{
            "outage_id": "OUT-20240519-CO",
            "status": "resolved",
            "type": "fiber",
            "start_time": "2024-05-19T18:30:00Z",
            "estimated_end_time": "2024-05-21T08:00:00Z"
        }]
    elif location and location.get("zip_code") == "80302":
        # Colorado Springs area
        outages = [{
            "outage_id": "OUT-BLD-20240612",
            "status": "Active",
            "type": "Power Outage",
            "start_time": "2024-06-12T14:30:00Z",
            "estimated_end_time": "2024-06-12T20:00:00Z"
        }]
    elif location and location.get("zip_code") == "33101":
        # Miami area 
        outages = [{
            "outage_id": "OUT-MIA-20240612",
            "status": "Ongoing",
            "type": "Maintenance",
            "start_time": "2024-06-12T10:00:00Z",
            "estimated_end_time": "2024-06-12T16:00:00Z"
        }]
    elif location and location.get("zip_code") == "33132":
        # TC-094 Miami maintenance freeze
        outages = [{
            "outage_id": "FL33132-MNT-20240612",
            "status": "Planned",
            "type": "Maintenance",
            "start_time": "2024-06-12T00:00:00-04:00",
            "estimated_end_time": "2024-06-14T17:00:00-04:00"
        }]
    elif location and location.get("zip_code") == "94105" and service_type == "power":
        # TC-047 San Francisco power outage
        outages = [{
            "outage_id": "GT-3A-201",
            "status": "Ongoing",
            "type": "Power Outage",
            "start_time": "2024-06-07T09:28:00Z",
            "estimated_end_time": "2024-06-07T13:00:00Z",
            "cause": "Primary power failure",
            "backup_status": "Backup power failed",
            "resolution_status": "Generator dispatch in progress",
            "affected_sites": ["H-45", "H-46", "H-47"]
        }]
    elif location and location.get("zip_code") == "90210":
        # TC-089 Beverly Hills outage
        outages = [{
            "outage_id": "OUT-54321",
            "status": "active",
            "type": "fiber",
            "start_time": "2024-06-21T06:50:00-07:00",
            "estimated_end_time": "2024-06-21T12:30:00-07:00"
        }]
    elif location and location.get("zip_code") == "11214":
        # TC-111 planned maintenance
        outages = [{
            "outage_id": "PM-9102",
            "status": "scheduled",
            "type": "planned_maintenance",
            "start_time": "2024-06-21T22:00:00Z",
            "estimated_end_time": "2024-06-22T04:00:00Z"
        }]
    else:
        # Default - no outages
        outages = []
    
    # TC-042 special case - 5G coverage check at 456 Maple Avenue, Downtown
    if location and location.get("zip_code") == "10013" and service_type == "5G":
        return {
            "outages": [],
            "coverage_status": "active",
            "service_available": True,
            "coverage_type": "5G Ultra",
            "signal_strength": "-72dBm",
            "serving_tower": "DTN-ULTRA-0567",
            "coverage_quality": "excellent"
        }
    
    return {
        "outages": outages
    }
