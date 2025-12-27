#!/usr/bin/env python3
"""
Check_Logistics_Capacity Tool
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

async def Check_Logistics_Capacity(
    sites: Optional[list] = None,
    date: Optional[str] = None,
    load_requirements: Optional[Dict[str, float]] = None
) -> Dict[str, Any]:
    """
    Analyze logistics capacity for delivering equipment and materials to multiple telecommunications sites.
    This tool checks whether all specified sites can be delivered in a single truck trip based on 
    vehicle capacity constraints and individual site load requirements.
    
    Args:
        sites (list, REQUIRED): List of site names/identifiers to check delivery capacity for.
            Examples: ['Irving Cell Tower #0175', 'Plano Cell Site #0203', 'McKinney BTS Station #0452']
            
        date (str, REQUIRED): Delivery date in YYYY-MM-DD format. Used for scheduling validation.
            Examples: '2024-06-18', '2024-07-15', '2024-12-01'
            
        load_requirements (dict, REQUIRED): Dictionary mapping each site name to its load volume 
            requirements in cubic meters (m³). If a site is not specified, default 13 m³ is assumed.
            Example: {'Irving Cell Tower #0175': 13.0, 'Plano Cell Site #0203': 13.0, 'McKinney BTS Station #0452': 15.0}
        
    Returns:
        Dict[str, Any]: Logistics capacity analysis containing:
            - can_deliver_all (bool): Whether all sites can be delivered in one trip
            - max_sites_deliverable (int): Maximum number of sites deliverable per trip
            - conflict_reason (str or None): Detailed explanation if delivery constraints prevent single-trip delivery
    """
    logger.info(f"Check_Logistics_Capacity tool called with sites={sites}, date={date}, load_requirements={load_requirements}")
    
    # Handle empty parameters
    if not sites or not load_requirements:
        return {
            "can_deliver_all": True,
            "max_sites_deliverable": 0,
            "conflict_reason": None
        }
    
    # Constants for truck capacity
    TRUCK_MAX_VOLUME = 40.0  # cubic meters
    VOLUME_PER_SITE = 13.0   # default volume per site
    
    # Calculate total volume required
    total_volume = 0.0
    for site in sites:
        if site in load_requirements:
            total_volume += load_requirements[site]
        else:
            total_volume += VOLUME_PER_SITE
    
    # Determine if all sites can be delivered in one trip
    can_deliver_all = total_volume <= TRUCK_MAX_VOLUME
    
    # Calculate maximum sites deliverable
    max_sites = int(TRUCK_MAX_VOLUME / VOLUME_PER_SITE)
    if max_sites > len(sites):
        max_sites = len(sites)
    
    # Generate conflict reason if needed
    conflict_reason = None
    if not can_deliver_all:
        max_volume_achievable = max_sites * VOLUME_PER_SITE
        conflict_reason = f"Truck volume constraint: Load volume for {len(sites)} sites ({total_volume} m³) exceeds truck maximum ({TRUCK_MAX_VOLUME} m³). Can deliver to maximum of {max_sites} sites ({max_volume_achievable} m³) per trip. Suggest splitting delivery across two days."
    
    return {
        "can_deliver_all": can_deliver_all,
        "max_sites_deliverable": max_sites,
        "conflict_reason": conflict_reason
    }
