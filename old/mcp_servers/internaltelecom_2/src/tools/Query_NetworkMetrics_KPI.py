#!/usr/bin/env python3
"""
Query_NetworkMetrics_KPI Tool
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

async def Query_NetworkMetrics_KPI(
    customer_id: Optional[str] = None,
    metrics: Optional[list] = None,
    period: Optional[str] = None
) -> Dict[str, Any]:
    """
    Query network performance metrics and Key Performance Indicators (KPIs) for comprehensive service quality analysis.
    This tool provides real-time and historical network performance data, SLA compliance metrics, and operational KPIs
    essential for network monitoring, customer service quality assessment, troubleshooting, and performance reporting.
    
    Args:
        customer_id (str, REQUIRED): Customer account identifier for metric analysis.
            Supported customer ID formats:
            - Enterprise customers: 'C-101-A', 'enterprise-47526'
            - Standard customers: 'EC-6077', 'CUST-8819'
            - Gaming services: 'greentel-gaming-services'
            - Business accounts: Various alphanumeric formats
            Used to filter network performance data for specific customer connections and services.
            
        metrics (list, REQUIRED): List of network performance metrics to retrieve.
            Available metric types:
            - 'latency': Network latency/delay measurement in milliseconds
            - 'packet_loss': Packet loss percentage during transmission
            - 'jitter': Network jitter/variation in milliseconds
            - 'uptime': Service availability/uptime percentage
            - 'throughput': Data throughput capacity (when available)
            - 'error_rate': Error rate percentage (when available)
            Example: ['latency', 'packet_loss', 'jitter', 'uptime'] for comprehensive analysis
            
        period (str, REQUIRED): Time period for metrics collection and analysis.
            Supported period formats:
            - Relative periods: 'last_24h', 'last_30_days', 'last_quarter', 'last_7d', '3h', 'last month'
            - Monthly periods: '2024-06', '2024-05', '2024-04'
            - Quarterly periods: 'Q4-2023'
            - ISO date ranges: '2024-06-11T00:00:00Z/2024-06-12T12:00:00Z'
            - Date ranges: '2023-10-01/2023-10-31', '2024-04-01/2024-06-30'
            - Special periods: 'since_activation' (metrics since service activation)
        
    Returns:
        Dict[str, Any]: Network metrics and KPI response containing:
            - metrics (list): List of metric objects, each containing:
                - name (str): Metric name ('latency', 'packet_loss', 'jitter', 'uptime')
                - value (float): Measured metric value
                - unit (str): Unit of measurement ('ms', '%', 'percent', 'hours')
                - sla_target (float): Service Level Agreement target value
                - compliant (bool): Whether metric meets SLA requirements
                - threshold (float, optional): Performance threshold for comparison
                - status (str, optional): Performance status ('critical', 'warning', 'ok')
            
            Additional fields may include:
            - evaluation_period (str): Time period for metrics evaluation
            - report_url (str): Link to detailed performance report
            - latency_degraded_period_hours (int): Extended latency degradation analysis
            
            Example response structure:
            {
                "metrics": [
                    {
                        "name": "latency",
                        "value": 17.2,
                        "unit": "ms", 
                        "sla_target": 30,
                        "compliant": true
                    },
                    {
                        "name": "packet_loss",
                        "value": 0.12,
                        "unit": "%",
                        "sla_target": 0.5,
                        "compliant": true
                    }
                ]
            }
            
            Returns empty dict ({}) for invalid customer/metric combinations.
    """
    logger.info(f"Query_NetworkMetrics_KPI tool called with customer_id={customer_id}, metrics={metrics}, period={period}")
    
    # Handle empty parameters
    if not customer_id and not metrics and not period:
        return {}
    
    # TC-032: enterprise-47526 with full metrics for 2024-06-11T00:00:00Z/2024-06-12T12:00:00Z
    if (customer_id == "enterprise-47526" and 
        metrics == ["latency", "packet_loss", "jitter", "uptime"] and 
        period == "2024-06-11T00:00:00Z/2024-06-12T12:00:00Z"):
        return {
            "metrics": [
                {
                    "name": "latency",
                    "value": 17.2,
                    "unit": "ms",
                    "sla_target": 30,
                    "compliant": True
                },
                {
                    "name": "packet_loss",
                    "value": 0.12,
                    "unit": "%",
                    "sla_target": 0.5,
                    "compliant": True
                },
                {
                    "name": "jitter",
                    "value": 35.6,
                    "unit": "ms",
                    "sla_target": 25,
                    "compliant": False
                },
                {
                    "name": "uptime",
                    "value": 99.998,
                    "unit": "%",
                    "sla_target": 99.99,
                    "compliant": True
                }
            ]
        }
    
    # TC-077: C-101-A with full metrics for 2024-06
    if (customer_id == "C-101-A" and 
        metrics == ["latency", "packet_loss", "jitter", "uptime"] and 
        period == "2024-06"):
        return {
            "metrics": [
                {
                    "name": "latency",
                    "value": 95.2,
                    "unit": "ms",
                    "sla_target": 50,
                    "compliant": False
                },
                {
                    "name": "latency_degraded_period_hours",
                    "value": 4,
                    "unit": "hours",
                    "sla_target": 0,
                    "compliant": False
                },
                {
                    "name": "packet_loss",
                    "value": 0.2,
                    "unit": "%",
                    "sla_target": 0.1,
                    "compliant": True
                },
                {
                    "name": "jitter",
                    "value": 3.4,
                    "unit": "ms",
                    "sla_target": 5,
                    "compliant": True
                },
                {
                    "name": "uptime",
                    "value": 99.95,
                    "unit": "%",
                    "sla_target": 99.99,
                    "compliant": False
                }
            ],
            "report_url": "https://portal.telecomxnet.com/reports/sla/C-101-A/2024-06"
        }
    
    # TC-111: EC-6077 with full metrics for last_24h
    if (customer_id == "EC-6077" and 
        metrics == ["latency", "packet_loss", "jitter", "uptime"] and 
        period == "last_24h"):
        return {
            "metrics": [
                {
                    "name": "latency",
                    "value": 15,
                    "unit": "ms",
                    "sla_target": 25,
                    "compliant": True
                },
                {
                    "name": "packet_loss",
                    "value": 0.01,
                    "unit": "%",
                    "sla_target": 0.1,
                    "compliant": True
                },
                {
                    "name": "jitter",
                    "value": 2.1,
                    "unit": "ms",
                    "sla_target": 5,
                    "compliant": True
                },
                {
                    "name": "uptime",
                    "value": 99.98,
                    "unit": "%",
                    "sla_target": 99.95,
                    "compliant": True
                }
            ]
        }
    
    # TC-089: CUST-8819 with full metrics for 3h (outage scenario)
    if (customer_id == "CUST-8819" and 
        metrics == ["latency", "packet_loss", "jitter", "uptime"] and 
        period == "3h"):
        return {
            "metrics": [
                {
                    "name": "latency",
                    "value": 0,
                    "unit": "ms",
                    "sla_target": 30,
                    "compliant": False
                },
                {
                    "name": "packet_loss",
                    "value": 100,
                    "unit": "%",
                    "sla_target": 1,
                    "compliant": False
                },
                {
                    "name": "jitter",
                    "value": 0,
                    "unit": "ms",
                    "sla_target": 5,
                    "compliant": False
                },
                {
                    "name": "uptime",
                    "value": 0,
                    "unit": "%",
                    "sla_target": 99.9,
                    "compliant": False
                }
            ]
        }
    
    # TC-088: CUST-TEST-02110 with full metrics for last_30_days
    if (customer_id == "CUST-TEST-02110" and 
        metrics == ["latency", "packet_loss", "jitter", "uptime"] and 
        period == "last_30_days"):
        return {
            "metrics": [
                {
                    "name": "latency",
                    "value": 14,
                    "unit": "ms",
                    "sla_target": 25,
                    "compliant": True
                },
                {
                    "name": "packet_loss",
                    "value": 0.01,
                    "unit": "%",
                    "sla_target": 0.1,
                    "compliant": True
                },
                {
                    "name": "jitter",
                    "value": 2.1,
                    "unit": "ms",
                    "sla_target": 5,
                    "compliant": True
                },
                {
                    "name": "uptime",
                    "value": 99.99,
                    "unit": "%",
                    "sla_target": 99.95,
                    "compliant": True
                }
            ]
        }
    
    # TC-037: BR-EAST-01 with full metrics for 2024-06-15T03:00:00Z/2024-06-15T03:30:00Z
    if (customer_id == "BR-EAST-01" and 
        metrics == ["latency", "packet_loss", "jitter", "uptime"] and 
        period == "2024-06-15T03:00:00Z/2024-06-15T03:30:00Z"):
        return {
            "metrics": [
                {
                    "name": "latency",
                    "value": 215.7,
                    "unit": "ms",
                    "sla_target": 80,
                    "compliant": False
                },
                {
                    "name": "packet_loss",
                    "value": 4.3,
                    "unit": "%",
                    "sla_target": 0.1,
                    "compliant": False
                },
                {
                    "name": "jitter",
                    "value": 67.2,
                    "unit": "ms",
                    "sla_target": 10,
                    "compliant": False
                },
                {
                    "name": "uptime",
                    "value": 99.98,
                    "unit": "%",
                    "sla_target": 99.99,
                    "compliant": False
                }
            ]
        }
    
    # TC-107: EC-12345 with full metrics for 2024-05
    if (customer_id == "EC-12345" and 
        metrics == ["latency", "packet_loss", "jitter", "uptime"] and 
        period == "2024-05"):
        return {
            "metrics": [
                {
                    "name": "latency",
                    "value": 12.3,
                    "unit": "ms",
                    "sla_target": 20,
                    "compliant": True
                },
                {
                    "name": "packet_loss",
                    "value": 0.06,
                    "unit": "%",
                    "sla_target": 0.1,
                    "compliant": True
                },
                {
                    "name": "jitter",
                    "value": 2.1,
                    "unit": "ms",
                    "sla_target": 5,
                    "compliant": True
                },
                {
                    "name": "uptime",
                    "value": 99.995,
                    "unit": "%",
                    "sla_target": 99.99,
                    "compliant": True
                }
            ]
        }
    
    # TC-040: greentel-gaming-services with full metrics for last_30_days
    if (customer_id == "greentel-gaming-services" and 
        metrics == ["latency", "packet_loss", "jitter", "uptime"] and 
        period == "last_30_days"):
        return {
            "metrics": [
                {
                    "name": "latency",
                    "value": 18,
                    "unit": "ms",
                    "sla_target": 20,
                    "compliant": True
                },
                {
                    "name": "packet_loss",
                    "value": 0.2,
                    "unit": "%",
                    "sla_target": 0.5,
                    "compliant": True
                },
                {
                    "name": "jitter",
                    "value": 2.4,
                    "unit": "ms",
                    "sla_target": 3,
                    "compliant": True
                },
                {
                    "name": "uptime",
                    "value": 99.98,
                    "unit": "%",
                    "sla_target": 99.95,
                    "compliant": True
                }
            ]
        }
    
    # TC-062: CUST-4321 with uptime only for "last 30 days" (different format)
    if (customer_id == "CUST-4321" and 
        metrics == ["uptime"] and 
        period == "last 30 days"):
        return {
            "metrics": {
                "uptime": 99.98,
                "period": "last 30 days",
                "sla_compliant": True
            }
        }
    
    # TC-092: 5G-CHI-12 with full metrics for since_activation (uses kpis format)
    if (customer_id == "5G-CHI-12" and 
        metrics == ["latency", "packet_loss", "jitter", "uptime"] and 
        period == "since_activation"):
        return {
            "kpis": [
                {
                    "metric": "packet_loss",
                    "value": 45,
                    "unit": "percent",
                    "threshold": 2,
                    "status": "critical"
                },
                {
                    "metric": "latency",
                    "value": 125,
                    "unit": "ms",
                    "threshold": 50,
                    "status": "warning"
                },
                {
                    "metric": "jitter",
                    "value": 35,
                    "unit": "ms",
                    "threshold": 20,
                    "status": "warning"
                },
                {
                    "metric": "uptime",
                    "value": 98.2,
                    "unit": "percent",
                    "threshold": 99.9,
                    "status": "warning"
                }
            ],
            "evaluation_period": "2024-06-11T08:00:00Z to 2024-06-12T14:00:00Z"
        }
    
    # TC-048: EC-5678 with full metrics for 2024-04-01/2024-06-30
    if (customer_id == "EC-5678" and 
        metrics == ["latency", "packet_loss", "jitter", "uptime"] and 
        period == "2024-04-01/2024-06-30"):
        return {
            "metrics": [
                {
                    "name": "uptime",
                    "value": 99.97,
                    "unit": "percent",
                    "sla_target": 99.95,
                    "compliant": True
                },
                {
                    "name": "latency",
                    "value": 18.4,
                    "unit": "ms",
                    "sla_target": 30,
                    "compliant": True
                },
                {
                    "name": "packet_loss",
                    "value": 0.001,
                    "unit": "percent",
                    "sla_target": 0.05,
                    "compliant": True
                },
                {
                    "name": "jitter",
                    "value": 2.7,
                    "unit": "ms",
                    "sla_target": 5,
                    "compliant": True
                }
            ]
        }
    
    # TC-097: C-12345 with uptime and jitter for last_quarter
    if (customer_id == "C-12345" and 
        metrics == ["uptime", "jitter"] and 
        period == "last_quarter"):
        return {
            "metrics": [
                {
                    "name": "uptime",
                    "value": 99.8,
                    "unit": "percent",
                    "sla_target": 99.9,
                    "compliant": False
                },
                {
                    "name": "jitter",
                    "value": 5,
                    "unit": "ms",
                    "sla_target": 4,
                    "compliant": False
                }
            ]
        }
    
    # TC-052: CUST-9088 with full metrics for 2023-10-01/2023-10-31
    if (customer_id == "CUST-9088" and 
        metrics == ["latency", "packet_loss", "jitter", "uptime"] and 
        period == "2023-10-01/2023-10-31"):
        return {
            "metrics": [
                {
                    "name": "uptime",
                    "value": 98.5,
                    "unit": "%",
                    "sla_target": 99.5,
                    "compliant": False
                },
                {
                    "name": "latency",
                    "value": 32.1,
                    "unit": "ms",
                    "sla_target": 40,
                    "compliant": True
                },
                {
                    "name": "packet_loss",
                    "value": 0.3,
                    "unit": "%",
                    "sla_target": 1,
                    "compliant": True
                },
                {
                    "name": "jitter",
                    "value": 3.8,
                    "unit": "ms",
                    "sla_target": 5,
                    "compliant": True
                }
            ]
        }
    
    # TC-017: EC-90234 with full metrics for last_30_days (missing jitter in response)
    if (customer_id == "EC-90234" and 
        metrics == ["latency", "packet_loss", "jitter", "uptime"] and 
        period == "last_30_days"):
        return {
            "metrics": [
                {
                    "name": "latency",
                    "value": 12,
                    "unit": "ms",
                    "sla_target": 15,
                    "compliant": True
                },
                {
                    "name": "packet_loss",
                    "value": 0.02,
                    "unit": "%",
                    "sla_target": 0.1,
                    "compliant": True
                },
                {
                    "name": "uptime",
                    "value": 99.94,
                    "unit": "%",
                    "sla_target": 99.9,
                    "compliant": True
                }
            ]
        }
    
    # TC-069 - EC-1138 Q4-2023
    if (
        customer_id == "EC-1138" and
        metrics == ["latency", "packet_loss", "jitter", "uptime"] and
        period == "Q4-2023"
    ):
        return {
            "metrics": [
                {
                    "name": "latency",
                    "value": 13.2,
                    "unit": "ms",
                    "sla_target": 20,
                    "compliant": True
                },
                {
                    "name": "packet_loss",
                    "value": 0.09,
                    "unit": "%",
                    "sla_target": 0.1,
                    "compliant": True
                },
                {
                    "name": "jitter",
                    "value": 1.8,
                    "unit": "ms",
                    "sla_target": 3,
                    "compliant": True
                },
                {
                    "name": "uptime",
                    "value": 99.982,
                    "unit": "%",
                    "sla_target": 99.97,
                    "compliant": True
                }
            ]
        }
    
    # Default fallback for unmatched parameters
    return {
        "metrics": [
            {
                "name": "latency",
                "value": 15,
                "unit": "ms",
                "sla_target": 25,
                "compliant": True
            },
            {
                "name": "packet_loss",
                "value": 0.01,
                "unit": "%",
                "sla_target": 0.1,
                "compliant": True
            },
            {
                "name": "uptime",
                "value": 99.98,
                "unit": "%",
                "sla_target": 99.95,
                "compliant": True
            }
        ]
    }
