#!/usr/bin/env python3
"""
Search_ProductCatalog_Plans Tool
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

async def Search_ProductCatalog_Plans(
    customer_type: Optional[str] = None,
    features: Optional[list] = None,
    region: Optional[str] = None
) -> Dict[str, Any]:
    """
    Search the telecommunications product catalog for service plans matching customer requirements and geographic availability.
    This tool provides access to commercial service offerings, pricing information, feature sets, and regional availability
    essential for sales support, customer service inquiries, plan comparisons, and service provisioning activities.
    
    Args:
        customer_type (str, REQUIRED): Target customer segment for plan search.
            Available customer types:
            - 'enterprise': Large enterprise customers with complex requirements
            - 'business': Small to medium business customers
            - 'residential': Individual and household customers
            Used to filter plans appropriate for specific customer segments and use cases.
            
        features (list, REQUIRED): List of required features and capabilities to search for in service plans.
            Feature categories and examples:
            - Speed Requirements: '10G Fiber', '1 Gbps', '500 Mbps', 'bandwidth>500Mbps'
            - Service Level: 'high SLA', '99.99% uptime', 'Premium', 'Priority'
            - Technology: 'fiber', 'Fiber Connect', 'Unlimited 5G Data'
            - Business Features: 'static IP', 'proactive monitoring', 'managed router'
            - Geographic: 'Boston Metro Region', 'Miami metro coverage', 'Dallas Region'
            - Support: '24/7 support', 'dedicated account manager', 'business support'
            Multiple features can be specified to find plans matching all requirements.
            
        region (str, OPTIONAL): Geographic region for plan availability filtering.
            Supported regions:
            - Major Cities: 'Chicago', 'New York', 'Boston', 'Dallas', 'Miami'
            - Service Areas: Metropolitan regions and coverage zones
            - Special case: Empty string ("") returns plans available in all regions
            Used to filter plans by regional availability and service coverage areas.
        
    Returns:
        Dict[str, Any]: Product catalog search results containing:
            - plans (list): List of matching service plan objects, each containing:
                - id (str): Unique plan identifier (e.g., 'PF-1001', 'PLN-10GFIBER-BIZ-NE')
                - name (str): Marketing name of the service plan
                - price (float): Monthly recurring price in USD
                - features (list): Comprehensive list of plan features and benefits including:
                  - Speed specifications: 'Symmetrical 1Gbps bandwidth', '10 Gigabit Symmetrical Fiber'
                  - SLA guarantees: '99.99% uptime SLA', 'Service Level Agreement (SLA)'
                  - Support levels: '24/7 Priority Business Support', 'Dedicated account manager'
                  - Technical features: 'Static IPv4 Address', 'Advanced DDoS protection'
                  - Equipment: 'Includes managed router', 'Includes FiberGateway-10G router'
                  - Geographic coverage: 'Boston Metro Region', 'Miami area fiber optic'
                  
            Example response structure:
            {
                "plans": [
                    {
                        "id": "PLN-10GFIBER-BIZ-NE",
                        "name": "10G Fiber Connect - Business",
                        "price": 1200,
                        "features": [
                            "10 Gigabit Symmetrical Fiber Internet",
                            "Managed Installation",
                            "SLA: 99.99% Uptime",
                            "24/7 Business Support",
                            "Includes FiberGateway-10G router",
                            "Available Boston Metro Region"
                        ]
                    }
                ]
            }
            
            Returns empty plans list for no matching results or invalid search criteria.
            Plans are filtered by customer type, required features, and regional availability.
    """
    logger.info(f"Search_ProductCatalog_Plans tool called with customer_type={customer_type}, features={features}, region={region}")
    
    # Default values
    if features is None:
        features = []
    
    # TC-095: Business 10G Fiber in Boston
    if (customer_type == "business" and 
        contains_keywords("10G Fiber Boston Metro Region", [feature for feature in features]) and 
        normalize_search_term(region) == normalize_search_term("Boston")):
        return {
            "plans": [
                {
                    "id": "PLN-10GFIBER-BIZ-NE",
                    "name": "10G Fiber Connect - Business",
                    "price": 1200,
                    "features": [
                        "10 Gigabit Symmetrical Fiber Internet",
                        "Managed Installation",
                        "SLA: 99.99% Uptime",
                        "24/7 Business Support",
                        "Includes FiberGateway-10G router",
                        "Available Boston Metro Region"
                    ]
                }
            ]
        }
    
    # TC-124: Business static IP in Miami
    if (customer_type == "business" and 
        contains_keywords(" ".join(features), ["static IP"]) and 
        normalize_search_term(region) == normalize_search_term("Miami")):
        return {
            "plans": [
                {
                    "id": "BP500-MIA",
                    "name": "Business Pro 500",
                    "price": 129.99,
                    "features": [
                        "500 Mbps symmetric speed",
                        "Static IPv4 Address included",
                        "24/7 Business Support",
                        "Priority repair",
                        "Miami metro coverage",
                        "No data caps"
                    ]
                },
                {
                    "id": "BGF1000-MIA",
                    "name": "Business Gigafiber",
                    "price": 199.99,
                    "features": [
                        "1000 Mbps symmetric speed",
                        "Static IPv4 and IPv6 Address options",
                        "Dedicated account manager",
                        "Miami area fiber optic",
                        "Service Level Agreement (SLA)",
                        "Advanced DDoS protection"
                    ]
                }
            ]
        }
    
    # TC-105: Business fiber >500Mbps in Dallas
    if (customer_type == "business" and 
        contains_keywords(" ".join(features), ["fiber"]) and 
        contains_keywords(" ".join(features), ["bandwidth>500Mbps"]) and 
        normalize_search_term(region) == normalize_search_term("Dallas")):
        return {
            "plans": [
                {
                    "id": "BIZFIB-1G-DAL",
                    "name": "Business Fiber 1G",
                    "price": 399.99,
                    "features": [
                        "Symmetrical 1Gbps bandwidth",
                        "99.99% uptime SLA",
                        "24/7 Priority Business Support",
                        "Static IPv4 Address",
                        "Dallas Region"
                    ]
                },
                {
                    "id": "BIZFIB-2.5G-DAL",
                    "name": "Business Fiber 2.5G",
                    "price": 699.99,
                    "features": [
                        "Symmetrical 2.5Gbps bandwidth",
                        "99.99% uptime SLA",
                        "24/7 Priority Business Support",
                        "5 Static IPv4 Addresses",
                        "Dallas Region"
                    ]
                }
            ]
        }
    
    # TC-097: Enterprise high SLA + proactive monitoring (empty region)
    if (customer_type == "enterprise" and 
        contains_keywords(" ".join(features), ["high SLA", "SLA"]) and 
        contains_keywords(" ".join(features), ["proactive monitoring", "monitoring"]) and 
        normalize_search_term(region) == normalize_search_term("")):
        return {
            "plans": [
                {
                    "id": "PF-1001",
                    "name": "Platinum Fiber",
                    "price": 3200,
                    "features": [
                        "99.99% uptime SLA",
                        "Proactive network monitoring",
                        "24/7 NOC support",
                        "Guaranteed jitter <2ms",
                        "Priority restoration",
                        "Dedicated account manager"
                    ]
                },
                {
                    "id": "EF-950",
                    "name": "Enterprise Fiber Max",
                    "price": 2500,
                    "features": [
                        "99.95% uptime SLA",
                        "Network health analytics dashboard",
                        "Incident response within 30 minutes",
                        "Jitter <3ms guarantee"
                    ]
                }
            ]
        }
    
    # TC-113: Business fiber + promotion (no region specified)
    if (customer_type == "business" and 
        contains_keywords(" ".join(features), ["fiber"]) and
        contains_keywords(" ".join(features), ["promotion"]) and
        region is None):
        return {
            "plans": [
                {
                    "id": "PLAN-BIZ-FIBER-1G-2024",
                    "name": "Business Fiber 1G",
                    "price": 400,
                    "features": [
                        "1 Gbps symmetric speeds",
                        "Unlimited data",
                        "Priority business support",
                        "Static IP available",
                        "Includes managed router"
                    ]
                },
                {
                    "id": "PLAN-BIZ-FIBER-500M-2024",
                    "name": "Business Fiber 500M",
                    "price": 350,
                    "features": [
                        "500 Mbps symmetric speeds",
                        "2 TB monthly data cap",
                        "Business support",
                        "Static IP available"
                    ]
                }
            ]
        }
    
    # TC-088: Residential low latency in Boston
    if (customer_type == "residential" and 
        contains_keywords(" ".join(features), ["low latency", "latency"]) and 
        normalize_search_term(region) == normalize_search_term("Boston")):
        return {
            "plans": [
                {
                    "id": "RES-BOS-ULT1000",
                    "name": "Fiber Ultimate",
                    "price": 120,
                    "features": [
                        "1 Gbps symmetric speeds",
                        "Ultra low latency gaming",
                        "Priority bandwidth allocation",
                        "Free modem and router",
                        "No data caps"
                    ]
                }
            ]
        }
    
    # TC-058: Business Unlimited 5G Data in Chicago
    if (customer_type == "business" and 
        contains_keywords(" ".join(features), ["Unlimited 5G Data", "5G", "unlimited"]) and 
        normalize_search_term(region) == normalize_search_term("Chicago")):
        return {
            "plans": [
                {
                    "id": "plan_biz5g_unltd_01",
                    "name": "Business Unlimited 5G",
                    "price": 89.99,
                    "features": [
                        "Unlimited 5G Data",
                        "Nationwide 5G Coverage",
                        "Premium Data Speeds",
                        "Mobile Hotspot Included",
                        "Chicago Region Support"
                    ]
                },
                {
                    "id": "plan_entpro5g_unltd_07",
                    "name": "EnterprisePro5G",
                    "price": 129.99,
                    "features": [
                        "Unlimited 5G Data",
                        "Prioritized Business Traffic",
                        "Dedicated Account Manager",
                        "Premium 5G Network Access",
                        "Mobile Hotspot Unlimited",
                        "Chicago Regional SLA"
                    ]
                }
            ]
        }
    
    # TC-076: Enterprise Gigabit Pro global - return only Gigabit Pro plan
    if (customer_type == "enterprise" and 
        contains_keywords(" ".join(features), ["Gigabit Pro", "gigabit"]) and 
        normalize_search_term(region) == normalize_search_term("global")):
        return {
            "plans": [
                {
                    "id": "ENT-GP-2024",
                    "name": "Gigabit Pro",
                    "price": 2300,
                    "features": [
                        "1Gbps symmetrical speed",
                        "24/7 enterprise support",
                        "99.99% SLA",
                        "Static IP addresses"
                    ]
                }
            ]
        }
    
    # TC-087: Enterprise Premium 10G Fiber in New York
    if (customer_type == "enterprise" and 
        contains_keywords(" ".join(features), ["Premium 10G Fiber", "10G", "fiber"]) and 
        normalize_search_term(region) == normalize_search_term("New York")):
        return {
            "plans": [
                {
                    "id": "NYC-ENT-P10G-2024",
                    "name": "Premium 10G Fiber",
                    "price": 1850,
                    "features": [
                        "10Gbps symmetric dedicated fiber",
                        "99.99% SLA uptime",
                        "24/7 NOC support",
                        "Advanced DDoS protection",
                        "Dual-route failover",
                        "Rapid install for enterprise zones",
                        "Available at all NYC POPs including POP-NYC-113",
                        "Enterprise-class end-to-end monitoring",
                        "Service credits for missed SLAs"
                    ]
                }
            ]
        }
    
    # Default fallback for no match
    return {"plans": []}
