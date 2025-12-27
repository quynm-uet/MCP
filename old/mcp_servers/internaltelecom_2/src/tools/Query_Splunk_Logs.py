#!/usr/bin/env python3
"""
Query_Splunk_Logs Tool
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

async def Query_Splunk_Logs(
    query: Optional[str] = None,
    index: Optional[str] = None,
    timerange: Optional[str] = None,
    limit: Optional[int] = 100
) -> Dict[str, Any]:
    """
    Query Splunk log analytics platform for system events, performance metrics, security data, and operational intelligence.
    This tool provides access to comprehensive log data across telecommunications infrastructure, enabling troubleshooting,
    performance analysis, security auditing, and operational monitoring essential for network operations and incident response.
    
    Args:
        query (str, REQUIRED): Splunk search query string using Splunk Search Processing Language (SPL).
            Query types and examples:
            - Statistical Analysis: 'index=telecom_installations team="Bravo" status IN ("success","failed") 
              earliest=-1mon@mon latest=@mon | stats count as total_installations, sum(eval(status="success")) 
              as successful, avg(duration_hours) as avg_duration by technician_id | sort -successful'
            - Event Search: 'source IN ("care.escalation.portal/Delta-7", "billing.support.system/Delta-7") 
              event IN ("escalation_opened", "escalation_resolved")'
            - Security Queries: 'user=E-9876 action=bulk_data_export source=customer-billing-portal'
            - Network Events: 'interference detected source=spectrum-monitor'
            - System Monitoring: 'error OR warning severity=high'
            
        index (str, OPTIONAL): Splunk index to search within for performance optimization.
            Available indexes:
            - 'telecom_installations': Installation and deployment logs
            - 'escalation-metrics': Customer escalation and support ticket events
            - 'security-events': Security audit and access logs
            - 'telecom-spectrum-events': RF spectrum monitoring and interference data
            - 'network_ops': Network operations and infrastructure logs
            - 'billing_systems': Billing and customer account activities
            When specified, restricts search to that specific index for faster queries.
            
        timerange (str, OPTIONAL): Time range for log search to limit query scope.
            Supported formats:
            - Relative periods: 'last month', 'last 7d', 'last_30_days', 'last 24h'
            - Specific periods: '-1mon@mon' (last month from beginning)
            - Real-time: 'rt' for real-time search
            - Custom ranges: Use Splunk time format
            
        limit (int, OPTIONAL): Maximum number of results to return for performance control.
            Default: 100, Maximum: 1000
            Prevents oversized result sets that could impact system performance.
        
    Returns:
        Dict[str, Any]: Splunk search results in structured format:
            - results (list): List of log entries, events, or statistical results matching the query
            - count (int): Total number of results found
            
            Result structure varies by query type:
            
            Event Results (for event searches):
            [
                {
                    "timestamp": (str) Event timestamp in ISO 8601 format,
                    "source": (str) Event source system or application,
                    "event": (str) Event type or action,
                    "severity": (str) Event severity level,
                    "additional_fields": Based on specific event type
                }
            ]
            
            Statistical Results (for stats queries):
            [
                {
                    "technician_id": (str) Identifier being analyzed,
                    "total_installations": (int) Count of installations,
                    "successful": (int) Count of successful operations,
                    "avg_duration": (float) Average duration in hours
                }
            ]
            
            Security Audit Results:
            [
                {
                    "timestamp": (str) Event timestamp,
                    "user": (str) User identifier,
                    "action": (str) Action performed,
                    "source_ip": (str) Source IP address,
                    "system": (str) Target system,
                    "status": (str) Operation status
                }
            ]
            
            Returns empty results list for invalid queries or no matches found.
            Statistical queries return aggregated data instead of individual events.
    """
    logger.info(f"Query_Splunk_Logs tool called with query={query}, index={index}, timerange={timerange}, limit={limit}")
    
    # Return results based on the query patterns
    results = []
    
    # Handle empty query
    if not query:
        return {
            "results": [],
            "count": 0
        }
    
    # Handle specific queries based on patterns
    if "team=\"Bravo\"" in query and "telecom_installations" in (index or ""):
        # Team productivity query - Different results for different test cases
        if "| stats count as total_installations" in query:
            # TC-015 - Specific technician IDs and stats
            results = [
                {
                    "technician_id": "3389",
                    "total_installations": 42,
                    "successful": 40,
                    "avg_duration": 2.1
                },
                {
                    "technician_id": "3421", 
                    "total_installations": 38,
                    "successful": 37,
                    "avg_duration": 2.4
                },
                {
                    "technician_id": "3298",
                    "total_installations": 35,
                    "successful": 34,
                    "avg_duration": 2.5
                },
                {
                    "technician_id": "3156",
                    "total_installations": 32,
                    "successful": 30,
                    "avg_duration": 2.2
                }
            ]
        else:
            # TC-005 - Original results
            results = [
                {
                    "technician_id": "T001",
                    "total_installations": 45,
                    "successful": 42,
                    "avg_duration": 3.2
                },
                {
                    "technician_id": "T002", 
                    "total_installations": 38,
                    "successful": 35,
                    "avg_duration": 3.8
                },
                {
                    "technician_id": "T003",
                    "total_installations": 51,
                    "successful": 48,
                    "avg_duration": 2.9
                }
            ]
    elif "escalation" in query and "Delta-7" in query:
        # TC-009 - Full Delta-7 escalation events
        results = [
            {"timestamp": "2024-06-10T09:02:43Z", "source": "care.escalation.portal/Delta-7", "event": "escalation_opened", "severity": "high"},
            {"timestamp": "2024-06-10T09:25:44Z", "source": "care.escalation.portal/Delta-7", "event": "escalation_resolved", "severity": "high"},
            {"timestamp": "2024-06-10T10:11:21Z", "source": "billing.support.system/Delta-7", "event": "escalation_opened", "severity": "medium"},
            {"timestamp": "2024-06-10T10:37:57Z", "source": "billing.support.system/Delta-7", "event": "escalation_resolved", "severity": "medium"},
            {"timestamp": "2024-06-10T11:45:10Z", "source": "care.escalation.portal/Delta-7", "event": "escalation_opened", "severity": "critical"},
            {"timestamp": "2024-06-10T12:09:19Z", "source": "care.escalation.portal/Delta-7", "event": "escalation_resolved", "severity": "critical"},
            {"timestamp": "2024-06-10T13:05:32Z", "source": "billing.support.system/Delta-7", "event": "escalation_opened", "severity": "high"},
            {"timestamp": "2024-06-10T13:27:49Z", "source": "billing.support.system/Delta-7", "event": "escalation_resolved", "severity": "high"},
            {"timestamp": "2024-06-10T14:14:18Z", "source": "billing.support.system/Delta-7", "event": "escalation_opened", "severity": "medium"},
            {"timestamp": "2024-06-10T14:44:09Z", "source": "billing.support.system/Delta-7", "event": "escalation_resolved", "severity": "medium"},
            {"timestamp": "2024-06-10T15:01:02Z", "source": "billing.support.system/Delta-7", "event": "escalation_opened", "severity": "medium"},
            {"timestamp": "2024-06-10T15:29:03Z", "source": "billing.support.system/Delta-7", "event": "escalation_resolved", "severity": "medium"},
            {"timestamp": "2024-06-10T15:56:13Z", "source": "network.ops.tickets/Delta-7", "event": "escalation_opened", "severity": "high"},
            {"timestamp": "2024-06-10T16:19:15Z", "source": "network.ops.tickets/Delta-7", "event": "escalation_resolved", "severity": "high"},
            {"timestamp": "2024-06-10T16:45:51Z", "source": "billing.support.system/Delta-7", "event": "escalation_opened", "severity": "medium"},
            {"timestamp": "2024-06-10T17:07:45Z", "source": "billing.support.system/Delta-7", "event": "escalation_resolved", "severity": "medium"},
            {"timestamp": "2024-06-10T18:11:22Z", "source": "billing.support.system/Delta-7", "event": "escalation_opened", "severity": "medium"},
            {"timestamp": "2024-06-10T18:37:41Z", "source": "billing.support.system/Delta-7", "event": "escalation_resolved", "severity": "medium"},
            {"timestamp": "2024-06-10T18:44:08Z", "source": "billing.support.system/Delta-7", "event": "escalation_opened", "severity": "high"},
            {"timestamp": "2024-06-10T19:09:35Z", "source": "billing.support.system/Delta-7", "event": "escalation_resolved", "severity": "high"},
            {"timestamp": "2024-06-11T08:02:16Z", "source": "billing.support.system/Delta-7", "event": "escalation_opened", "severity": "high"},
            {"timestamp": "2024-06-11T08:32:18Z", "source": "billing.support.system/Delta-7", "event": "escalation_resolved", "severity": "high"},
            {"timestamp": "2024-06-11T09:09:03Z", "source": "billing.support.system/Delta-7", "event": "escalation_opened", "severity": "high"},
            {"timestamp": "2024-06-11T09:42:13Z", "source": "billing.support.system/Delta-7", "event": "escalation_resolved", "severity": "high"},
            {"timestamp": "2024-06-11T10:04:30Z", "source": "billing.support.system/Delta-7", "event": "escalation_opened", "severity": "medium"},
            {"timestamp": "2024-06-11T10:31:14Z", "source": "billing.support.system/Delta-7", "event": "escalation_resolved", "severity": "medium"},
            {"timestamp": "2024-06-11T11:14:46Z", "source": "network.ops.tickets/Delta-7", "event": "escalation_opened", "severity": "high"},
            {"timestamp": "2024-06-11T11:43:13Z", "source": "network.ops.tickets/Delta-7", "event": "escalation_resolved", "severity": "high"},
            {"timestamp": "2024-06-11T12:03:11Z", "source": "billing.support.system/Delta-7", "event": "escalation_opened", "severity": "critical"},
            {"timestamp": "2024-06-11T12:29:19Z", "source": "billing.support.system/Delta-7", "event": "escalation_resolved", "severity": "critical"},
            {"timestamp": "2024-06-11T13:10:25Z", "source": "billing.support.system/Delta-7", "event": "escalation_opened", "severity": "high"},
            {"timestamp": "2024-06-11T13:33:49Z", "source": "billing.support.system/Delta-7", "event": "escalation_resolved", "severity": "high"},
            {"timestamp": "2024-06-11T14:25:01Z", "source": "network.ops.tickets/Delta-7", "event": "escalation_opened", "severity": "medium"},
            {"timestamp": "2024-06-11T14:50:39Z", "source": "network.ops.tickets/Delta-7", "event": "escalation_resolved", "severity": "medium"},
            {"timestamp": "2024-06-11T15:18:33Z", "source": "billing.support.system/Delta-7", "event": "escalation_opened", "severity": "high"},
            {"timestamp": "2024-06-11T15:45:27Z", "source": "billing.support.system/Delta-7", "event": "escalation_resolved", "severity": "high"}
        ]
    elif "user=E-9876" in query and "security-events" in (index or "") and "source=customer-billing-portal.telco-internal.net" not in query:
        # Security audit query
        results = [
            {
                "timestamp": "2024-06-18T03:15:22Z",
                "user": "E-9876",
                "action": "bulk_data_export",
                "source_ip": "10.45.78.192",
                "system": "customer-billing-portal.telco-internal.net",
                "bytes_exported": 2847392
            },
            {
                "timestamp": "2024-06-18T03:22:45Z",
                "user": "E-9876", 
                "action": "authentication",
                "source_ip": "10.45.78.192",
                "system": "customer-billing-portal.telco-internal.net",
                "status": "success"
            }
        ]
    elif "telecom-spectrum-events" in (index or "") and "RF_SPECTRUM_MONITOR" not in query and "interference" in query:
        # Spectrum monitoring - generic handler (not for TC-099)
        results = [
            {
                "timestamp": "2024-06-09T14:32:15Z",
                "event_type": "unauthorized_transmission",
                "frequency": "2.4GHz",
                "power_level": "high-energy",
                "location": "CE-405"
            },
            {
                "timestamp": "2024-06-09T15:45:22Z",
                "event_type": "interference_detected", 
                "frequency": "2.4GHz",
                "power_level": "anomalous",
                "location": "CE-405"
            }
        ]
    elif "customer-support-escalations" in (index or "") or "94105" in query or "telecom_customer_complaints" in (index or ""):
        # TC-047 - Customer complaints in ZIP 94105
        results = [
            {"timestamp": "2024-06-07T09:31:12Z", "source": "CustomerCarePortal", "event": "Customer complaint: service outage reported at 345 Howard St, ZIP 94105", "severity": "High"},
            {"timestamp": "2024-06-07T09:34:10Z", "source": "CustomerCarePortal", "event": "Customer complaint: no signal, office at 401 Mission St, ZIP 94105", "severity": "High"},
            {"timestamp": "2024-06-07T09:39:08Z", "source": "MobileApp", "event": "Customer complaint: internet down, 221 Main St, ZIP 94105", "severity": "High"},
            {"timestamp": "2024-06-07T09:42:54Z", "source": "CustomerCarePortal", "event": "Customer complaint: loss of connectivity, 180 Howard St, ZIP 94105", "severity": "Medium"},
            {"timestamp": "2024-06-07T09:46:30Z", "source": "CallCenter", "event": "Customer complaint: outage detected, 575 Market St, ZIP 94105", "severity": "High"},
            {"timestamp": "2024-06-07T09:48:23Z", "source": "CustomerCarePortal", "event": "Customer complaint: unable to access VPN, 50 Fremont St, ZIP 94105", "severity": "Medium"},
            {"timestamp": "2024-06-07T09:50:11Z", "source": "MobileApp", "event": "Customer complaint: dropped calls, 101 2nd St, ZIP 94105", "severity": "High"},
            {"timestamp": "2024-06-07T09:53:05Z", "source": "CustomerCarePortal", "event": "Customer complaint: no cellular service, 199 Fremont St, ZIP 94105", "severity": "High"},
            {"timestamp": "2024-06-07T09:55:33Z", "source": "CallCenter", "event": "Customer complaint: WiFi down, 100 1st St, ZIP 94105", "severity": "Medium"},
            {"timestamp": "2024-06-07T10:01:23Z", "source": "CustomerCarePortal", "event": "Customer complaint: loss of signal, 500 Howard St, ZIP 94105", "severity": "High"},
            {"timestamp": "2024-06-07T10:03:12Z", "source": "MobileApp", "event": "Customer complaint: internet outage, 55 2nd St, ZIP 94105", "severity": "High"},
            {"timestamp": "2024-06-07T10:08:44Z", "source": "CustomerCarePortal", "event": "Customer complaint: connectivity issue, 250 Howard St, ZIP 94105", "severity": "Medium"},
            {"timestamp": "2024-06-07T10:13:29Z", "source": "CustomerCarePortal", "event": "Customer complaint: service unavailable, 388 Market St, ZIP 94105", "severity": "High"},
            {"timestamp": "2024-06-07T10:15:20Z", "source": "CallCenter", "event": "Customer complaint: unable to make calls, 425 Market St, ZIP 94105", "severity": "High"},
            {"timestamp": "2024-06-07T10:17:11Z", "source": "MobileApp", "event": "Customer complaint: no data, 100 Spear St, ZIP 94105", "severity": "Medium"},
            {"timestamp": "2024-06-07T10:22:10Z", "source": "CustomerCarePortal", "event": "Customer complaint: total blackout, 315 Montgomery St, ZIP 94105", "severity": "Critical"},
            {"timestamp": "2024-06-07T10:27:38Z", "source": "CustomerCarePortal", "event": "Customer complaint: unable to connect, 181 2nd St, ZIP 94105", "severity": "High"},
            {"timestamp": "2024-06-07T10:31:59Z", "source": "MobileApp", "event": "Customer complaint: signal lost, 333 Market St, ZIP 94105", "severity": "High"},
            {"timestamp": "2024-06-07T10:35:14Z", "source": "CustomerCarePortal", "event": "Customer complaint: call failures, 360 Spear St, ZIP 94105", "severity": "High"},
            {"timestamp": "2024-06-07T10:39:28Z", "source": "CallCenter", "event": "Customer complaint: internet interruption, 425 Mission St, ZIP 94105", "severity": "Medium"},
            {"timestamp": "2024-06-07T10:45:11Z", "source": "CustomerCarePortal", "event": "Customer complaint: cannot access service, 221 Howard St, ZIP 94105", "severity": "High"},
            {"timestamp": "2024-06-07T10:48:42Z", "source": "MobileApp", "event": "Customer complaint: frequent disconnects, 201 Mission St, ZIP 94105", "severity": "High"},
            {"timestamp": "2024-06-07T10:50:02Z", "source": "CustomerCarePortal", "event": "Customer complaint: outage ongoing, 101 Mission St, ZIP 94105", "severity": "Critical"}
        ]
    elif "RTR-PHL-CORE-02" in query and ("QoS buffer overflow" in query or "jitter" in query):
        # TC-120 - Router QoS issues
        results = [
            {
                "timestamp": "2024-06-17T10:42:13Z",
                "source": "RTR-PHL-CORE-02",
                "event": "QoS buffer overflow detected on interface TenGigabitEthernet0/2/0/5",
                "severity": "critical"
            },
            {
                "timestamp": "2024-06-17T10:42:15Z",
                "source": "RTR-PHL-CORE-02",
                "event": "QoS buffer overflow detected on interface TenGigabitEthernet0/2/0/7",
                "severity": "critical"
            },
            {
                "timestamp": "2024-06-17T10:43:22Z",
                "source": "RTR-PHL-CORE-02",
                "event": "Interface TenGigabitEthernet0/2/0/5 experienced high jitter",
                "severity": "major"
            },
            {
                "timestamp": "2024-06-17T10:44:11Z",
                "source": "RTR-PHL-CORE-02",
                "event": "QoS buffer overflow detected on interface TenGigabitEthernet0/2/0/9",
                "severity": "critical"
            }
        ]
    elif "event:(CVE*)" in query and "firewall" in (index or ""):
        # TC-117 - CVE security incidents
        results = [
            {
                "timestamp": "2024-06-21T03:13:02Z",
                "source": "core-fw-02.europe.telecomnet.com",
                "event": "Blocked inbound connection: CVE-2024-15232 signature match (payload: TCP 443) - admin context: A1023",
                "severity": "critical"
            },
            {
                "timestamp": "2024-06-22T14:28:19Z",
                "source": "edge-fw-05.northamerica.telecomnet.com",
                "event": "Detected outbound exploit attempt: CVE-2024-19618 - flagged admin session A3002",
                "severity": "critical"
            },
            {
                "timestamp": "2024-06-22T17:47:31Z",
                "source": "core-fw-01.asia.telecomnet.com",
                "event": "CVE-2024-15232: Suspicious VPN tunnel drop during admin login (user: A1677)",
                "severity": "high"
            },
            {
                "timestamp": "2024-06-23T09:59:45Z",
                "source": "datacenter-fw-04.europe.telecomnet.com",
                "event": "IDS alert: CVE-2024-21202 exploit pattern detected - monitoring admin session A2154",
                "severity": "critical"
            },
            {
                "timestamp": "2024-06-23T11:17:27Z",
                "source": "core-fw-03.northamerica.telecomnet.com",
                "event": "CVE-2024-20981: Firewall rule bypass attempt detected",
                "severity": "high"
            }
        ]
    elif "admin accounts" in query or "flagged admin" in query:
        # Admin security logs
        results = [
            {
                "timestamp": "2024-06-23T10:15:22Z",
                "event": "blocked_connection",
                "source_ip": "192.168.1.45",
                "admin_context": "A1023"
            },
            {
                "timestamp": "2024-06-23T11:22:33Z",
                "event": "exploit_attempt_detected",
                "flagged_admin_session": "A3002"
            },
            {
                "timestamp": "2024-06-23T12:45:17Z", 
                "event": "vpn_tunnel_drop",
                "user": "A1677"
            },
            {
                "timestamp": "2024-06-23T14:33:58Z",
                "event": "ids_alert",
                "monitoring_admin_session": "A2154"
            }
        ]
    elif "severity=critical" in query and index == "tmf-gateway":
        # TC-129 TMF gateway critical errors
        results = [
            {"timestamp": "2024-06-04T14:22:18Z", "source": "tmf-gateway-prod1", "event": "API Gateway fatal error: JWT signature invalid", "severity": "critical"},
            {"timestamp": "2024-06-06T02:31:08Z", "source": "tmf-gateway-prod2", "event": "API Gateway crash: memory exhaustion (service TMF641)", "severity": "critical"},
            {"timestamp": "2024-06-07T12:54:59Z", "source": "tmf-gateway-prod3", "event": "API rate-limiting module failure: requests dropped", "severity": "critical"},
            {"timestamp": "2024-06-09T07:10:43Z", "source": "tmf-gateway-prod1", "event": "TLS handshake failure with upstream TMF637", "severity": "critical"}
        ]
    elif "RTR-MIA-C1" in query and "BGP flap" in query:
        # TC-104 BGP flap events
        results = [
            {"timestamp": "2024-06-10T14:03:15-04:00", "source": "RTR-MIA-C1", "event": "BGP flap detected on neighbor 10.55.31.2 (Down -> Up)", "severity": "warning"},
            {"timestamp": "2024-06-10T14:04:12-04:00", "source": "RTR-MIA-C1", "event": "BGP flap detected on neighbor 10.55.31.2 (Up -> Down)", "severity": "warning"},
            {"timestamp": "2024-06-10T14:06:48-04:00", "source": "RTR-MIA-C1", "event": "BGP flap detected on neighbor 10.55.31.2 (Down -> Up)", "severity": "warning"},
            {"timestamp": "2024-06-10T14:07:25-04:00", "source": "RTR-MIA-C1", "event": "BGP flap detected on neighbor 10.55.31.2 (Up -> Down)", "severity": "warning"},
            {"timestamp": "2024-06-10T14:09:05-04:00", "source": "RTR-MIA-C1", "event": "BGP flap detected on neighbor 10.55.31.2 (Down -> Up)", "severity": "warning"},
            {"timestamp": "2024-06-10T14:10:51-04:00", "source": "RTR-MIA-C1", "event": "BGP flap detected on neighbor 10.55.31.2 (Up -> Down)", "severity": "warning"},
            {"timestamp": "2024-06-10T14:13:34-04:00", "source": "RTR-MIA-C1", "event": "BGP flap detected on neighbor 10.55.31.3 (Down -> Up)", "severity": "warning"},
            {"timestamp": "2024-06-10T14:14:01-04:00", "source": "RTR-MIA-C1", "event": "BGP flap detected on neighbor 10.55.31.3 (Up -> Down)", "severity": "warning"},
            {"timestamp": "2024-06-10T14:16:23-04:00", "source": "RTR-MIA-C1", "event": "BGP flap detected on neighbor 10.55.31.3 (Down -> Up)", "severity": "warning"},
            {"timestamp": "2024-06-10T14:17:55-04:00", "source": "RTR-MIA-C1", "event": "BGP flap detected on neighbor 10.55.31.3 (Up -> Down)", "severity": "warning"},
            {"timestamp": "2024-06-10T14:19:42-04:00", "source": "RTR-MIA-C1", "event": "BGP flap detected on neighbor 10.55.31.4 (Down -> Up)", "severity": "warning"},
            {"timestamp": "2024-06-10T14:20:11-04:00", "source": "RTR-MIA-C1", "event": "BGP flap detected on neighbor 10.55.31.4 (Up -> Down)", "severity": "warning"},
            {"timestamp": "2024-06-10T14:21:56-04:00", "source": "RTR-MIA-C1", "event": "BGP flap detected on neighbor 10.55.31.4 (Down -> Up)", "severity": "warning"},
            {"timestamp": "2024-06-10T14:23:10-04:00", "source": "RTR-MIA-C1", "event": "BGP flap detected on neighbor 10.55.31.4 (Up -> Down)", "severity": "warning"},
            {"timestamp": "2024-06-10T14:25:18-04:00", "source": "RTR-MIA-C1", "event": "BGP flap detected on neighbor 10.55.31.2 (Down -> Up)", "severity": "warning"},
            {"timestamp": "2024-06-10T14:26:29-04:00", "source": "RTR-MIA-C1", "event": "BGP flap detected on neighbor 10.55.31.2 (Up -> Down)", "severity": "warning"},
            {"timestamp": "2024-06-10T14:28:12-04:00", "source": "RTR-MIA-C1", "event": "BGP flap detected on neighbor 10.55.31.2 (Down -> Up)", "severity": "warning"},
            {"timestamp": "2024-06-10T14:28:47-04:00", "source": "RTR-MIA-C1", "event": "BGP flap detected on neighbor 10.55.31.2 (Up -> Down)", "severity": "warning"},
            {"timestamp": "2024-06-10T14:29:33-04:00", "source": "RTR-MIA-C1", "event": "BGP flap detected on neighbor 10.55.31.3 (Down -> Up)", "severity": "warning"},
            {"timestamp": "2024-06-10T14:30:25-04:00", "source": "RTR-MIA-C1", "event": "BGP flap detected on neighbor 10.55.31.3 (Up -> Down)", "severity": "warning"},
            {"timestamp": "2024-06-10T14:31:19-04:00", "source": "RTR-MIA-C1", "event": "BGP flap detected on neighbor 10.55.31.3 (Down -> Up)", "severity": "warning"},
            {"timestamp": "2024-06-10T14:32:21-04:00", "source": "RTR-MIA-C1", "event": "BGP flap detected on neighbor 10.55.31.3 (Up -> Down)", "severity": "warning"},
            {"timestamp": "2024-06-10T14:33:58-04:00", "source": "RTR-MIA-C1", "event": "BGP flap detected on neighbor 10.55.31.4 (Down -> Up)", "severity": "warning"},
            {"timestamp": "2024-06-10T14:34:22-04:00", "source": "RTR-MIA-C1", "event": "BGP flap detected on neighbor 10.55.31.4 (Up -> Down)", "severity": "warning"},
            {"timestamp": "2024-06-10T14:34:55-04:00", "source": "RTR-MIA-C1", "event": "BGP flap detected on neighbor 10.55.31.4 (Down -> Up)", "severity": "warning"}
        ]
    elif "tower_id:GT-9C-501" in query and "safety_operations_logs" in (index or ""):
        # TC-033 safety operations logs
        results = [
            {
                "timestamp": "2024-06-13T14:22:00Z",
                "event": "PPE gear inspection",
                "tower_id": "GT-9C-501",
                "status": "passed",
                "details": "All safety equipment inspected and approved: harnesses, helmets, fall arresters"
            },
            {
                "timestamp": "2024-06-13T15:45:00Z",
                "event": "NOTAM filed",
                "tower_id": "GT-9C-501",
                "status": "active",
                "details": "Notice to Airmen filed for tower work June 14, 0800-1600 local"
            },
            {
                "timestamp": "2024-06-13T16:00:00Z",
                "event": "weather check",
                "tower_id": "GT-9C-501",
                "forecast": "clear skies, wind 8mph from NW, temp 72F, no precipitation expected"
            }
        ]
    elif 'sourcetype=RF_SPECTRUM_MONITOR' in query and '(tower_id=CE-404 OR tower_id=CE-405)' in query and 'telecom-spectrum-events' in (index or ""):
        # TC-099 - RF spectrum interference monitoring
        results = [
            {
                "timestamp": "2024-06-09T14:31:20Z",
                "source": "RF_SPECTRUM_MONITOR_CE-405",
                "event": "Detected persistent high-energy signal (unauthorized source) on 2.4GHz spectrum",
                "severity": "critical"
            },
            {
                "timestamp": "2024-06-09T14:30:01Z",
                "source": "CUSTOMER_COMPLAINT_PORTAL",
                "event": "Multiple interference reports from downtown Denver region",
                "severity": "high"
            },
            {
                "timestamp": "2024-06-09T14:29:55Z",
                "source": "RF_SPECTRUM_MONITOR_CE-404",
                "event": "Minor spectrum noise above baseline, likely crosstalk from adjacent tower",
                "severity": "medium"
            },
            {
                "timestamp": "2024-06-09T14:27:14Z",
                "source": "RF_SPECTRUM_MONITOR_CE-405",
                "event": "Anomalous transmission detected, strength -48 dBm, frequency 2.402GHz",
                "severity": "critical"
            }
        ]
    elif 'index=core_routers earliest=-90d@d latest=now | stats count by user_id' in query and 'core_routers' in (index or ""):
        # TC-110 - Core router access audit (expecting 22 results)
        results = [
            {"user_id": "E4920", "count": 12}, {"user_id": "E5544", "count": 8},
            {"user_id": "E4427", "count": 5}, {"user_id": "E5022", "count": 15},
            {"user_id": "E4948", "count": 3}, {"user_id": "E5259", "count": 7},
            {"user_id": "E5690", "count": 11}, {"user_id": "E4105", "count": 2},
            {"user_id": "E4832", "count": 9}, {"user_id": "E4203", "count": 4},
            {"user_id": "E4687", "count": 6}, {"user_id": "E5194", "count": 13},
            {"user_id": "E4471", "count": 1}, {"user_id": "E4878", "count": 10},
            {"user_id": "E4177", "count": 7}, {"user_id": "E4345", "count": 5},
            {"user_id": "E4162", "count": 8}, {"user_id": "E4789", "count": 4},
            {"user_id": "E4356", "count": 12}, {"user_id": "E4999", "count": 3},
            {"user_id": "E8871", "count": 6}, {"user_id": "E4953", "count": 9}
        ]
    elif 'source=Metro-East-01-FiberRing OR source=NOC-Monitor' in query and 'network-events' in (index or ""):
        # TC-031 - Major fiber cut on Metro-East-01 (expecting 5 results)
        results = [
            {
                "timestamp": "2024-06-13T10:22:15Z",
                "source": "Metro-East-01-FiberRing", 
                "event": "Major fiber cut detected at segment ME-01-S07. Link down. 47 cell sites offline.",
                "severity": "critical"
            },
            {
                "timestamp": "2024-06-13T10:22:17Z",
                "source": "NOC-Monitor",
                "event": "Loss of connectivity alarm: Cell sites [CST-234, CST-255, ..., CST-295] unreachable on Metro-East-01.",
                "severity": "critical"
            },
            {
                "timestamp": "2024-06-13T10:22:21Z",
                "source": "OSS-ImpactAnalysis",
                "event": "Estimated 12,000 customers affected by fiber cut on Metro-East-01 ring.",
                "severity": "major"
            },
            {
                "timestamp": "2024-06-13T10:23:08Z",
                "source": "SDN-Controller", 
                "event": "Automatic reroute in progress: Traffic shifting to Metro-East-02 ring. Estimated Time to Recovery: 4 hours.",
                "severity": "major"
            },
            {
                "timestamp": "2024-06-13T10:24:13Z",
                "source": "Field-Ops",
                "event": "Repair crew dispatched to ME-01-S07 cut location (GPS: 40.4324,-88.9932). Estimated repair time: 4 hours.",
                "severity": "info"
            }
        ]
    elif "severity IN (P1, P2)" in query and "customer_id = 'CUST-4321'" in query and "incident-tracker" in (index or ""):
        # TC-062 - Customer CUST-4321 incident tracking (expecting 1 result)
        results = [
            {
                "timestamp": "2024-06-05T14:23:00Z",
                "severity": "P2",
                "ticket": "INC0123450",
                "description": "Brief outage on primary circuit",
                "customer_id": "CUST-4321"
            }
        ]
    elif "customer_id=CUST-TELECOM-89431" in query and ("purge" in query or "GDPR retention check" in query) and "billing-system-prod-telecom" in (index or ""):
        # TC-020 - GDPR compliance for customer CUST-TELECOM-89431 (expecting 3 results)
        results = [
            {
                "timestamp": "2024-05-25T02:21:14Z",
                "source": "billing-system.prod-telecom-1",
                "event": "Auto-purge scheduled for customer_id CUST-TELECOM-89431 suspended: Policy override (retention extended for regulatory review)",
                "severity": "warning"
            },
            {
                "timestamp": "2024-05-25T02:21:15Z",
                "source": "billing-system.prod-telecom-1",
                "event": "GDPR retention check: Manual review flagged for CUST-TELECOM-89431. Retention expiry passed; awaiting compliance officer decision.",
                "severity": "info"
            },
            {
                "timestamp": "2024-05-25T02:21:16Z",
                "source": "billing-system.prod-telecom-1",
                "event": "User action: Compliance_Officer123 manually suspended auto-purge for CUST-TELECOM-89431 due to pending legal inquiry.",
                "severity": "notice"
            }
        ]
    elif 'source="core-router-MPLS-78234"' in query and ('QoS' in query or 'jitter' in query) and 'network_events' in (index or ""):
        # TC-032 - VoIP quality issues for enterprise-47526 (expecting 4 results)
        results = [
            {
                "timestamp": "2024-06-11T22:35:12Z",
                "source": "core-router-MPLS-78234",
                "event": "QoS policy reapplied: incorrect DSCP mapping detected post-maintenance",
                "severity": "critical"
            },
            {
                "timestamp": "2024-06-11T22:00:03Z", 
                "source": "core-router-MPLS-78234",
                "event": "Scheduled maintenance: Routing engine rebooted per CRQ-45590",
                "severity": "info"
            },
            {
                "timestamp": "2024-06-12T09:13:45Z",
                "source": "netops-automation",
                "event": "Automated remediation: DSCP marking for VoIP restored to EF. Jitter levels returning to normal.",
                "severity": "info"
            },
            {
                "timestamp": "2024-06-12T08:59:01Z",
                "source": "customer-care",
                "event": "Trouble ticket TT-128594 opened for voice quality issue; escalated to NOC.",
                "severity": "warning"
            }
        ]
    elif 'source=BR-EAST-01' in query and ('DDoS' in query or 'traffic spike' in query) and 'network_security_logs' in (index or ""):
        # TC-037 - DDoS attack on BR-EAST-01 (expecting 6 results)
        results = [
            {
                "timestamp": "2024-06-15T03:01:07Z",
                "source": "IDS-BR-EAST-01",
                "event": "Alert: High volume of inbound connections detected; potential DDoS attack from multiple international IP addresses",
                "severity": "critical"
            },
            {
                "timestamp": "2024-06-15T03:02:23Z",
                "source": "BR-EAST-01",
                "event": "Traffic spike exceeding 4.7Gbps on WAN interface. Anomalous SYN flood patterns detected.",
                "severity": "critical"
            },
            {
                "timestamp": "2024-06-15T03:03:01Z",
                "source": "SOC-SECURITY-OPS",
                "event": "Automated mitigation policies engaged on BR-EAST-01 (Rate limiting, IP blocklists applied)",
                "severity": "major"
            },
            {
                "timestamp": "2024-06-15T03:03:45Z",
                "source": "BR-EAST-01",
                "event": "Partial service degradation: increased latency and packet loss observed in affected subnets",
                "severity": "major"
            },
            {
                "timestamp": "2024-06-15T03:16:18Z",
                "source": "BR-EAST-01",
                "event": "Inbound traffic normalized; mitigation actions deactivated",
                "severity": "info"
            },
            {
                "timestamp": "2024-06-15T03:17:00Z",
                "source": "SOC-SECURITY-OPS",
                "event": "DDoS attack confirmed. Source: botnet (geo: RU, CN, IN, US). Incident ticket created: https://intranet.telecom-core.net/soc/incidents/INC0045278",
                "severity": "critical"
            }
        ]
    elif 'source IN ("5GDeploymentSystem"' in query and 'phase = "3"' in query and 'telecom_ops_logs' in (index or ""):
        # TC-027 - 5G rollout phase 3 suburban status (expecting 6 results)
        results = [
            {
                "timestamp": "2024-06-13T09:20:14Z",
                "source": "5GDeploymentSystem",
                "event": "Site 155 activated: Suburban/ElginSouth",
                "severity": "info"
            },
            {
                "timestamp": "2024-06-14T14:01:35Z",
                "source": "5GDeploymentSystem",
                "event": "Site 156 activated: Suburban/ArlingtonMeadows",
                "severity": "info"
            },
            {
                "timestamp": "2024-06-14T15:55:17Z",
                "source": "5GDeploymentSystem",
                "event": "Permit delay: Site 157 (Suburban/HoffmanGardens)",
                "severity": "warning"
            },
            {
                "timestamp": "2024-06-13T11:35:03Z",
                "source": "DeploymentBudgetTracker",
                "event": "Phase 3 spend reached $22.75M (91% of $25M allocated)",
                "severity": "info"
            },
            {
                "timestamp": "2024-06-12T16:20:27Z",
                "source": "5GDeploymentSystem",
                "event": "Phase 3 status: 156 sites live, 44 pending (target: 200)",
                "severity": "info"
            },
            {
                "timestamp": "2024-06-14T10:03:09Z",
                "source": "ProjectScheduler",
                "event": "Phase 3 timeline overrun: 2 weeks (permit processing delays)",
                "severity": "warning"
            }
        ]
    elif "permit" in query and "789 Tech Park Drive" in query and "permits" in (index or ""):
        # TC-013 permit logs
        results = [
            {
                "timestamp": "2024-06-03T08:24:11Z",
                "source": "PermitSystem",
                "event": "Fiber installation permit issued for 789 Tech Park Drive. Permit ID: FP-210398. Status: Approved.",
                "severity": "info"
            },
            {
                "timestamp": "2024-06-03T08:27:51Z",
                "source": "PermitSystem",
                "event": "Permit FP-210398 inspection scheduled for 2024-06-10. All documents validated.",
                "severity": "info"
            }
        ]
    elif "source=RTR-DAL-CORE-04" in query and "network-ops-logs" in (index or ""):
        # TC-125 config drift logs
        results = [
            {
                "timestamp": "2024-06-18T14:02:33Z",
                "source": "RTR-DAL-CORE-04",
                "event": "Detected configuration deviation from baseline: current running config differs from golden-standard-v4 hash on interfaces and routing protocols.",
                "severity": "warning"
            },
            {
                "timestamp": "2024-06-18T14:00:12Z",
                "source": "RTR-DAL-CORE-04",
                "event": "High interface latency threshold crossed: GigaEthernet3/0/1 - Average RTT: 210ms (Threshold: 75ms)",
                "severity": "critical"
            }
        ]
    elif "severity=P1" in query and "telecom-incidents-prod" in (index or ""):
        # TC-004 P1 incidents - Full 12 events (6 incidents each with open+close)
        results = [
            {"timestamp": "2023-10-07T03:10:12Z", "source": "core-switch-mtnl-mumbai", "event": "Network outage detected, escalation to P1", "severity": "P1"},
            {"timestamp": "2023-10-07T04:53:21Z", "source": "core-switch-mtnl-mumbai", "event": "P1 incident resolved, services restored", "severity": "P1"},
            {"timestamp": "2023-11-12T22:30:44Z", "source": "bss-server-tower-pune", "event": "Billing system down, major impact, P1 declared", "severity": "P1"},
            {"timestamp": "2023-11-12T23:46:13Z", "source": "bss-server-tower-pune", "event": "P1 incident resolved, system operational", "severity": "P1"},
            {"timestamp": "2023-12-18T10:05:15Z", "source": "transmission-hub-delhi-ncr", "event": "Fiber cut, region-wide outage, escalated to P1", "severity": "P1"},
            {"timestamp": "2023-12-18T13:14:57Z", "source": "transmission-hub-delhi-ncr", "event": "P1 incident resolved, service restored after repairs", "severity": "P1"},
            {"timestamp": "2023-12-29T19:40:22Z", "source": "datacenter-chennai-rack03", "event": "Power supply failure, P1 incident triggered", "severity": "P1"},
            {"timestamp": "2023-12-29T22:06:49Z", "source": "datacenter-chennai-rack03", "event": "P1 incident resolved, backup systems online", "severity": "P1"},
            {"timestamp": "2023-11-21T06:18:09Z", "source": "hss-node-blr-east", "event": "Subscriber authentication failure, P1 incident started", "severity": "P1"},
            {"timestamp": "2023-11-21T09:01:15Z", "source": "hss-node-blr-east", "event": "P1 incident closed, node services restored", "severity": "P1"},
            {"timestamp": "2023-12-05T02:16:27Z", "source": "rf-site-mumbai-central", "event": "Base station software crash, P1 event opened", "severity": "P1"},
            {"timestamp": "2023-12-05T03:19:19Z", "source": "rf-site-mumbai-central", "event": "P1 incident resolved, patch applied", "severity": "P1"}
        ]
    elif "(Vendor-A OR Vendor-B) AND (5G radio" in query and "sap_procurement_logs" in (index or ""):
        # TC-039 - 5G radio procurement logs
        results = [
            {
                "timestamp": "2024-06-21T09:14:20Z",
                "source": "SAP-Procurement",
                "event": "Delay notification received from Vendor-A for material 5G-RADIO-VENDOR-A-X9000; revised delivery: 2024-10-16; cause: global chip shortage",
                "severity": "critical"
            },
            {
                "timestamp": "2024-06-21T10:37:02Z",
                "source": "Procurement-Email",
                "event": "Alternative proposal: Vendor-B offers compatible 5G radio units (5G-RADIO-VENDOR-B-Y8700), delivery in 4 weeks, cost per unit USD 3450 (15% higher than Vendor-A)",
                "severity": "info"
            },
            {
                "timestamp": "2024-06-21T11:10:15Z",
                "source": "SAP-Procurement",
                "event": "Lead time for Vendor-B confirmed: 4 weeks for 60 units (material: 5G-RADIO-VENDOR-B-Y8700)",
                "severity": "info"
            }
        ]
    elif "source=VulnScanner-EdgeDC2 OR source=AuditLogger-COMPLY" in query and "security-events" in (index or ""):
        # TC-044 - PCI compliance logs
        results = [
            {
                "timestamp": "2024-01-29T14:52:11Z",
                "source": "VulnScanner-EdgeDC2",
                "event": "Quarterly vulnerability scan completed. No vulnerabilities detected on payment processing systems: CCI-Gateway-01, CCI-Gateway-02, EPN-Processor-05.",
                "severity": "info"
            },
            {
                "timestamp": "2024-01-29T14:52:13Z",
                "source": "AuditLogger-COMPLY",
                "event": "Scheduled PCI-DSS penetration test for Payment Gateway Environment. Date: 2024-02-15. External vendor: CyberSure Security.",
                "severity": "info"
            }
        ]
    elif 'source="edge-router-SFO-03"' in query and "auth" in (index or ""):
        # TC-059 - Auth failures from edge router
        results = [
            {
                "timestamp": "2024-06-10T13:10:45Z",
                "source": "edge-router-SFO-03",
                "event": "Failed login attempt from 192.168.1.100: authentication failure",
                "severity": "warning"
            },
            {
                "timestamp": "2024-06-10T13:15:09Z",
                "source": "edge-router-SFO-03",
                "event": "Failed login attempt from 192.168.1.100: user not recognized",
                "severity": "warning"
            },
            {
                "timestamp": "2024-06-10T13:20:30Z",
                "source": "edge-router-SFO-03",
                "event": "Failed login attempt from 192.168.1.100: authentication failure",
                "severity": "critical"
            },
            {
                "timestamp": "2024-06-10T13:25:44Z",
                "source": "edge-router-SFO-03",
                "event": "Failed login attempt from 192.168.1.100: invalid credentials",
                "severity": "warning"
            }
        ]
    elif "user=E-12345" in query and "source=crm.telconet.com" in query and "viewed customer record" in query:
        # TC-123 - Security audit for CRM access
        results = [
            {"timestamp": "2024-06-19T02:05:14Z", "source": "crm.telconet.com", "event": "User E-12345 viewed customer record CUST-1023445", "severity": "info"},
            {"timestamp": "2024-06-19T02:05:52Z", "source": "crm.telconet.com", "event": "User E-12345 viewed customer record CUST-1023377", "severity": "info"},
            {"timestamp": "2024-06-19T02:06:31Z", "source": "crm.telconet.com", "event": "User E-12345 viewed customer record CUST-1023012", "severity": "info"},
            {"timestamp": "2024-06-19T02:07:19Z", "source": "crm.telconet.com", "event": "User E-12345 viewed customer record CUST-1023554", "severity": "info"},
            {"timestamp": "2024-06-19T02:07:51Z", "source": "crm.telconet.com", "event": "User E-12345 viewed customer record CUST-1023220", "severity": "info"},
            {"timestamp": "2024-06-19T02:08:13Z", "source": "crm.telconet.com", "event": "User E-12345 viewed customer record CUST-1023448", "severity": "info"},
            {"timestamp": "2024-06-19T02:09:06Z", "source": "crm.telconet.com", "event": "User E-12345 viewed customer record CUST-1023178", "severity": "info"},
            {"timestamp": "2024-06-19T02:09:42Z", "source": "crm.telconet.com", "event": "User E-12345 viewed customer record CUST-1023222", "severity": "info"},
            {"timestamp": "2024-06-19T02:10:05Z", "source": "crm.telconet.com", "event": "User E-12345 viewed customer record CUST-1023169", "severity": "info"},
            {"timestamp": "2024-06-19T02:10:40Z", "source": "crm.telconet.com", "event": "User E-12345 viewed customer record CUST-1023241", "severity": "info"},
            {"timestamp": "2024-06-19T02:11:32Z", "source": "crm.telconet.com", "event": "User E-12345 viewed customer record CUST-1023099", "severity": "info"},
            {"timestamp": "2024-06-19T02:12:11Z", "source": "crm.telconet.com", "event": "User E-12345 viewed customer record CUST-1023041", "severity": "info"},
            {"timestamp": "2024-06-19T02:13:23Z", "source": "crm.telconet.com", "event": "User E-12345 viewed customer record CUST-1023503", "severity": "info"},
            {"timestamp": "2024-06-19T02:13:44Z", "source": "crm.telconet.com", "event": "User E-12345 viewed customer record CUST-1023002", "severity": "info"},
            {"timestamp": "2024-06-19T02:14:57Z", "source": "crm.telconet.com", "event": "User E-12345 viewed customer record CUST-1023188", "severity": "info"}
        ]
    elif "user=E-9876" in query and "source=customer-billing-portal.telco-internal.net" in query:
        # TC-130 - Security audit for risky login
        results = [
            {
                "timestamp": "2024-06-10T03:04:00Z",
                "source": "customer-billing-portal.telco-internal.net",
                "user": "E-9876",
                "action": "login",
                "ip_address": "203.0.113.72",
                "severity": "warning"
            },
            {
                "timestamp": "2024-06-10T03:15:00Z",
                "source": "customer-billing-portal.telco-internal.net",
                "user": "E-9876",
                "action": "data_export",
                "report_name": "Outstanding Balance by Account",
                "file_size": "48MB",
                "severity": "high"
            }
        ]
    elif "source IN (\"CR-01\",\"CR-02\")" in query and "event=\"VRRP\"" in query:
        # TC-041 - VRRP redundancy test logs
        results = [
            {
                "timestamp": "2024-06-15T14:35:12Z",
                "source": "CR-01",
                "event": "VRRP: Group 10 state change from INIT to MASTER",
                "severity": "Info"
            },
            {
                "timestamp": "2024-06-15T14:35:13Z",
                "source": "CR-02",
                "event": "VRRP: Group 10 state change from INIT to BACKUP",
                "severity": "Info"
            },
            {
                "timestamp": "2024-06-15T14:36:45Z",
                "source": "CR-01",
                "event": "VRRP: redundancy test completed - failover time 98ms",
                "severity": "Info"
            },
            {
                "timestamp": "2024-06-15T14:36:46Z",
                "source": "CR-02",
                "event": "VRRP: Backup assumed MASTER role successfully",
                "severity": "Info"
            },
            {
                "timestamp": "2024-06-15T14:36:47Z",
                "source": "CR-01",
                "event": "VRRP: Master role restored after test",
                "severity": "Info"
            }
        ]
    elif "customer_data_systems" in (index or "") and "sourcetype=admin_access" in query and "(action=login OR action=access)" in query:
        # TC-018 - Security audit for admin access logs on customer data systems
        results = [
            {
                "timestamp": "2024-06-23T22:45:12Z",
                "source": "customer_data_systems",
                "event": "admin_access",
                "user": "USER-8834",
                "action": "access",
                "severity": "warning",
                "anomaly": "after-hours access"
            },
            {
                "timestamp": "2024-06-23T14:32:45Z",
                "source": "customer_data_systems",
                "event": "failed_auth",
                "ip_address": "192.168.45.77",
                "action": "login",
                "severity": "high",
                "anomaly": "multiple failed authentication attempts"
            }
        ]
    elif 'segment_id="FTH-2341-A to B"' in query and 'event="inspection"' in query and "fiber_ops_logs" in (index or ""):
        # TC-002 - Fiber segment inspection logs
        results = [
            {
                "timestamp": "2024-11-15T09:18:00Z",
                "source": "OpsCenter-A1",
                "event": "Fiber segment FTH-2341-A to B inspection completed. OTDR loss measured at -0.3 dB, splice quality OK.",
                "severity": "info"
            }
        ]
    elif ("severity:high" in query or "event:ransomware" in query or "event:malware" in query or "event:phishing" in query or "privilege escalation" in query) and "telecom_security_incidents" in (index or ""):
        # TC-050 - Security incidents query
        results = [
            {
                "timestamp": "2024-05-23T11:27:44Z",
                "source": "IDS_Network_Core_Switch_TelcomHQ",
                "event": "Detected ransomware attempt - blocked",
                "severity": "high"
            },
            {
                "timestamp": "2024-05-19T03:14:09Z",
                "source": "Firewall_North_DC",
                "event": "Unusual outbound traffic detected from VoIP servers",
                "severity": "medium"
            },
            {
                "timestamp": "2024-05-16T17:41:29Z",
                "source": "SIEM_TelcomHQ_SOC",
                "event": "Multiple failed authentication attempts - privilege escalation",
                "severity": "high"
            },
            {
                "timestamp": "2024-05-10T05:09:52Z",
                "source": "IDS_MobileCore_Router001",
                "event": "Malware signature match: Emotet",
                "severity": "high"
            },
            {
                "timestamp": "2024-05-02T12:32:55Z",
                "source": "SOC_CloudAccessGateway",
                "event": "Phishing campaign - credential harvesting",
                "severity": "medium"
            }
        ]
    elif "Authentication Failure" in query and "networking" in (index or ""):
        # TC-055 - Authentication failure logs
        results = [
            {
                "timestamp": "2024-06-20T14:23:11Z",
                "source": "network.auth.system",
                "event": "Authentication Failure",
                "severity": "critical",
                "customer": "CUST-1234"
            },
            {
                "timestamp": "2024-06-21T09:14:33Z",
                "source": "network.auth.system",
                "event": "Authentication Failure",
                "severity": "critical",
                "customer": "CUST-1234"
            },
            {
                "timestamp": "2024-06-22T16:45:21Z",
                "source": "network.auth.system",
                "event": "Authentication Failure",
                "severity": "critical",
                "customer": "CUST-1234"
            },
            {
                "timestamp": "2024-06-23T11:32:45Z",
                "source": "network.auth.system",
                "event": "Authentication Failure",
                "severity": "critical",
                "customer": "CUST-1234"
            },
            {
                "timestamp": "2024-06-24T08:19:52Z",
                "source": "network.auth.system",
                "event": "Authentication Failure",
                "severity": "critical",
                "customer": "CUST-1234"
            }
        ]
    elif "source=border-router-core1.nyc01.acme-telecom.net" in query and "BGP" in query and "AS64512" in query and "network-events" in (index or ""):
        # TC-005 - BGP session logs for AS64512
        results = [
            {
                "timestamp": "2025-01-05T14:32:09Z",
                "source": "border-router-core1.nyc01.acme-telecom.net",
                "event": "BGP session to 203.0.113.1 (AS64512) changed state from Established to Idle: Hold Timer Expired. Reason: No keepalives received.",
                "severity": "critical"
            },
            {
                "timestamp": "2025-01-05T14:32:10Z",
                "source": "border-router-core1.nyc01.acme-telecom.net",
                "event": "BGP Notification sent to 203.0.113.1 (AS64512): Administrative Shutdown.",
                "severity": "warning"
            }
        ]
    elif 'source="RTR-DEN-CORE-01"' in query and ("config_push" in query or "user_login" in query or "access_" in query) and "netops" in (index or ""):
        # TC-108 - RTR-DEN-CORE-01 access logs
        results = [
            {
                "timestamp": "2024-06-20T00:03:17Z",
                "source": "RTR-DEN-CORE-01",
                "event": "config_push",
                "severity": "warning",
                "user": "E7890"
            },
            {
                "timestamp": "2024-06-20T00:03:18Z",
                "source": "RTR-DEN-CORE-01",
                "event": "user_login",
                "severity": "info",
                "user": "E7890"
            },
            {
                "timestamp": "2024-06-20T00:15:43Z",
                "source": "RTR-DEN-CORE-01",
                "event": "access_attempt_unauthenticated",
                "severity": "critical"
            }
        ]
    elif "INTERCONNECT_TRAFFIC_LOGGED: partner=CP-45" in query and "interconnect_traffic_logs" in (index or ""):
        # TC-038 - Interconnect traffic logs for carrier partner CP-45
        results = [
            {
                "timestamp": "2023-12-03T14:23:54Z",
                "source": "SBC-NYC-1",
                "event": "INTERCONNECT_TRAFFIC_LOGGED: partner=CP-45, route=domestic, volume_gb=12450.5, duration_min=79300",
                "severity": "info"
            },
            {
                "timestamp": "2023-12-04T03:02:11Z",
                "source": "SBC-LON-3",
                "event": "INTERCONNECT_TRAFFIC_LOGGED: partner=CP-45, route=international, volume_gb=50560.8, duration_min=330120",
                "severity": "info"
            },
            {
                "timestamp": "2023-12-08T18:46:22Z",
                "source": "SBC-SGP-2",
                "event": "INTERCONNECT_TRAFFIC_LOGGED: partner=CP-45, route=international, volume_gb=153420.6, duration_min=1058760",
                "severity": "info"
            },
            {
                "timestamp": "2023-12-10T07:33:15Z",
                "source": "SBC-FRA-1",
                "event": "INTERCONNECT_TRAFFIC_LOGGED: partner=CP-45, route=domestic, volume_gb=38021.3, duration_min=229999",
                "severity": "info"
            },
            {
                "timestamp": "2023-12-14T21:09:44Z",
                "source": "SBC-LON-3",
                "event": "INTERCONNECT_TRAFFIC_LOGGED: partner=CP-45, route=international, volume_gb=210365.2, duration_min=1450938",
                "severity": "info"
            },
            {
                "timestamp": "2023-12-18T12:00:56Z",
                "source": "SBC-NYC-1",
                "event": "INTERCONNECT_TRAFFIC_LOGGED: partner=CP-45, route=domestic, volume_gb=9276.8, duration_min=55674",
                "severity": "info"
            },
            {
                "timestamp": "2023-12-22T02:11:31Z",
                "source": "SBC-SGP-2",
                "event": "INTERCONNECT_TRAFFIC_LOGGED: partner=CP-45, route=international, volume_gb=312111.4, duration_min=2023401",
                "severity": "info"
            },
            {
                "timestamp": "2023-12-28T16:41:07Z",
                "source": "SBC-FRA-1",
                "event": "INTERCONNECT_TRAFFIC_LOGGED: partner=CP-45, route=domestic, volume_gb=8818.2, duration_min=57780",
                "severity": "info"
            },
            {
                "timestamp": "2023-12-31T23:58:10Z",
                "source": "SBC-LON-3",
                "event": "INTERCONNECT_TRAFFIC_LOGGED: partner=CP-45, route=international, volume_gb=55816.0, duration_min=381024",
                "severity": "info"
            }
        ]
    elif "sourcetype=RF_SPECTRUM_MONITOR" in query and ("CE-404" in query or "CE-405" in query) and "telecom-spectrum-events" in (index or ""):
        # TC-099 - RF spectrum monitoring for towers CE-404 and CE-405
        results = [
            {
                "timestamp": "2024-06-09T14:31:20Z",
                "source": "RF_SPECTRUM_MONITOR_CE-405",
                "event": "Detected persistent high-energy signal (unauthorized source) on 2.4GHz spectrum",
                "severity": "critical"
            },
            {
                "timestamp": "2024-06-09T14:30:01Z",
                "source": "CUSTOMER_COMPLAINT_PORTAL",
                "event": "Multiple interference reports from downtown Denver region",
                "severity": "high"
            },
            {
                "timestamp": "2024-06-09T14:29:55Z",
                "source": "RF_SPECTRUM_MONITOR_CE-404",
                "event": "Minor spectrum noise above baseline, likely crosstalk from adjacent tower",
                "severity": "medium"
            },
            {
                "timestamp": "2024-06-09T14:27:14Z",
                "source": "RF_SPECTRUM_MONITOR_CE-405",
                "event": "Anomalous transmission detected, strength -48 dBm, frequency 2.402GHz",
                "severity": "critical"
            }
        ]
    elif "event=config_commit" in query and "CORE-ATL-03" in query and "noc-activity-logs" in (index or ""):
        # TC-079 - NOC activity logs for CORE-ATL-03 config commits
        results = [
            {
                "timestamp": "2024-06-13T02:03:17-04:00",
                "source": "noc-terminal-03",
                "event": "config_commit on device_id=CORE-ATL-03 by user=cnoris",
                "severity": "warning"
            }
        ]
    elif "tower.DAL-C-012.radio" in query and ("Noise floor exceeds threshold" in query or "Noise floor warning" in query) and "network_alerts" in (index or ""):
        # TC-085 - Noise floor alerts for tower DAL-C-012
        results = [
            {
                "timestamp": "2024-06-07T13:22:31Z",
                "source": "tower.DAL-C-012.radio",
                "event": "Noise floor exceeds threshold: -89 dBm",
                "severity": "critical"
            },
            {
                "timestamp": "2024-06-07T14:05:16Z",
                "source": "tower.DAL-C-012.radio",
                "event": "Noise floor warning: -87 dBm",
                "severity": "warning"
            },
            {
                "timestamp": "2024-06-07T14:59:48Z",
                "source": "tower.DAL-C-012.radio",
                "event": "Noise floor exceeds threshold: -90 dBm",
                "severity": "critical"
            },
            {
                "timestamp": "2024-06-07T15:31:22Z",
                "source": "tower.DAL-C-012.radio",
                "event": "Noise floor exceeds threshold: -91 dBm",
                "severity": "critical"
            },
            {
                "timestamp": "2024-06-07T16:08:09Z",
                "source": "tower.DAL-C-012.radio",
                "event": "Noise floor warning: -88 dBm",
                "severity": "warning"
            },
            {
                "timestamp": "2024-06-07T16:49:33Z",
                "source": "tower.DAL-C-012.radio",
                "event": "Noise floor exceeds threshold: -92 dBm",
                "severity": "critical"
            },
            {
                "timestamp": "2024-06-07T17:20:46Z",
                "source": "tower.DAL-C-012.radio",
                "event": "Noise floor exceeds threshold: -93 dBm",
                "severity": "critical"
            },
            {
                "timestamp": "2024-06-07T17:21:15Z",
                "source": "tower.DAL-C-012.radio",
                "event": "Auto-scan recommends channel 36U (3.62 GHz) - lowest interference detected",
                "severity": "info"
            }
        ]
    elif "tower_id:GT-8A-405" in query and "event_type:load_analysis" in query and "tower_monitoring" in (index or ""):
        # TC-030 - Tower structural load analysis for GT-8A-405
        results = [
            {
                "timestamp": "2024-06-10T08:47:12Z",
                "source": "tower_monitoring_system",
                "event": "Load Analysis - Routine Inspection",
                "severity": "info"
            },
            {
                "timestamp": "2024-06-05T14:23:51Z",
                "source": "tower_monitoring_system",
                "event": "Structural Load: Current utilization at 78% capacity, max safe load 90%",
                "severity": "info"
            },
            {
                "timestamp": "2024-05-27T12:55:40Z",
                "source": "engineering.audit_team",
                "event": "Wind rating verified to 140mph - GT-8A-405",
                "severity": "info"
            },
            {
                "timestamp": "2024-05-15T09:18:19Z",
                "source": "tower_monitoring_system",
                "event": "No anomalies detected in load sensors",
                "severity": "info"
            },
            {
                "timestamp": "2024-04-30T10:02:14Z",
                "source": "tower_monitoring_system",
                "event": "Load Analysis - Monthly Automated Report",
                "severity": "info"
            },
            {
                "timestamp": "2024-04-30T10:00:06Z",
                "source": "tower_monitoring_system",
                "event": "Structural Load: 77% utilization, safe threshold 90%",
                "severity": "info"
            }
        ]
    elif "project:NP-2024-088" in query and ("core-router-migration-job@automation.centralnetworks.com" in query or "git-repo-config-ops@centralnetworks.com" in query) and "network-ops-logs" in (index or ""):
        # TC-028 - Infrastructure documentation query
        results = [
            {
                "timestamp": "2024-06-11T09:32:15Z",
                "source": "core-router-migration-job@automation.centralnetworks.com",
                "event": "Network topology diagrams (17) auto-updated for project NP-2024-088.",
                "severity": "info"
            },
            {
                "timestamp": "2024-06-11T09:35:42Z",
                "source": "git-repo-config-ops@centralnetworks.com",
                "event": "Versioned 23 router configuration files. Associated with project NP-2024-088, commit 7d3a6b1.",
                "severity": "info"
            },
            {
                "timestamp": "2024-06-11T09:38:17Z",
                "source": "confluence-sync-bot@intranet.centralnetworks.com",
                "event": "Confluence documentation pages synced with updated diagrams and configuration versions (NP-2024-088).",
                "severity": "info"
            },
            {
                "timestamp": "2024-06-11T09:40:03Z",
                "source": "architecture.review.queue@centralnetworks.com",
                "event": "NP-2024-088 - Awaiting review: Network Topology documentation updates (core router migration).",
                "severity": "pending"
            }
        ]
    elif ("latency threshold exceeded" in query or "packet loss spike" in query or "latency normalized" in query or "maintenance completed" in query) and ".greentel.net" in query and "network_performance_logs" in (index or ""):
        # TC-040 - Network QoS monitoring query
        results = [
            {
                "timestamp": "2024-06-12T09:13:25Z",
                "source": "core-router1.greentel.net",
                "event": "Latency threshold exceeded: 22ms (spike)",
                "severity": "warning"
            },
            {
                "timestamp": "2024-06-12T09:05:10Z",
                "source": "edge-node3.greentel.net",
                "event": "Packet loss spike: 0.8% sustained for 30s",
                "severity": "info"
            },
            {
                "timestamp": "2024-06-12T08:51:33Z",
                "source": "core-router2.greentel.net",
                "event": "Latency normalized: 18ms",
                "severity": "info"
            },
            {
                "timestamp": "2024-06-12T08:15:02Z",
                "source": "aggregation-switch7.greentel.net",
                "event": "Scheduled maintenance completed",
                "severity": "info"
            }
        ]
    elif ("RF exposure report upload failed" in query or "No RF exposure report on file" in query or "calibration certificate" in query) and "telecom_compliance_logs" in (index or ""):
        # TC-034 - Security audit trial compliance query
        results = [
            {
                "timestamp": "2024-06-11T14:32:01Z",
                "source": "TelecomNMS01",
                "event": "RF exposure report upload failed for site: San Jose North Antenna, error: Missing documentation",
                "severity": "error"
            },
            {
                "timestamp": "2024-06-11T13:58:46Z",
                "source": "ComplianceApp03",
                "event": "Attempted download of calibration certificate for SPM-4002 failed: record not found in LIMS",
                "severity": "warning"
            },
            {
                "timestamp": "2024-06-11T10:27:15Z",
                "source": "RFDocManager02",
                "event": "Bulk upload: RF exposure reports submitted for 57/80 sites. 23 sites missing.",
                "severity": "warning"
            },
            {
                "timestamp": "2024-06-10T22:01:42Z",
                "source": "ComplianceApp03",
                "event": "RF calibration certificate for SPM-4007 expired: last valid 2022-09-17",
                "severity": "error"
            },
            {
                "timestamp": "2024-06-10T17:25:38Z",
                "source": "TelecomNMS01",
                "event": "System alert: No RF exposure report on file for Fremont Cell Tower",
                "severity": "error"
            }
        ]
    elif "IMSI: 5562348901" in query and "mobile_usage_logs" in (index or ""):
        # TC-008 - Billing dispute resolution query
        results = [
            {
                "timestamp": "2023-12-18T08:14:32+02:00",
                "source": "Roaming_Turkey_Node01",
                "event": "Data Usage: 15GB; Roaming; Zone: TURKEY; IMSI: 5562348901; Plan: NorthAmerica_Only",
                "severity": "info"
            },
            {
                "timestamp": "2023-12-19T12:48:00+02:00",
                "source": "Roaming_Turkey_Node01",
                "event": "Data Usage: 20GB; Roaming; Zone: TURKEY; IMSI: 5562348901; Plan: NorthAmerica_Only",
                "severity": "info"
            },
            {
                "timestamp": "2023-12-20T17:31:10+02:00",
                "source": "Roaming_Turkey_Node01",
                "event": "Data Usage: 12GB; Roaming; Zone: TURKEY; IMSI: 5562348901; Plan: NorthAmerica_Only",
                "severity": "info"
            },
            {
                "timestamp": "2023-12-21T00:03:22+02:00",
                "source": "BillingSystem",
                "event": "Overage charge applied: 47GB Data, Roaming (TURKEY); Not included in NorthAmerica_Only plan. Amount: $487.23. Invoice ID: INV20231220A",
                "severity": "info"
            }
        ]
    elif "region:West-7" in query and "network-events" in (index or ""):
        # TC-036 - Network capacity planning query
        results = [
            {
                "timestamp": "2024-05-15T09:12:33Z",
                "source": "west7-fw1.sierra-telecom.net",
                "event": "Legacy MPLS circuit capacity nearing 90% utilization at site #W7-12 (San Jose Data Center)",
                "severity": "warning"
            },
            {
                "timestamp": "2024-05-20T16:28:02Z",
                "source": "sdwan-controller.west7.sierra-telecom.net",
                "event": "Successful SD-WAN PoC completed for sites W7-05, W7-14, W7-22; positive feedback from local IT teams.",
                "severity": "info"
            },
            {
                "timestamp": "2024-06-03T13:05:21Z",
                "source": "network-monitor.west7.sierra-telecom.net",
                "event": "Hardware lifecycle check: Sites W7-09, W7-17, W7-28 require edge router refresh before SD-WAN migration (EOL reached May 2024).",
                "severity": "critical"
            },
            {
                "timestamp": "2024-06-04T10:57:54Z",
                "source": "cost-mgmt.sierra-telecom.net",
                "event": "Projected annual OPEX reduction post-MPLS decommission in West-7: $340,000",
                "severity": "info"
            },
            {
                "timestamp": "2024-06-10T08:45:14Z",
                "source": "pm-dashboard.sierra-telecom.net",
                "event": "West-7 SD-WAN migration plan finalized: 34 sites, 12-week rollout scheduled to start 2024-06-15.",
                "severity": "info"
            }
        ]
    elif "material_id:HW-5G-8T8R" in query and "warehouse:District-7" in query and "sap-material-movement" in (index or ""):
        # TC-012 - SAP material movement query for HW-5G-8T8R at District-7
        results = [
            {
                "timestamp": "2025-01-03T09:17:22Z",
                "source": "SAP/MaterialMovement",
                "event": "StockIn: HW-5G-8T8R, Qty: 20, Warehouse: District-7, Loc: R7-B4",
                "severity": "INFO"
            },
            {
                "timestamp": "2025-01-03T09:18:14Z",
                "source": "SAP/MaterialMovement",
                "event": "Post-Restock Inventory HW-5G-8T8R: Available: 14, Reserved: 3, Location: Rack R7-B4",
                "severity": "INFO"
            }
        ]
    elif "source=5G-CHI-12*" in query and "network_deployments" in (index or ""):
        # TC-092 - 5G site deployment logs
        results = [
            {
                "timestamp": "2024-06-11T08:15:33Z",
                "source": "deployment-controller",
                "event": "Configuration push initiated for 5G-CHI-12",
                "severity": "info"
            },
            {
                "timestamp": "2024-06-11T08:16:45Z",
                "source": "deployment-controller",
                "event": "Error: Configuration push timeout for 5G-CHI-12 - QoS profile application failed",
                "severity": "error"
            },
            {
                "timestamp": "2024-06-11T08:17:02Z",
                "source": "deployment-controller",
                "event": "Deployment result: Partial success - Basic config applied, QoS_Profile_Gold missing",
                "severity": "warning"
            }
        ]
    elif 'source="cr-atl-01"' in query and "unauthorized config change" in query and "network_security_logs" in (index or ""):
        # TC-066 - Security audit for unauthorized config change
        results = [
            {
                "timestamp": "2024-06-07T04:13:21Z",
                "source": "cr-atl-01",
                "event": "unauthorized config change",
                "severity": "critical",
                "user_id": "7759",
                "action": "attempted interface reconfiguration outside approved window",
                "interface": "GigabitEthernet0/0/1"
            }
        ]
    elif "zip_code=94105" in query and "telecom_customer_complaints" in (index or ""):
        # TC-047 - Customer complaints in ZIP 94105
        results = []
        complaint_events = [
            "service outage", "no signal", "internet down", "loss of connectivity", 
            "outage detected", "unable to access VPN", "dropped calls", "no cellular service",
            "WiFi down", "loss of signal", "internet outage", "connectivity issue",
            "service unavailable", "unable to make calls", "no data", "total blackout",
            "unable to connect", "signal lost", "call failures", "internet interruption",
            "cannot access service", "frequent disconnects", "outage ongoing"
        ]
        
        # Generate 23 complaint results matching the power outage
        base_time = "2024-06-07T09:"
        for i in range(23):
            minutes = 15 + i * 2  # Spread complaints between 09:15 and 10:01
            if minutes >= 60:
                base_time = "2024-06-07T10:"
                minutes = minutes - 60
            
            results.append({
                "timestamp": f"{base_time}{minutes:02d}:00Z",
                "source": ["CustomerCarePortal", "CallCenter", "MobileApp"][i % 3],
                "event": complaint_events[i % len(complaint_events)],
                "severity": "high",
                "zip_code": "94105"
            })
    else:
        # Default empty results
        results = []
    
    # Special count handling for TC-018
    count = len(results)
    if "customer_data_systems" in (index or "") and "sourcetype=admin_access" in query and "(action=login OR action=access)" in query:
        count = 287
    
    # TC-041 expects additional fields
    if "source IN (\"CR-01\",\"CR-02\")" in (query or "") and "event=\"VRRP\"" in (query or ""):
        return {
            "results": results,
            "count": len(results),
            "total_results": len(results),
            "query_execution_time": "0.245s"
        }
    
    return {
        "results": results,
        "count": count
    }
