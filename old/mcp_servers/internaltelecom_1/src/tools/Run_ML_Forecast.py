#!/usr/bin/env python3
"""
Run_ML_Forecast Tool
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

async def Run_ML_Forecast(
    model: Optional[str] = None,
    location: Optional[str] = None,
    historical_months: Optional[int] = None,
    forecast_months: Optional[int] = None
) -> Dict[str, Any]:
    """
    Execute machine learning forecasting models for telecommunications capacity planning, network optimization, and growth prediction.
    This tool provides AI-powered predictive analytics for network demand forecasting, capacity requirement planning, traffic pattern
    analysis, and infrastructure expansion recommendations essential for strategic network planning and resource allocation.
    
    Args:
        model (str, REQUIRED): Type of machine learning forecast model to execute.
            Available model types:
            - 'capacity_forecast': Predicts network capacity requirements and utilization patterns
              Analyzes traffic growth trends, user adoption rates, and infrastructure capacity
              to forecast future demand and identify potential bottlenecks or expansion needs.
            
        location (str, REQUIRED): Geographic location or network identifier for forecast analysis.
            Location format examples:
            - ZIP codes: '80202' (Denver area)
            - Metro areas: 'Dallas', 'Seattle metro area', 'PHX-METRO'
            - Network sites: 'GT-6B-301', 'POP-NYC-113' (Point of Presence locations)
            - Geographic regions: Used to focus forecasting on specific coverage areas
            
        historical_months (int, REQUIRED): Number of historical months of data to use for model training.
            Common values: 12 (one year), 24 (two years)
            Longer historical periods provide more stable trend analysis but may miss recent changes.
            Shorter periods are more responsive to recent trends but may be less statistically reliable.
            
        forecast_months (int, REQUIRED): Number of months to forecast into the future.
            Typical ranges: 3-12 months for tactical planning, 12+ months for strategic planning
            Examples: 3 (quarterly planning), 6 (semi-annual planning), 12 (annual planning)
        
    Returns:
        Dict[str, Any]: Machine learning forecast results containing:
            - forecast (list): List of monthly forecast objects, each containing:
                - month (str): Forecast month in YYYY-MM format
                - predicted_load (float): Predicted capacity utilization or demand value
                  Values may represent:
                  - Utilization percentage (0.0-1.0+ where >1.0 indicates over-capacity)
                  - Absolute load values (e.g., 7400 for traffic volume)
                  - Growth percentages for capacity planning
                - confidence_interval (list): Two-element array [lower_bound, upper_bound] 
                  representing statistical confidence range for the prediction
                - recommendation (str): Actionable business recommendation based on forecast
                  
            Recommendation types include:
            - Capacity monitoring: "Monitor load; no immediate action required."
            - Growth planning: "Monitor growth; plan for augmentation."
            - Infrastructure expansion: "Begin planning for densification. Utilization approaching threshold."
            - Urgent action: "Service degradation likely without densification."
            - Coverage enhancement: Detailed technical recommendations for specific deployments
            - Backhaul analysis: "Evaluate backhaul utilization if concurrent growth persists."
            
            Example response structure:
            {
                "forecast": [
                    {
                        "month": "2024-07",
                        "predicted_load": 0.85,
                        "confidence_interval": [0.87, 0.94],
                        "recommendation": "Monitor capacity, no immediate action required."
                    },
                    {
                        "month": "2024-08",
                        "predicted_load": 0.91,
                        "confidence_interval": [0.89, 0.95],
                        "recommendation": "Begin planning for densification. Utilization approaching threshold."
                    }
                ]
            }
            
            Returns empty dict ({}) for invalid parameter combinations.
    """
    logger.info(f"Run_ML_Forecast tool called with model={model}, location={location}, historical_months={historical_months}, forecast_months={forecast_months}")
    
    # Handle empty parameter case
    if not model and not location and not historical_months and not forecast_months:
        return {}
    
    # TC-075: 80202, 12 months historical, 6 months forecast
    if (model == "capacity_forecast" and 
        normalize_search_term(location) == normalize_search_term("80202") and 
        historical_months == 12 and 
        forecast_months == 6):
        return {
            "forecast": [
                {
                    "month": "2024-07",
                    "predicted_load": 0.85,
                    "confidence_interval": [0.87, 0.94],
                    "recommendation": "Monitor capacity, no immediate action required."
                },
                {
                    "month": "2024-08",
                    "predicted_load": 0.88,
                    "confidence_interval": [0.88, 0.95],
                    "recommendation": "Monitor usage. Prepare for potential intervention."
                },
                {
                    "month": "2024-09",
                    "predicted_load": 0.91,
                    "confidence_interval": [0.89, 0.95],
                    "recommendation": "Begin planning for densification. Utilization approaching threshold."
                },
                {
                    "month": "2024-10",
                    "predicted_load": 1.02,
                    "confidence_interval": [0.97, 1.09],
                    "recommendation": "Forecast indicates a 15% capacity shortfall. Densification required."
                },
                {
                    "month": "2024-11",
                    "predicted_load": 1.1,
                    "confidence_interval": [1.03, 1.15],
                    "recommendation": "Significant over-capacity risk. Immediate action required."
                },
                {
                    "month": "2024-12",
                    "predicted_load": 1.15,
                    "confidence_interval": [1.07, 1.21],
                    "recommendation": "Service degradation likely without densification."
                }
            ]
        }
    
    # TC-029: GT-6B-301, 12 months historical, 3 months forecast
    if (model == "capacity_forecast" and 
        normalize_search_term(location) == normalize_search_term("GT-6B-301") and 
        historical_months == 12 and 
        forecast_months == 3):
        return {
            "forecast": [
                {
                    "month": "2024-07",
                    "predicted_load": 0.68,
                    "confidence_interval": [0.85, 0.94],
                    "recommendation": "Addition of 700MHz band at GT-6B-301 projected to increase coverage radius by 2.3 km, expanding to an estimated 14,000 additional POPs. Recommend monitoring cell load and deploying further small cells if population density exceeds 1,500 per sq km within expanded area. Indoor signal penetration forecasted to improve by approximately +6 dB, based on observed 700MHz propagation characteristics in comparable urban deployments."
                },
                {
                    "month": "2024-08",
                    "predicted_load": 0.71,
                    "confidence_interval": [0.87, 0.95],
                    "recommendation": "Steady growth in user attachment anticipated due to improved coverage; evaluate backhaul utilization if concurrent growth persists."
                },
                {
                    "month": "2024-09",
                    "predicted_load": 0.74,
                    "confidence_interval": [0.86, 0.94],
                    "recommendation": "Monitor quality metrics in expanded area, especially indoor signal in residential and commercial clusters."
                }
            ]
        }
    
    # TC-072: Seattle metro area, 24 months historical, 12 months forecast
    if (model == "capacity_forecast" and 
        normalize_search_term(location) == normalize_search_term("Seattle metro area") and 
        historical_months == 24 and 
        forecast_months == 12):
        return {
            "forecast": [
                {
                    "month": "2024-07",
                    "predicted_load": 198,
                    "confidence_interval": [0.87, 0.93],
                    "recommendation": "Sufficient capacity"
                },
                {
                    "month": "2024-08",
                    "predicted_load": 203,
                    "confidence_interval": [0.86, 0.94],
                    "recommendation": "Sufficient capacity"
                },
                {
                    "month": "2024-09",
                    "predicted_load": 211,
                    "confidence_interval": [0.88, 0.93],
                    "recommendation": "Sufficient capacity"
                },
                {
                    "month": "2024-10",
                    "predicted_load": 219,
                    "confidence_interval": [0.87, 0.92],
                    "recommendation": "Sufficient capacity"
                },
                {
                    "month": "2024-11",
                    "predicted_load": 227,
                    "confidence_interval": [0.86, 0.93],
                    "recommendation": "Sufficient capacity"
                },
                {
                    "month": "2024-12",
                    "predicted_load": 234,
                    "confidence_interval": [0.88, 0.94],
                    "recommendation": "Sufficient capacity"
                },
                {
                    "month": "2025-01",
                    "predicted_load": 248,
                    "confidence_interval": [0.85, 0.92],
                    "recommendation": "Predicted shortfall. Recommend workforce augmentation."
                },
                {
                    "month": "2025-02",
                    "predicted_load": 253,
                    "confidence_interval": [0.87, 0.95],
                    "recommendation": "Predicted shortfall. Recommend workforce augmentation."
                },
                {
                    "month": "2025-03",
                    "predicted_load": 259,
                    "confidence_interval": [0.88, 0.94],
                    "recommendation": "Predicted shortfall. Recommend workforce augmentation."
                },
                {
                    "month": "2025-04",
                    "predicted_load": 263,
                    "confidence_interval": [0.86, 0.92],
                    "recommendation": "Predicted shortfall. Recommend workforce augmentation."
                },
                {
                    "month": "2025-05",
                    "predicted_load": 269,
                    "confidence_interval": [0.85, 0.93],
                    "recommendation": "Predicted shortfall. Recommend workforce augmentation."
                },
                {
                    "month": "2025-06",
                    "predicted_load": 272,
                    "confidence_interval": [0.87, 0.95],
                    "recommendation": "Predicted shortfall. Recommend workforce augmentation."
                }
            ]
        }
    
    # TC-046: H-45, 12 months historical, 6 months forecast
    if (model == "capacity_forecast" and 
        normalize_search_term(location) == normalize_search_term("H-45") and 
        historical_months == 12 and 
        forecast_months == 6):
        return {
            "forecast": [
                {
                    "month": "2024-07",
                    "predicted_load": 85.7,
                    "confidence_interval": [0.89, 0.95],
                    "recommendation": "Maintain dual fiber connectivity to ensure failover capability; projected utilization nearing 87%."
                },
                {
                    "month": "2024-08",
                    "predicted_load": 88.2,
                    "confidence_interval": [0.88, 0.95],
                    "recommendation": "Increase backbone bandwidth and redundant fiber links to support peak demand and resiliency."
                },
                {
                    "month": "2024-09",
                    "predicted_load": 91.3,
                    "confidence_interval": [0.87, 0.95],
                    "recommendation": "Urgently implement secondary fiber path and backup power to eliminate single points of failure at hub site H-45."
                },
                {
                    "month": "2024-10",
                    "predicted_load": 92.9,
                    "confidence_interval": [0.86, 0.95],
                    "recommendation": "Monitor increased load; confirm full redundancy before Q4 peak loads. Consider proactive power backup system checks."
                },
                {
                    "month": "2024-11",
                    "predicted_load": 95.1,
                    "confidence_interval": [0.85, 0.94],
                    "recommendation": "Confirm readiness of both fiber paths and backup power for business continuity. Reassess risk quarterly."
                }
            ]
        }
    
    # TC-050: TelcomHQ, 24 months historical, 6 months forecast (note: only 3 months in response)
    if (model == "capacity_forecast" and 
        normalize_search_term(location) == normalize_search_term("TelcomHQ") and 
        historical_months == 24 and 
        forecast_months == 6):
        return {
            "forecast": [
                {
                    "month": "2024-06",
                    "predicted_load": 2.5,
                    "confidence_interval": [0.88, 0.94],
                    "recommendation": "Increase cyber insurance coverage to $75M; likelihood of severe incident in next 6 months exceeds industry average. Add ransomware rider due to 40% surge in ransomware attempts targeting telecom sector."
                },
                {
                    "month": "2024-07",
                    "predicted_load": 2.8,
                    "confidence_interval": [0.87, 0.93],
                    "recommendation": "Maintain heightened coverage and reinforce endpoint defenses; projected risk remains above industry norm."
                },
                {
                    "month": "2024-08",
                    "predicted_load": 2.6,
                    "confidence_interval": [0.85, 0.92],
                    "recommendation": "Continue elevated coverage, re-assess ransomware rider scope; threat landscape stable but high."
                }
            ]
        }
    
    # TC-036: West-7, 12 months historical, 3 months forecast
    if (model == "capacity_forecast" and 
        normalize_search_term(location) == normalize_search_term("West-7") and 
        historical_months == 12 and 
        forecast_months == 3):
        return {
            "forecast": [
                {
                    "month": "2024-07",
                    "predicted_load": 0.63,
                    "confidence_interval": [0.87, 0.94],
                    "recommendation": "No expected bandwidth bottlenecks on SD-WAN overlay; proceed with migration."
                },
                {
                    "month": "2024-08",
                    "predicted_load": 0.65,
                    "confidence_interval": [0.88, 0.95],
                    "recommendation": "Continue phased rollout; monitor W7-09, W7-17, W7-28 post-hardware refresh."
                },
                {
                    "month": "2024-09",
                    "predicted_load": 0.68,
                    "confidence_interval": [0.86, 0.93],
                    "recommendation": "Sustained performance forecasted; finalize MPLS circuit disconnects."
                }
            ]
        }
    
    # TC-087: POP-NYC-113, 12 months historical, 6 months forecast
    if (model == "capacity_forecast" and 
        normalize_search_term(location) == normalize_search_term("POP-NYC-113") and 
        historical_months == 12 and 
        forecast_months == 6):
        return {
            "forecast": [
                {
                    "month": "2024-07",
                    "predicted_load": 78,
                    "confidence_interval": [0.87, 0.93],
                    "recommendation": "Within capacity"
                },
                {
                    "month": "2024-08",
                    "predicted_load": 81.5,
                    "confidence_interval": [0.86, 0.94],
                    "recommendation": "Within capacity"
                },
                {
                    "month": "2024-09",
                    "predicted_load": 86.2,
                    "confidence_interval": [0.85, 0.95],
                    "recommendation": "Within capacity"
                },
                {
                    "month": "2024-10",
                    "predicted_load": 93.1,
                    "confidence_interval": [0.88, 0.94],
                    "recommendation": "At capacity threshold"
                },
                {
                    "month": "2024-11",
                    "predicted_load": 98.5,
                    "confidence_interval": [0.88, 0.95],
                    "recommendation": "Shortfall expected"
                },
                {
                    "month": "2024-12",
                    "predicted_load": 103,
                    "confidence_interval": [0.87, 0.95],
                    "recommendation": "Shortfall expected"
                }
            ]
        }
    
    # TC-115: DEN-01, 12 months historical, 3 months forecast
    if (model == "capacity_forecast" and 
        normalize_search_term(location) == normalize_search_term("DEN-01") and 
        historical_months == 12 and 
        forecast_months == 3):
        return {
            "forecast": [
                {
                    "month": "2024-07",
                    "predicted_load": 228.5,
                    "confidence_interval": [0.89, 0.94],
                    "recommendation": "Upgrade to Type 2 antenna and radio head to meet 5G demand forecast; recommend action in July to prevent congestion."
                },
                {
                    "month": "2024-08",
                    "predicted_load": 236,
                    "confidence_interval": [0.88, 0.93],
                    "recommendation": "Maintain Type 2 hardware; ongoing 5G deployment required to support predicted user growth."
                },
                {
                    "month": "2024-09",
                    "predicted_load": 242.7,
                    "confidence_interval": [0.87, 0.92],
                    "recommendation": "Continue Type 2 operation; monitor for further traffic increases. No additional immediate upgrade recommended."
                }
            ]
        }
    
    # TC-127: Dallas, 24 months historical, 12 months forecast
    if (model == "capacity_forecast" and 
        normalize_search_term(location) == normalize_search_term("Dallas") and 
        historical_months == 24 and 
        forecast_months == 12):
        return {
            "forecast": [
                {
                    "month": "2024-07",
                    "predicted_load": 7400,
                    "confidence_interval": [0.87, 0.94],
                    "recommendation": "Monitor load; no immediate action."
                },
                {
                    "month": "2024-08",
                    "predicted_load": 7545,
                    "confidence_interval": [0.87, 0.94],
                    "recommendation": "Monitor load; no immediate action."
                },
                {
                    "month": "2024-09",
                    "predicted_load": 7790,
                    "confidence_interval": [0.86, 0.94],
                    "recommendation": "Monitor growth; plan for augmentation."
                },
                {
                    "month": "2024-10",
                    "predicted_load": 8030,
                    "confidence_interval": [0.87, 0.95],
                    "recommendation": "Begin RAN upgrade procurement process."
                },
                {
                    "month": "2024-11",
                    "predicted_load": 8300,
                    "confidence_interval": [0.87, 0.95],
                    "recommendation": "RAN capacity planning phase."
                },
                {
                    "month": "2024-12",
                    "predicted_load": 8540,
                    "confidence_interval": [0.87, 0.95],
                    "recommendation": "Initiate network scaling based on projections."
                },
                {
                    "month": "2025-01",
                    "predicted_load": 8780,
                    "confidence_interval": [0.88, 0.95],
                    "recommendation": "Monitor post-upgrade performance."
                },
                {
                    "month": "2025-02",
                    "predicted_load": 9015,
                    "confidence_interval": [0.88, 0.95],
                    "recommendation": "Monitor network KPIs closely."
                },
                {
                    "month": "2025-03",
                    "predicted_load": 9300,
                    "confidence_interval": [0.88, 0.95],
                    "recommendation": "Upgrade RAN as per planned schedule."
                },
                {
                    "month": "2025-04",
                    "predicted_load": 9530,
                    "confidence_interval": [0.89, 0.95],
                    "recommendation": "Continue scaling and optimize cell allocations."
                },
                {
                    "month": "2025-05",
                    "predicted_load": 9750,
                    "confidence_interval": [0.89, 0.95],
                    "recommendation": "Validate upgraded capacity with load tests."
                },
                {
                    "month": "2025-06",
                    "predicted_load": 10000,
                    "confidence_interval": [0.89, 0.95],
                    "recommendation": "Review next phase upgrade requirements."
                }
            ]
        }
    
    # TC-098: 78745, 36 months historical, 12 months forecast
    if (model == "capacity_forecast" and 
        normalize_search_term(location) == normalize_search_term("78745") and 
        historical_months == 36 and 
        forecast_months == 12):
        return {
            "forecast": [
                {
                    "month": "2024-07",
                    "predicted_load": 320,
                    "confidence_interval": [0.86, 0.94],
                    "recommendation": "Current capacity adequate. Monitor for changes in demand."
                },
                {
                    "month": "2024-08",
                    "predicted_load": 335,
                    "confidence_interval": [0.86, 0.94],
                    "recommendation": "Capacity nearing threshold. Prepare for scaling."
                },
                {
                    "month": "2024-09",
                    "predicted_load": 347,
                    "confidence_interval": [0.85, 0.93],
                    "recommendation": "Add additional splitter capacity in the next quarter."
                },
                {
                    "month": "2024-10",
                    "predicted_load": 359,
                    "confidence_interval": [0.85, 0.93],
                    "recommendation": "Begin installation planning; capacity margin narrowing."
                },
                {
                    "month": "2024-11",
                    "predicted_load": 370,
                    "confidence_interval": [0.85, 0.93],
                    "recommendation": "Projected utilization at 92%. Schedule densification work."
                },
                {
                    "month": "2024-12",
                    "predicted_load": 388,
                    "confidence_interval": [0.87, 0.95],
                    "recommendation": "Utilization will reach splitter limit. Critical to augment soon."
                },
                {
                    "month": "2025-01",
                    "predicted_load": 409,
                    "confidence_interval": [0.88, 0.95],
                    "recommendation": "Capacity exceeded in 8 months. Immediate ordering of Fiber-Splitter-32x units required."
                },
                {
                    "month": "2025-02",
                    "predicted_load": 427,
                    "confidence_interval": [0.88, 0.95],
                    "recommendation": "Shortfall expected. Orders must be fulfilled before this period."
                },
                {
                    "month": "2025-03",
                    "predicted_load": 444,
                    "confidence_interval": [0.88, 0.95],
                    "recommendation": "Densification mandatory to avoid service degradation."
                },
                {
                    "month": "2025-04",
                    "predicted_load": 456,
                    "confidence_interval": [0.88, 0.95],
                    "recommendation": "Shortfall persists. Expedite any pending splitter installations."
                },
                {
                    "month": "2025-05",
                    "predicted_load": 470,
                    "confidence_interval": [0.89, 0.95],
                    "recommendation": "Utilization over 120%. Service impact without augmentation."
                },
                {
                    "month": "2025-06",
                    "predicted_load": 488,
                    "confidence_interval": [0.9, 0.95],
                    "recommendation": "Critical: capacity gap grows. Splitter shortage now urgent."
                }
            ]
        }
    
    # TC-053: North London, 24 months historical, 6 months forecast
    if (model == "capacity_forecast" and 
        normalize_search_term(location) == normalize_search_term("North London") and 
        historical_months == 24 and 
        forecast_months == 6):
        return {
            "forecast": [
                {
                    "month": "2024-07",
                    "predicted_load": 1285.4,
                    "confidence_interval": [0.87, 0.94],
                    "recommendation": "Monitor node utilization closely; minor upgrades may be necessary for Edgewick and Stamford North sites."
                },
                {
                    "month": "2024-08",
                    "predicted_load": 1321.7,
                    "confidence_interval": [0.88, 0.94],
                    "recommendation": "Begin capacity planning for three BTS locations approaching 85% utilization."
                },
                {
                    "month": "2024-09",
                    "predicted_load": 1368.1,
                    "confidence_interval": [0.89, 0.94],
                    "recommendation": "Initiate procurement for backhaul bandwidth upgrades; urgent review required for Northgate facility."
                },
                {
                    "month": "2024-10",
                    "predicted_load": 1434.6,
                    "confidence_interval": [0.88, 0.95],
                    "recommendation": "Proactive upgrades mandatory for BTS#51 (Finchley) and two hub routers by October due to projected overload."
                },
                {
                    "month": "2024-11",
                    "predicted_load": 1499.2,
                    "confidence_interval": [0.86, 0.95],
                    "recommendation": "Expand cooling systems and upgrade DWDM links; risk of packet loss increases above safe threshold."
                },
                {
                    "month": "2024-12",
                    "predicted_load": 1558.7,
                    "confidence_interval": [0.85, 0.94],
                    "recommendation": "Network Operations must schedule engineering work windows for capacity expansion by mid-month."
                }
            ]
        }
    
    # TC-074: Downtown Core, 24 months historical, 12 months forecast
    if (model == "capacity_forecast" and 
        normalize_search_term(location) == normalize_search_term("Downtown Core") and 
        historical_months == 24 and 
        forecast_months == 12):
        return {
            "forecast": [
                {
                    "month": "2024-07",
                    "predicted_load": 62.3,
                    "confidence_interval": [0.87, 0.94],
                    "recommendation": "Maintain current deployment"
                },
                {
                    "month": "2024-08",
                    "predicted_load": 65.2,
                    "confidence_interval": [0.86, 0.93],
                    "recommendation": "Maintain current deployment"
                },
                {
                    "month": "2024-09",
                    "predicted_load": 68.5,
                    "confidence_interval": [0.86, 0.93],
                    "recommendation": "Monitor for growth"
                },
                {
                    "month": "2024-10",
                    "predicted_load": 71.6,
                    "confidence_interval": [0.87, 0.94],
                    "recommendation": "Prepare to add capacity"
                },
                {
                    "month": "2024-11",
                    "predicted_load": 76.8,
                    "confidence_interval": [0.88, 0.95],
                    "recommendation": "Add 20% capacity to meet demand"
                },
                {
                    "month": "2024-12",
                    "predicted_load": 79.9,
                    "confidence_interval": [0.88, 0.95],
                    "recommendation": "Maintain added capacity"
                },
                {
                    "month": "2025-01",
                    "predicted_load": 81.2,
                    "confidence_interval": [0.89, 0.95],
                    "recommendation": "Maintain added capacity"
                },
                {
                    "month": "2025-02",
                    "predicted_load": 83.7,
                    "confidence_interval": [0.89, 0.95],
                    "recommendation": "Maintain added capacity"
                },
                {
                    "month": "2025-03",
                    "predicted_load": 86.5,
                    "confidence_interval": [0.88, 0.94],
                    "recommendation": "Monitor for next scale event"
                },
                {
                    "month": "2025-04",
                    "predicted_load": 89.7,
                    "confidence_interval": [0.88, 0.94],
                    "recommendation": "Monitor for next scale event"
                },
                {
                    "month": "2025-05",
                    "predicted_load": 92.2,
                    "confidence_interval": [0.89, 0.95],
                    "recommendation": "Monitor for next scale event"
                },
                {
                    "month": "2025-06",
                    "predicted_load": 95.8,
                    "confidence_interval": [0.89, 0.95],
                    "recommendation": "Review expansion plan"
                }
            ]
        }
    
    # TC-090: Dallas Metro, 36 months historical, 18 months forecast
    if (model == "capacity_forecast" and 
        normalize_search_term(location) == normalize_search_term("Dallas Metro") and 
        historical_months == 36 and 
        forecast_months == 18):
        return {
            "forecast": [
                {
                    "month": "2024-07",
                    "predicted_load": 62.5,
                    "confidence_interval": [0.89, 0.95],
                    "recommendation": "Monitor"
                },
                {
                    "month": "2024-08",
                    "predicted_load": 64.2,
                    "confidence_interval": [0.87, 0.94],
                    "recommendation": "Monitor"
                },
                {
                    "month": "2024-09",
                    "predicted_load": 66.8,
                    "confidence_interval": [0.86, 0.94],
                    "recommendation": "Monitor"
                },
                {
                    "month": "2024-10",
                    "predicted_load": 70.3,
                    "confidence_interval": [0.87, 0.94],
                    "recommendation": "Monitor"
                },
                {
                    "month": "2024-11",
                    "predicted_load": 73.9,
                    "confidence_interval": [0.88, 0.95],
                    "recommendation": "Prepare Upgrade"
                },
                {
                    "month": "2024-12",
                    "predicted_load": 77.2,
                    "confidence_interval": [0.89, 0.95],
                    "recommendation": "Prepare Upgrade"
                },
                {
                    "month": "2025-01",
                    "predicted_load": 81.5,
                    "confidence_interval": [0.9, 0.95],
                    "recommendation": "Schedule Upgrade"
                },
                {
                    "month": "2025-02",
                    "predicted_load": 84.8,
                    "confidence_interval": [0.91, 0.95],
                    "recommendation": "Schedule Upgrade"
                },
                {
                    "month": "2025-03",
                    "predicted_load": 89.6,
                    "confidence_interval": [0.91, 0.95],
                    "recommendation": "Critical: Upgrade Needed"
                },
                {
                    "month": "2025-04",
                    "predicted_load": 92,
                    "confidence_interval": [0.9, 0.95],
                    "recommendation": "Critical: Upgrade Needed"
                },
                {
                    "month": "2025-05",
                    "predicted_load": 94.7,
                    "confidence_interval": [0.89, 0.94],
                    "recommendation": "Critical: Upgrade Needed"
                },
                {
                    "month": "2025-06",
                    "predicted_load": 97.3,
                    "confidence_interval": [0.88, 0.94],
                    "recommendation": "Critical: Upgrade Needed"
                },
                {
                    "month": "2025-07",
                    "predicted_load": 99.5,
                    "confidence_interval": [0.87, 0.93],
                    "recommendation": "Critical: Upgrade Needed"
                },
                {
                    "month": "2025-08",
                    "predicted_load": 101.2,
                    "confidence_interval": [0.85, 0.92],
                    "recommendation": "Overcapacity if not upgraded"
                },
                {
                    "month": "2025-09",
                    "predicted_load": 104.1,
                    "confidence_interval": [0.85, 0.91],
                    "recommendation": "Overcapacity if not upgraded"
                },
                {
                    "month": "2025-10",
                    "predicted_load": 106.8,
                    "confidence_interval": [0.85, 0.91],
                    "recommendation": "Overcapacity if not upgraded"
                },
                {
                    "month": "2025-11",
                    "predicted_load": 109.5,
                    "confidence_interval": [0.85, 0.91],
                    "recommendation": "Overcapacity if not upgraded"
                },
                {
                    "month": "2025-12",
                    "predicted_load": 112.4,
                    "confidence_interval": [0.85, 0.91],
                    "recommendation": "Overcapacity if not upgraded"
                }
            ]
        }
    
    # TC-030: GT-8A-405, 6 months historical, 1 month forecast
    if (model == "capacity_forecast" and 
        normalize_search_term(location) == normalize_search_term("GT-8A-405") and 
        historical_months == 6 and 
        forecast_months == 1):
        return {
            "forecast": [
                {
                    "month": "2024-07",
                    "predicted_load": 90,
                    "confidence_interval": [0.88, 0.92],
                    "recommendation": "Additional 5G RRU load (+12%) results in total forecasted structural load at 90%. Remains within the safe margin (<90%) for short-term; recommend quarterly review if any further equipment is added. Wind tolerance unchanged at 140mph as per engineering audit."
                }
            ]
        }
    
    # TC-065: PHX-METRO, 12 months historical, 3 months forecast
    if (model == "capacity_forecast" and 
        normalize_search_term(location) == normalize_search_term("PHX-METRO") and 
        historical_months == 12 and 
        forecast_months == 3):
        return {
            "forecast": [
                {
                    "month": "2024-07",
                    "predicted_load": 1220,
                    "confidence_interval": [0.87, 0.94],
                    "recommendation": "Projected 18% increase; monitor utilization and prepare for resource scaling."
                },
                {
                    "month": "2024-08",
                    "predicted_load": 1275,
                    "confidence_interval": [0.86, 0.93],
                    "recommendation": "Load increasing. Recommend initiating phase 1 capacity upgrade."
                },
                {
                    "month": "2024-09",
                    "predicted_load": 1325,
                    "confidence_interval": [0.85, 0.92],
                    "recommendation": "Forecasted 22% overall 3-month load increase. Strongly recommend capacity upgrade to avoid service impact."
                }
            ]
        }
    
    # TC-026: downtown, 6 months historical, 6 months forecast
    if (model == "capacity_forecast" and 
        normalize_search_term(location) == normalize_search_term("downtown") and 
        historical_months == 6 and 
        forecast_months == 6):
        return {
            "forecast": [
                {
                    "month": "2024-07",
                    "predicted_load": 9200,
                    "confidence_interval": [0.88, 0.95],
                    "recommendation": "Monitor network utilization closely as load reaches 85% of total sector capacity. Begin planning for capacity expansion."
                },
                {
                    "month": "2024-08",
                    "predicted_load": 9775,
                    "confidence_interval": [0.87, 0.94],
                    "recommendation": "Upgrade software at main rooftop hubs for enhanced throughput. Initiate site surveys for small cell deployment."
                },
                {
                    "month": "2024-09",
                    "predicted_load": 10250,
                    "confidence_interval": [0.86, 0.94],
                    "recommendation": "Deploy 4 new small cells at high-traffic intersections to handle projected peak hour congestion."
                },
                {
                    "month": "2024-10",
                    "predicted_load": 10900,
                    "confidence_interval": [0.87, 0.95],
                    "recommendation": "Implement carrier aggregation on all downtown macro sites to increase capacity by 15%. Begin permitting for tower expansion."
                },
                {
                    "month": "2024-11",
                    "predicted_load": 11550,
                    "confidence_interval": [0.86, 0.95],
                    "recommendation": "Initiate construction on two new multi-tenant towers on 5th Avenue and Main Street. Order RF equipment for new macro sites."
                },
                {
                    "month": "2024-12",
                    "predicted_load": 12400,
                    "confidence_interval": [0.85, 0.95],
                    "recommendation": "Deploy an additional 4 small cells to supplement capacity in high-density residential areas. Complete carrier aggregation roll-out on all legacy sites."
                }
            ]
        }
    
    # Default case - return empty response for unmatched parameters
    return {
        "forecast": []
    }
