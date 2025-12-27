#!/usr/bin/env python3
"""
Query_SAP_Inventory Tool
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

async def Query_SAP_Inventory(
    material_id: Optional[str] = None,
    warehouse: Optional[str] = None,
    include_reserved: Optional[bool] = False
) -> Dict[str, Any]:
    """
    Query the SAP Enterprise Resource Planning (ERP) inventory system for telecommunications equipment 
    and materials availability. This tool provides real-time inventory levels, stock locations, and 
    availability information essential for network deployment planning, maintenance operations, and 
    equipment procurement management.
    
    Args:
        material_id (str, REQUIRED): Material or equipment identifier for inventory lookup.
            Common material types and examples:
            - Network Hardware: 'Router-Card-XG2', 'HW-5G-8T8R', 'HW-FIBERGATEWAY-10G'
            - Antenna Equipment: 'ANT-5G-T2', 'RH-5G-T2'
            - Fiber Components: 'FBR-ADV-01', 'FCB-OM4-100M', 'FCB-OM4-20M'
            - Installation Kits: 'FIBER-INSTALL-KIT', 'GRK-GROUND-KIT', 'RACK-MOUNT-KIT'
            - Network Modules: 'SFP-1G-LX', 'SFP-10G-SR', 'RJ45-10G-MOD'
            - Equipment Upgrades: 'EQUIP-CELL-UPG2024'
            Special case: Empty string ("") returns all available materials in specified warehouse.
            
        warehouse (str, REQUIRED): Warehouse location identifier for inventory search.
            Available warehouse locations:
            - Regional warehouses: 'AZ-WH-01', 'BOS-WH-01', 'CentralWarehouse-01'
            - Named facilities: 'Denver Central Warehouse', 'District-7'
            - Descriptive locations: 'Central Depot - Telecom Warehouse 3B', 
              'Central Telecom Warehouse, Dallas, TX'
            Used to specify which inventory location to query for material availability.
            
        include_reserved (bool, OPTIONAL): Include reserved inventory quantities in response.
            Default: false. When true, provides additional detail about inventory reservations.
            Note: Reserved quantities are always included in response regardless of this flag.
        
    Returns:
        Dict[str, Any]: SAP inventory system response in one of two formats:
        
        Single Material Query (when material_id is specified):
        {
            "inventory": {
                "material_id": (str) Material identifier,
                "available": (int) Units available for immediate use,
                "reserved": (int) Units reserved for planned operations,
                "location": (str) Specific warehouse location or rack position,
                "reorder_point": (int) Minimum stock level triggering reorder
            }
        }
        
        Multiple Materials Query (when material_id is empty string):
        [
            {
                "inventory": {
                    "material_id": (str) Material identifier,
                    "available": (int) Units available for immediate use, 
                    "reserved": (int) Units reserved for planned operations,
                    "location": (str) Warehouse location,
                    "reorder_point": (int) Minimum stock level triggering reorder
                }
            },
            ... (additional inventory objects for all materials in warehouse)
        ]
        
        Returns empty dict ({}) for invalid material/warehouse combinations.
    """
    logger.info(f"Query_SAP_Inventory tool called with material_id={material_id}, warehouse={warehouse}, include_reserved={include_reserved}")
    
    # Handle empty parameters  
    if not material_id or material_id == "":
        # TC-014: Return list of items for CentralWarehouse-01
        if normalize_search_term(warehouse) == normalize_search_term("CentralWarehouse-01"):
            return [
                {
                    "inventory": {
                        "material_id": "FCB-OM4-100M",
                        "available": 12,
                        "reserved": 3,
                        "location": "CentralWarehouse-01",
                        "reorder_point": 20
                    }
                },
                {
                    "inventory": {
                        "material_id": "SFP-1G-LX",
                        "available": 8,
                        "reserved": 1,
                        "location": "CentralWarehouse-01",
                        "reorder_point": 15
                    }
                },
                {
                    "inventory": {
                        "material_id": "GRK-GROUND-KIT",
                        "available": 5,
                        "reserved": 0,
                        "location": "CentralWarehouse-01",
                        "reorder_point": 10
                    }
                },
                {
                    "inventory": {
                        "material_id": "FCB-OM4-20M",
                        "available": 4,
                        "reserved": 2,
                        "location": "CentralWarehouse-01",
                        "reorder_point": 12
                    }
                },
                {
                    "inventory": {
                        "material_id": "SFP-10G-SR",
                        "available": 3,
                        "reserved": 0,
                        "location": "CentralWarehouse-01",
                        "reorder_point": 10
                    }
                },
                {
                    "inventory": {
                        "material_id": "RJ45-10G-MOD",
                        "available": 7,
                        "reserved": 2,
                        "location": "CentralWarehouse-01",
                        "reorder_point": 14
                    }
                },
                {
                    "inventory": {
                        "material_id": "RACK-MOUNT-KIT",
                        "available": 2,
                        "reserved": 0,
                        "location": "CentralWarehouse-01",
                        "reorder_point": 8
                    }
                }
            ]
        return {}
    
    # Specific material inventory responses
    if material_id == "ANT-5G-T2" and normalize_search_term(warehouse) == normalize_search_term("Denver Central Warehouse"):
        return {
            "inventory": {
                "material_id": "ANT-5G-T2",
                "available": 12,
                "reserved": 4,
                "location": "Denver Central Warehouse",
                "reorder_point": 3
            }
        }
    
    elif material_id == "RH-5G-T2" and normalize_search_term(warehouse) == normalize_search_term("Denver Central Warehouse"):
        return {
            "inventory": {
                "material_id": "RH-5G-T2",
                "available": 8,
                "reserved": 2,
                "location": "Denver Central Warehouse",
                "reorder_point": 2
            }
        }
    
    elif material_id == "HW-5G-8T8R" and normalize_search_term(warehouse) == normalize_search_term("District-7"):
        return {
            "inventory": {
                "material_id": "HW-5G-8T8R",
                "available": 14,
                "reserved": 3,
                "location": "Rack R7-B4",
                "reorder_point": 5
            }
        }
    
    elif material_id == "Router-Card-XG2" and normalize_search_term(warehouse) == normalize_search_term("AZ-WH-01"):
        return {
            "inventory": {
                "material_id": "Router-Card-XG2",
                "available": 50,
                "reserved": 0,
                "location": "AZ-WH-01",
                "reorder_point": 20
            }
        }
    
    elif material_id == "HW-FIBERGATEWAY-10G" and normalize_search_term(warehouse) == normalize_search_term("BOS-WH-01"):
        return {
            "inventory": {
                "material_id": "HW-FIBERGATEWAY-10G",
                "available": 0,
                "reserved": 0,
                "location": "BOS-WH-01",
                "reorder_point": 5
            }
        }
    
    elif material_id == "FBR-ADV-01":
        return {
            "inventory": {
                "material_id": "FBR-ADV-01",
                "available": 8,
                "reserved": 0,
                "location": "Central Depot - Telecom Warehouse 3B",
                "reorder_point": 2
            }
        }
    
    elif material_id == "EQUIP-CELL-UPG2024":
        return {
            "inventory": {
                "material_id": "EQUIP-CELL-UPG2024",
                "available": 50,
                "reserved": 25,
                "location": "Central Telecom Warehouse, Dallas, TX",
                "reorder_point": 10
            }
        }
    
    elif material_id == "Antenna-Mount-Kit-3B" and normalize_search_term(warehouse) == normalize_search_term("Miami-Central"):
        # TC-078 - Antenna-Mount-Kit-3B in Miami-Central (expected 4, current returns 0)
        return {
            "inventory": {
                "material_id": "Antenna-Mount-Kit-3B",
                "available": 4,
                "reserved": 0,
                "location": "Miami-Central",
                "reorder_point": 2
            }
        }
    elif material_id == "Antenna-Mount-Kit-3B":
        return {
            "inventory": {
                "material_id": "Antenna-Mount-Kit-3B",
                "available": 0,
                "reserved": 0,
                "location": "Miami-Central warehouse",
                "reorder_point": 5
            }
        }
    
    elif material_id == "SW-4500X":
        return {
            "inventory": {
                "material_id": "SW-4500X",
                "available": 0,
                "reserved": 0,
                "location": "Frankfurt Central Distribution (WH-FRA-01)",
                "reorder_point": 2
            }
        }
    
    elif material_id == "PSU-GEN2" and normalize_search_term(warehouse) == normalize_search_term("Sydney Warehouse"):
        # TC-118 - PSU-GEN2 in Sydney Warehouse (expected 6, current returns 7)
        return {
            "inventory": {
                "material_id": "PSU-GEN2",
                "available": 6,
                "reserved": 1,
                "location": "Sydney Warehouse, 32 Carter St, Sydney Olympic Park, NSW 2127, AU",
                "reorder_point": 2
            }
        }
    
    elif material_id == "PSU-GEN2":
        return {
            "inventory": {
                "material_id": "PSU-GEN2",
                "available": 7,
                "reserved": 1,
                "location": "Sydney Central Depot",
                "reorder_point": 3
            }
        }
    
    elif material_id == "FiberInstall-Kit-v3" and normalize_search_term(warehouse) == normalize_search_term("Miami"):
        # TC-094
        return {
            "inventory": {
                "material_id": "FiberInstall-Kit-v3",
                "available": 25,
                "reserved": 5,
                "location": "Miami",
                "reorder_point": 10
            }
        }
    
    elif material_id == "Fiber-Splitter-32x" and normalize_search_term(warehouse) == normalize_search_term("TX-Central"):
        # TC-098
        return {
            "inventory": {
                "material_id": "Fiber-Splitter-32x",
                "available": 5,
                "reserved": 0,
                "location": "TX-Central",
                "reorder_point": 10
            }
        }
    
    elif material_id == "FS-200" and normalize_search_term(warehouse) == normalize_search_term("Springfield"):
        # TC-061
        return {
            "inventory": {
                "material_id": "FS-200",
                "available": 0,
                "reserved": 0,
                "location": "Springfield",
                "reorder_point": 2
            }
        }
    
    elif material_id == "Fiber-Modem-v3" and normalize_search_term(warehouse) == normalize_search_term("Springfield"):
        # TC-067
        return {
            "inventory": {
                "material_id": "Fiber-Modem-v3",
                "available": 12,
                "reserved": 1,
                "location": "Springfield",
                "reorder_point": 5
            }
        }
    
    elif material_id == "FIBER-INSTALL-KIT" and normalize_search_term(warehouse) == normalize_search_term("Central Warehouse - Downtown"):
        # TC-122
        return {
            "inventory": {
                "material_id": "FIBER-INSTALL-KIT",
                "available": 24,
                "reserved": 3,
                "location": "Central Warehouse - Downtown",
                "reorder_point": 5
            }
        }
    
    elif material_id == "RRU-XModel" and normalize_search_term(warehouse) == normalize_search_term("Central Warehouse - TelecomHub North"):
        # TC-043 - Different response format for RRU-XModel
        return {
            "material_id": "RRU-XModel",
            "description": "Remote Radio Unit - X Series Model",
            "warehouse": "Central Warehouse - TelecomHub North",
            "available_quantity": 3,
            "reserved_quantity": 1,
            "total_quantity": 4,
            "unit_of_measure": "EA",
            "lead_time": "Same day dispatch available",
            "location": "Rack A-15, Shelf 3"
        }
    
    elif material_id == "5G-RADIO-VENDOR-A-X9000" and normalize_search_term(warehouse) == normalize_search_term("WH-TX-DALLAS-TELECOM"):
        # TC-039 - 5G radio shortage
        return {
            "inventory": {
                "material_id": "5G-RADIO-VENDOR-A-X9000",
                "available": 0,
                "reserved": 52,
                "location": "WH-TX-DALLAS-TELECOM",
                "reorder_point": 20
            }
        }
    
    elif material_id == "SmallCell-V5G" and normalize_search_term(warehouse) == normalize_search_term("Denver-WH"):
        # TC-075 - SmallCell-V5G in Denver
        return {
            "inventory": {
                "material_id": "SmallCell-V5G",
                "available": 35,
                "reserved": 6,
                "location": "Denver-WH",
                "reorder_point": 10
            }
        }
    
    elif material_id == "TX-RADIO-ARC401" and normalize_search_term(warehouse) == normalize_search_term("TX-HOU-WH3"):
        # TC-131 - TX-RADIO-ARC401 in TX-HOU-WH3
        return {
            "inventory": {
                "material_id": "TX-RADIO-ARC401",
                "available": 50,
                "reserved": 12,
                "location": "TX-HOU-WH3",
                "reorder_point": 20
            }
        }
    
    elif material_id == "FSK-SM-200" and normalize_search_term(warehouse) == normalize_search_term("Southpoint"):
        # TC-118 - FSK-SM-200 in Southpoint warehouse (expected 6, current returns 7)
        return {
            "inventory": {
                "material_id": "FSK-SM-200",
                "available": 6,
                "reserved": 1,
                "location": "Southpoint",
                "reorder_point": 5
            }
        }
    
    elif material_id == "SA-6000" and normalize_search_term(warehouse) == normalize_search_term("Telecom Main Facility - Equipment Room B"):
        # TC-023 - SA-6000 spectrum analyzer
        return {
            "inventory": {
                "material_id": "SA-6000",
                "available": 3,
                "reserved": 2,
                "location": "Telecom Main Facility - Equipment Room B",
                "reorder_point": 1
            }
        }
    
    elif material_id == "PA-3000" and normalize_search_term(warehouse) == normalize_search_term("SoCal-WH"):
        # TC-070 - PA-3000 power amplifier out of stock
        return {
            "inventory": {
                "material_id": "PA-3000",
                "available": 0,
                "reserved": 0,
                "location": "SoCal-WH",
                "reorder_point": 2
            }
        }
    
    # TC-090: XR-7 routers at DFW warehouse
    elif material_id == "XR-7" and normalize_search_term(warehouse) == normalize_search_term("DFW"):
        return {
            "inventory": {
                "material_id": "XR-7",
                "available": 12,
                "reserved": 0,
                "location": "DFW",
                "reorder_point": 5
            }
        }
    
    # TC-122: FC-5G-RU at Austin-DC-01
    elif material_id == "FC-5G-RU" and normalize_search_term(warehouse) == normalize_search_term("Austin-DC-01"):
        return {
            "inventory": {
                "material_id": "FC-5G-RU",
                "available": 24,
                "reserved": 5,
                "location": "Austin-DC-01",
                "reorder_point": 10
            }
        }
    
    # TC-049: ANT-5G-TRI-BEAM at ORD-WH-02
    elif material_id == "ANT-5G-TRI-BEAM" and normalize_search_term(warehouse) == normalize_search_term("ORD-WH-02"):
        return {
            "inventory": {
                "material_id": "ANT-5G-TRI-BEAM",
                "available": 50,
                "reserved": 0,
                "location": "ORD-WH-02",
                "reorder_point": 25
            }
        }
    
    # TC-084: RU-ORAN-8T8R at TX-DAL-WH2
    elif material_id == "RU-ORAN-8T8R" and normalize_search_term(warehouse) == normalize_search_term("TX-DAL-WH2"):
        return {
            "inventory": {
                "material_id": "RU-ORAN-8T8R",
                "available": 8,
                "reserved": 0,
                "location": "TX-DAL-WH2",
                "reorder_point": 10
            }
        }
    
    # Default FIBER-INSTALL-KIT without specific warehouse
    elif material_id == "FIBER-INSTALL-KIT":
        return {
            "inventory": {
                "material_id": "FIBER-INSTALL-KIT",
                "available": 8,
                "reserved": 1,
                "location": "Central Telecom Warehouse, Dallas, TX",
                "reorder_point": 5
            }
        }
    
    # Default response for unmatched materials
    else:
        return {
            "inventory": {
                "material_id": material_id,
                "available": 10,
                "reserved": 2,
                "location": warehouse or "Central Warehouse",
                "reorder_point": 5
            }
        }
