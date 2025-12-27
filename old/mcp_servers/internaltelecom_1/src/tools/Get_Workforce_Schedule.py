#!/usr/bin/env python3
"""
Get_Workforce_Schedule Tool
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

async def Get_Workforce_Schedule(
    employee_id: Optional[str] = None,
    date_range: Optional[Dict[str, str]] = None,
    location: Optional[str] = None
) -> Dict[str, Any]:
    """
    Retrieve workforce scheduling information including employee assignments, shift details, and coverage analysis.
    This tool provides access to employee schedules, available time slots, work assignments, and staffing information
    across retail stores, field operations, and network operations centers. Essential for workforce planning,
    scheduling coordination, and resource allocation management.
    
    Args:
        employee_id (str, OPTIONAL): Specific employee identifier to query schedule for.
            Examples: 'EMP-801', 'EMP-805', 'NA-1002', 'EMP-7823', 'NOC-4521'
            When provided, returns schedule information for that specific employee.
            When omitted, returns general scheduling information based on other filters.
            
        date_range (dict, REQUIRED): Time period for schedule query.
            REQUIRED keys: 'start' and 'end' in YYYY-MM-DD format.
            Examples: {'start': '2024-06-24', 'end': '2024-06-30'}, 
                     {'start': '2024-06-10', 'end': '2024-06-16'},
                     {'start': '2025-01-08', 'end': '2025-01-10'}
            Used to filter schedule data within the specified time window.
            
        location (str, OPTIONAL): Location filter for schedule queries.
            Location types and examples:
            - Network Operations Centers: 'NOC'
            - Work sites: '789 Tech Park Drive'
            - Facility addresses: Specific street addresses for installation sites
            Used to filter schedules by work location or department.
        
    Returns:
        Dict[str, Any]: Workforce schedule response in one of three formats:
        
        Employee List Format (general employee queries):
        {
            "employees": [
                {
                    "id": (str) Employee identifier,
                    "name": (str) Employee full name,
                    "department": (str, optional) Department assignment,
                    "role": (str, optional) Job role or position,
                    "position": (str, optional) Specific position title
                }
            ]
        }
        
        Schedule Slots Format (location-based availability):
        {
            "slots": [
                {
                    "date": (str) Schedule date in YYYY-MM-DD format,
                    "start_time": (str) Start time in HH:MM format,
                    "end_time": (str) End time in HH:MM format,
                    "crew": (str) Assigned crew identifier,
                    "location": (str) Work location address,
                    "job_type": (str) Type of work to be performed,
                    "status": (str) Slot availability status
                }
            ]
        }
        
        Shift Details Format (specific shift information):
        {
            "shifts": [
                {
                    "date": (str) Shift date in YYYY-MM-DD format,
                    "shift": (str) Shift time range in HH:MM-HH:MM format,
                    "role": (str) Employee role during shift,
                    "employee": {
                        "id": (str) Employee identifier,
                        "name": (str) Employee name
                    }
                }
            ]
        }
        
        Returns empty dict ({}) for invalid parameter combinations.
    """
    logger.info(f"Get_Workforce_Schedule called with employee_id={employee_id}, date_range={date_range}, location={location}")
    
    # Handle empty parameters
    if not employee_id and not date_range and not location:
        return {}
    
    # TC-056: date_range 2024-06-24 to 2024-06-30 with location NOC
    if (date_range and 
        date_range.get("start") == "2024-06-24" and 
        date_range.get("end") == "2024-06-30" and 
        normalize_search_term(location) == normalize_search_term("NOC")):
        return {
            "employees": [
                {
                    "id": "EMP-801",
                    "name": "Donald Trump",
                    "department": "NOC",
                    "role": "NOC Analyst"
                },
                {
                    "id": "EMP-805",
                    "name": "Elon Musk",
                    "department": "NOC",
                    "role": "NOC Analyst"
                }
            ]
        }
    
    # TC-013: location 789 Tech Park Drive with date range 2024-06-10 to 2024-06-16
    if (normalize_search_term(location) == normalize_search_term("789 Tech Park Drive") and 
        date_range and 
        date_range.get("start") == "2024-06-10" and 
        date_range.get("end") == "2024-06-16"):
        return {
            "slots": [
                {
                    "date": "2024-06-11",
                    "start_time": "09:00",
                    "end_time": "12:00",
                    "crew": "FT-Alpha",
                    "location": "789 Tech Park Drive",
                    "job_type": "Fiber Installation",
                    "status": "available"
                },
                {
                    "date": "2024-06-12",
                    "start_time": "14:00",
                    "end_time": "17:00",
                    "crew": "FT-Alpha",
                    "location": "789 Tech Park Drive",
                    "job_type": "Fiber Installation",
                    "status": "available"
                },
                {
                    "date": "2024-06-14",
                    "start_time": "10:00",
                    "end_time": "13:00",
                    "crew": "FT-Alpha",
                    "location": "789 Tech Park Drive",
                    "job_type": "Fiber Installation",
                    "status": "available"
                }
            ]
        }
    
    # TC-022: date_range 2025-01-08 to 2025-01-10 (no location)
    if (date_range and 
        date_range.get("start") == "2025-01-08" and 
        date_range.get("end") == "2025-01-10" and 
        not location):
        return {
            "employees": [
                {
                    "id": "EMP-7823",
                    "name": "Jessica Tran"
                },
                {
                    "id": "EMP-9012",
                    "name": "Mark Feldman"
                },
                {
                    "id": "EMP-6234",
                    "name": "Priya Dhawan"
                }
            ]
        }
    
    # TC-073: date_range 2024-06-24 to 2024-06-30 (no location)
    if (date_range and 
        date_range.get("start") == "2024-06-24" and 
        date_range.get("end") == "2024-06-30" and 
        not location):
        return {
            "employees": [
                {
                    "id": "NA-1002",
                    "name": "Priya Menon",
                    "position": "Level 3 Network Analyst"
                },
                {
                    "id": "NA-1016",
                    "name": "James Chen",
                    "position": "Level 3 Network Analyst"
                },
                {
                    "id": "NA-1024",
                    "name": "Carlos Gutierrez",
                    "position": "Level 3 Network Analyst"
                },
                {
                    "id": "NA-1043",
                    "name": "Fatima Al-Farsi",
                    "position": "Level 3 Network Analyst"
                },
                {
                    "id": "NA-1051",
                    "name": "John Smith",
                    "position": "Level 2 Network Analyst"
                },
                {
                    "id": "NA-1067",
                    "name": "Sarah Johnson",
                    "position": "Network Engineer"
                }
            ]
        }
    
    # TC-079: date_range 2024-06-13 to 2024-06-13
    if (date_range and 
        date_range.get("start") == "2024-06-13" and 
        date_range.get("end") == "2024-06-13"):
        return {
            "shifts": [
                {
                    "date": "2024-06-13",
                    "shift": "00:00-08:00",
                    "role": "L3 NOC",
                    "employee": {
                        "id": "NOC-4521",
                        "name": "Chuck Norris"
                    }
                }
            ]
        }
    
    # TC-081: employee_id 88421 with date_range 2024-06-17 to 2024-06-24
    if (employee_id == "88421" and 
        date_range and 
        date_range.get("start") == "2024-06-17" and 
        date_range.get("end") == "2024-06-24"):
        return {
            "schedule": [
                {
                    "date": "2024-06-18",
                    "shift": "07:00-16:00",
                    "site": "GT-5A-201",
                    "location": {
                        "lat": 34.05218,
                        "lon": -118.24369
                    },
                    "task": "Tower Maintenance",
                    "details": {
                        "tower_id": "GT-5A-201",
                        "work_type": "Annual Inspection and Cabling",
                        "safety_requirements": [
                            "Tower Climbing Certification",
                            "RF Safety"
                        ]
                    }
                },
                {
                    "date": "2024-06-20",
                    "shift": "08:00-17:00",
                    "site": "LA-Central",
                    "location": {
                        "lat": 34.05044,
                        "lon": -118.25501
                    },
                    "task": "Warehouse Inventory",
                    "details": {
                        "section": "Telecom Spare Parts",
                        "special_notes": None
                    }
                }
            ]
        }
    
    # TC-106: date_range 2024-06-22 to 2024-06-23
    if (date_range and 
        date_range.get("start") == "2024-06-22" and 
        date_range.get("end") == "2024-06-23"):
        return {
            "schedule": [
                {
                    "date": "2024-06-22",
                    "shift": "07:00-19:00",
                    "site": "NOC-MAIN",
                    "location": {
                        "lat": 40.7128,
                        "lon": -74.006
                    },
                    "task": "Network Operations Center - Level 2",
                    "details": {
                        "tower_id": "NOC-MAIN",
                        "work_type": "Network Monitoring",
                        "safety_requirements": [
                            "NOC Tier 2"
                        ]
                    }
                }
            ]
        }
    
    # TC-086: date_range 2024-06-08 to 2024-06-09 with location downtown core
    if (date_range and 
        date_range.get("start") == "2024-06-08" and 
        date_range.get("end") == "2024-06-09" and 
        normalize_search_term(location) == normalize_search_term("downtown core")):
        return {
            "employees": [
                {
                    "id": "T0285",
                    "name": "Morgan Li",
                    "skills": [
                        "Level 3",
                        "RF Engineering",
                        "Site Survey",
                        "Network Optimization"
                    ],
                    "certifications": [
                        {
                            "name": "RF Engineering",
                            "expiry": "2026-03-15"
                        },
                        {
                            "name": "First Aid",
                            "expiry": "2025-08-01"
                        }
                    ]
                }
            ]
        }
    
    # TC-112: date_range 2024-06-08 to 2024-06-08 with location Atlanta Metro Area
    if (date_range and 
        date_range.get("start") == "2024-06-08" and 
        date_range.get("end") == "2024-06-08" and 
        normalize_search_term(location) == normalize_search_term("Atlanta Metro Area")):
        return {
            "schedule": [
                {
                    "date": "2024-06-08",
                    "shift": "07:00-16:00",
                    "site": "ATL-Metro",
                    "location": {
                        "lat": 33.749,
                        "lon": -84.388
                    },
                    "task": "Level 3 Fiber Tech Coverage",
                    "details": {
                        "required_positions": 3,
                        "filled_positions": 2,
                        "gap": 1
                    }
                }
            ]
        }
    
    # Default fallback for unmatched parameters
    return {
        "employees": [
            {
                "id": "NA-1002",
                "name": "Priya Menon"
            },
            {
                "id": "NA-1016",
                "name": "James Chen"
            }
        ]
    }
