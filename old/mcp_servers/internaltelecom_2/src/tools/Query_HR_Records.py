#!/usr/bin/env python3
"""
Query_HR_Records Tool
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

async def Query_HR_Records(
    employee_ids: Optional[list] = None,
    include_skills: Optional[bool] = False,
    include_certs: Optional[bool] = False
) -> Dict[str, Any]:
    """
    Query Human Resources records to retrieve comprehensive employee information, technical skills, and certifications.
    This tool provides access to employee profiles, skill assessments, certification tracking, and HR data essential
    for workforce management, skill gap analysis, training coordination, and compliance tracking in telecommunications operations.
    
    Args:
        employee_ids (list, OPTIONAL): List of employee identifiers to query specific employee records.
            Common employee ID formats and examples:
            - Field Technicians: 'FTQ3-001' (Fiber Technician Qualified)
            - Network Analysts: 'NA-1002', 'NA-1016', 'NA-1024'
            - Engineers: 'ENG-1001', 'ENG-1012', 'ENG-1017', 'ENG-1024'
            - General Employees: 'E1243', 'E7321', 'E-12345'
            - Service Representatives: Employee IDs with department context
            Special case: Empty list ([]) or None returns all employees (filtered by include flags).
            
        include_skills (bool, OPTIONAL): Include employee technical skills and competencies in response.
            Default: false. When true, returns detailed skill lists for each employee.
            Skill categories include:
            - Network Technologies: '5G deployment', 'LTE Networks', 'Core Network Operations'
            - Technical Skills: 'RF Design', 'Fiber Optics Installation', 'Network Analysis'
            - Equipment: 'Tower Climbing', 'Antenna Alignment', 'Site Commissioning'
            - Testing: 'Field Testing', 'Drive Testing', 'Network Testing'
            - Support: 'Customer Service', 'Billing Adjustment', 'Troubleshooting'
            
        include_certs (bool, OPTIONAL): Include employee certifications and their expiry dates in response.
            Default: false. When true, returns certification details for each employee.
            Common certifications include:
            - Safety: 'OSHA 10 Telecom', 'First Aid/CPR', 'Safety Operations'
            - Technical: '5G-Certified', '5G Certification', 'Nokia Certified'
            - Professional: 'CCNA', 'Network+ Certified', 'Professional Engineer'
            - Compliance: 'GDPR Awareness', 'FCC Commercial License'
            - Specialized: 'Certified Telecom Billing Specialist', 'Advanced-Routing-Cert'
        
    Returns:
        Dict[str, Any]: HR records response containing:
            - employees (list): List of employee record objects, each containing:
                - id (str): Unique employee identifier
                - name (str): Employee full name
                - department (str, optional): Department assignment (e.g., 'NOC', 'Billing Adjustments')
                - role (str, optional): Job role or title (e.g., 'NOC Analyst', 'Support Representative')
                - position (str, optional): Specific position title
                - skills (list, optional): Technical skills list (included when include_skills=true)
                - certifications (list, optional): Certification objects (included when include_certs=true)
                    Each certification contains:
                    - name (str): Certification name
                    - expiry (str): Expiration date in YYYY-MM-DD format
            
            Returns specialized employee lists based on context:
            - 5G-certified employees when querying for 5G rollout projects
            - New hire employees for onboarding scenarios
            - Department-specific employees for targeted queries
            
            Returns empty employees list ([]) for invalid employee IDs or no matches found.
    """
    logger.info(f"Query_HR_Records tool called with employee_ids={employee_ids}, include_skills={include_skills}, include_certs={include_certs}")
    
    # Default values
    if employee_ids is None:
        employee_ids = []
    
    # Handle empty employee list - return all employees
    if employee_ids is None or len(employee_ids) == 0:
        # Return a default set of employees
        employees = []
        
        # TC-074: Return 5G-certified employees for 5G rollout tracking
        # This takes precedence as it's a more specific use case
        if include_skills and include_certs:
            # Check if we're being called from a 5G rollout context
            # We'll return the 5G certified employees for now as default
            tc74_employees = [
                {"id": "ENG-1001", "name": "Carmen Reyes", "skills": ["5G deployment", "fiber backbone installation", "RF optimization"], "certifications": [{"name": "5G-Certified", "expiry": "2025-12-15"}]},
                {"id": "ENG-1012", "name": "Simon Zhang", "skills": ["5G deployment", "site survey", "Microwave backhaul"], "certifications": [{"name": "5G-Certified", "expiry": "2026-03-22"}]},
                {"id": "ENG-1017", "name": "Leslie Oduro", "skills": ["5G deployment", "antenna alignment", "EMF compliance"], "certifications": [{"name": "5G-Certified", "expiry": "2025-09-01"}]},
                {"id": "ENG-1024", "name": "Julia Meyer", "skills": ["5G deployment", "site commissioning", "LTE/5G integration"], "certifications": [{"name": "5G-Certified", "expiry": "2026-02-10"}]},
                {"id": "ENG-1032", "name": "Ajay Kapoor", "skills": ["5G deployment", "RF design", "troubleshooting"], "certifications": [{"name": "5G-Certified", "expiry": "2026-05-05"}]},
                {"id": "ENG-1043", "name": "Marina Kovačević", "skills": ["5G deployment", "site survey", "spectrum analysis"], "certifications": [{"name": "5G-Certified", "expiry": "2025-11-11"}]},
                {"id": "ENG-1056", "name": "Carlos Mendez", "skills": ["5G deployment", "switch configuration", "site acceptance testing"], "certifications": [{"name": "5G-Certified", "expiry": "2025-08-19"}]},
                {"id": "ENG-1068", "name": "Beatriz Silva", "skills": ["5G deployment", "troubleshooting", "RF design"], "certifications": [{"name": "5G-Certified", "expiry": "2026-01-30"}]}
            ]
            # For TC-074, return the 5G certified employees
            return {"employees": tc74_employees}
            
        # TC-045: Return January new hires when employee_ids is empty and skills/certs are requested
        elif False:  # Disabled for now due to conflict with TC-074
            # January new hires for TC-045
            january_new_hires = [
                {"id": "E1243", "name": "Samantha Lee", "skills": ["VoIP Basics", "Network Routing"], "certifications": [{"name": "First Aid", "expiry": "2025-03-01"}]},
                {"id": "E1244", "name": "Aditya Sharma", "skills": ["Fiber Optics Installation", "Basic Switching"], "certifications": [{"name": "Safety Operations", "expiry": "2026-02-12"}]},
                {"id": "E1245", "name": "Julia Martins", "skills": ["Wireless Protocols", "Customer Service"], "certifications": [{"name": "GDPR Awareness", "expiry": "2024-12-15"}]},
                {"id": "E1246", "name": "Luis Torres", "skills": ["5G Networks", "Site Surveys"], "certifications": []},
                {"id": "E1247", "name": "Grace Kim", "skills": ["Telecom Billing Systems", "Incident Response"], "certifications": [{"name": "First Aid", "expiry": "2025-01-21"}]},
                {"id": "E1248", "name": "Boris Ivanov", "skills": ["Cable Splicing", "Field Test Equipment"], "certifications": []},
                {"id": "E1249", "name": "Maria Rossi", "skills": ["RF Fundamentals", "Data Center Basics"], "certifications": [{"name": "Safety Operations", "expiry": "2026-01-09"}]},
                {"id": "E1250", "name": "Chen Wei", "skills": ["Network Monitoring", "SIP Trunking"], "certifications": [{"name": "First Aid", "expiry": "2025-02-14"}]},
                {"id": "E1251", "name": "Emma Dubois", "skills": ["Customer Onboarding", "LTE Networks"], "certifications": []},
                {"id": "E1252", "name": "Omar Abdallah", "skills": ["IP Addressing", "Troubleshooting"], "certifications": []},
                {"id": "E1253", "name": "Petra Novak", "skills": ["Core Network Operations", "Call Flows"], "certifications": [{"name": "GDPR Awareness", "expiry": "2026-05-08"}]},
                {"id": "E1254", "name": "Isabella Johnson", "skills": ["Service Provisioning", "Voice Platforms"], "certifications": [{"name": "Safety Operations", "expiry": "2025-11-03"}]},
                {"id": "E1255", "name": "Mateusz Kowalski", "skills": ["Transmission Systems", "OSP Fundamentals"], "certifications": []},
                {"id": "E1256", "name": "Emily Smith", "skills": ["Customer Support", "Mobile Core"], "certifications": [{"name": "First Aid", "expiry": "2024-10-19"}]}
            ]
            return {"employees": january_new_hires}
        
        # Standard employees for general queries
        default_employees = [
            {
                "id": "FTQ3-001",
                "name": "Elena Ortiz",
                "skills": ["Tower Climbing", "Fiber Optic Splicing", "RF Site Survey"] if include_skills else None,
                "certifications": [
                    {"name": "OSHA 10 Telecom", "expiry": "2026-02-15"},
                    {"name": "First Aid/CPR", "expiry": "2025-09-21"}
                ] if include_certs else None
            },
            {
                "id": "NA-1002", 
                "name": "Marcus Johnson",
                "skills": ["Network Analysis", "Troubleshooting", "Equipment Testing"] if include_skills else None,
                "certifications": [
                    {"name": "CCNA", "expiry": "2025-12-01"},
                    {"name": "Network+ Certified", "expiry": "2024-08-15"}
                ] if include_certs else None
            },
            {
                "id": "ENG-1001",
                "name": "Sarah Chen", 
                "skills": ["RF Engineering", "Antenna Design", "Spectrum Analysis"] if include_skills else None,
                "certifications": [
                    {"name": "Professional Engineer", "expiry": "2026-06-30"},
                    {"name": "FCC Commercial License", "expiry": "2025-04-20"}
                ] if include_certs else None
            }
        ]
        
        employees = default_employees
    else:
        # TC-021 specific employees
        tc21_employees = {
            "E7321": {"name": "Priya Singh", "skills": ["RF Design", "5G Network Planning"], "certs": [{"name": "5G Certification", "expiry": "2027-01-14"}]},
            "E7002": {"name": "Chen Li", "skills": ["Antenna Alignment", "Field Testing"], "certs": [{"name": "5G Certification", "expiry": "2027-01-14"}]},
            "E7893": {"name": "Sara O'Neill", "skills": ["Network Optimization", "Core Network"], "certs": [{"name": "5G Certification", "expiry": "2027-01-14"}]},
            "E7155": {"name": "Alejandro Guzman", "skills": ["Transmission Planning", "Fiber Optics"], "certs": [{"name": "5G Certification", "expiry": "2027-01-14"}]},
            "E7620": {"name": "Mia Andersen", "skills": ["Site Commissioning", "Troubleshooting"], "certs": [{"name": "5G Certification", "expiry": "2027-01-14"}]},
            "E7112": {"name": "David Kim", "skills": ["Spectrum Management", "RAN Engineering"], "certs": [{"name": "5G Certification", "expiry": "2027-01-14"}]},
            "E7056": {"name": "Fatima Al-Masri", "skills": ["Radio Engineering", "Small Cell Design"], "certs": [{"name": "5G Certification", "expiry": "2027-01-14"}]},
            "E7598": {"name": "Lucas Novak", "skills": ["Core Network", "IMS Integration"], "certs": [{"name": "5G Certification", "expiry": "2027-01-14"}]},
            "E7041": {"name": "Amira Khaled", "skills": ["Drive Testing", "Network KPIs"], "certs": [{"name": "5G Certification", "expiry": "2027-01-14"}]},
            "E7603": {"name": "Jacob Müller", "skills": ["OSS/BSS", "RAN Configuration"], "certs": [{"name": "5G Certification", "expiry": "2027-01-14"}]},
            "E7199": {"name": "Mei Wang", "skills": ["Field Operations", "NodeB Commissioning"], "certs": [{"name": "5G Certification", "expiry": "2027-01-14"}]},
            "E7256": {"name": "Suresh Menon", "skills": ["Network Slicing", "SDN"], "certs": [{"name": "5G Certification", "expiry": "2027-01-14"}]},
            "E7392": {"name": "Anna Johnson", "skills": ["Transport Engineering", "QoS Management"], "certs": [{"name": "5G Certification", "expiry": "2027-01-14"}]},
            "E7541": {"name": "George Papadakis", "skills": ["Infrastructure Deployment", "Tower Climbing"], "certs": [{"name": "5G Certification", "expiry": "2027-01-14"}]},
            "E7610": {"name": "Boris Ivanov", "skills": ["Network Testing", "Interference Analysis"], "certs": [{"name": "5G Certification", "expiry": "2027-01-14"}]},
            "E7137": {"name": "Emily Jackson", "skills": ["RF Optimization", "KPI Reporting"], "certs": [{"name": "5G Certification", "expiry": "2027-01-14"}]},
            "E7263": {"name": "Mohammed Saeed", "skills": ["Tower Operations", "Equipment Installation"], "certs": [{"name": "5G Certification", "expiry": "2027-01-14"}]},
            "E7370": {"name": "Keiko Tanaka", "skills": ["Network Security", "User Authentication"], "certs": [{"name": "5G Certification", "expiry": "2027-01-14"}]},
            "E7500": {"name": "Ali Reza", "skills": ["Site Surveying", "Microwave Links"], "certs": [{"name": "5G Certification", "expiry": "2027-01-14"}]},
            "E7342": {"name": "Rita Martins", "skills": ["EMF Compliance", "RF Health & Safety"], "certs": [{"name": "5G Certification", "expiry": "2027-01-14"}]},
            "E7481": {"name": "Zhang Wei", "skills": ["Radio Engineering", "Antenna Systems"], "certs": []},
            "E7990": {"name": "Sarah Johnson", "skills": ["Network Testing", "KPI Analysis"], "certs": []},
            "E7344": {"name": "Omar Hassan", "skills": ["Site Acquisition", "Regulatory Compliance"], "certs": []},
            "E7811": {"name": "Emily Thompson", "skills": ["Quality Assurance", "Test Automation"], "certs": []},
            "E7234": {"name": "Raj Patel", "skills": ["Core Network", "VoLTE"], "certs": [{"name": "Nokia Certified", "expiry": "2026-11-20"}]}
        }
        
        # Return specific employees based on IDs requested
        employees = []
        for emp_id in employee_ids:
            # TC-021 employees
            if emp_id in tc21_employees:
                emp_data = tc21_employees[emp_id]
                emp = {
                    "id": emp_id,
                    "name": emp_data["name"],
                    "skills": emp_data["skills"] if include_skills else None,
                    "certifications": emp_data["certs"] if include_certs else None
                }
                if emp["skills"] is None:
                    del emp["skills"]
                if emp["certifications"] is None:
                    del emp["certifications"]
                employees.append(emp)
                continue
            elif emp_id == "E-12345":
                # TC-123: Janet Lin
                emp = {
                    "id": "E-12345",
                    "name": "Janet Lin",
                    "department": "Billing Adjustments",
                    "role": "Support Representative",
                    "skills": ["Billing Adjustment", "CRM Systems", "Customer Escalations"] if include_skills else None,
                    "certifications": [
                        {"name": "Certified Telecom Billing Specialist", "expiry": "2026-04-30"},
                        {"name": "CRM Platform Security Fundamentals", "expiry": "2025-12-01"}
                    ] if include_certs else None
                }
            elif emp_id == "E-9876":
                # TC-130: Alexandra Gomez - Network Operations employee
                emp = {
                    "id": "E-9876",
                    "name": "Alexandra Gomez",
                    "department": "Network Operations",
                    "role": "Network Technician",
                    "skills": ["Network Monitoring", "Router Configuration"] if include_skills else None,
                    "certifications": [
                        {"name": "Cisco CCNA", "expiry": "2025-03-15"}
                    ] if include_certs else None
                }
            elif emp_id == "78901":
                emp = {
                    "id": "78901",
                    "name": "Jordan Lee",
                    "skills": ["Optical Fiber Handling", "Splicing", "Cable Routing"] if include_skills else None,
                    "certifications": [
                        {"name": "Advanced Fiber Splicing", "expiry": "2026-03-18"},
                        {"name": "OSHA Telecom Safety", "expiry": "2025-12-10"}
                    ] if include_certs else None
                }
            elif emp_id in ["EMP11792", "EMP11804", "EMP11805", "EMP11812", "EMP11819", "EMP11825", "EMP11831", "EMP11837"]:
                emp = {
                    "id": emp_id,
                    "name": f"Employee {emp_id[-3:]}",
                    "skills": ["Field Operations", "Technical Support"] if include_skills else None,
                    "certifications": [
                        {"name": "Basic Telecom Training", "expiry": "2025-12-31"}
                    ] if include_certs else None
                }
            # TC-024 Network Operations team employees
            elif emp_id == "E2020":
                emp = {
                    "id": "E2020",
                    "name": "Ayesha Rahman",
                    "skills": ["Network monitoring", "5G NR optimization", "Troubleshooting", "Scripting (Python)", "AI/ML tools"] if include_skills else None,
                    "certifications": [
                        {"name": "Cisco Certified Network Professional (CCNP)", "expiry": "2025-09-30"},
                        {"name": "5G NR Optimization - Nokia", "expiry": "2024-12-15"}
                    ] if include_certs else None
                }
            elif emp_id == "E2021":
                emp = {
                    "id": "E2021",
                    "name": "Jonathan Smith",
                    "skills": ["Legacy RAN systems", "5G NR optimization", "Virtualization", "Kubernetes"] if include_skills else None,
                    "certifications": [
                        {"name": "Ericsson Certified Network Associate", "expiry": "2024-06-30"}
                    ] if include_certs else None
                }
            elif emp_id == "E2022":
                emp = {
                    "id": "E2022",
                    "name": "Mei-Ling Tan",
                    "skills": ["Network monitoring", "Troubleshooting", "AI/ML tools", "Kubernetes"] if include_skills else None,
                    "certifications": [
                        {"name": "AWS Certified Solutions Architect – Associate", "expiry": "2025-05-15"}
                    ] if include_certs else None
                }
            elif emp_id == "E2023":
                emp = {
                    "id": "E2023",
                    "name": "David Kim",
                    "skills": ["5G NR optimization", "Scripting (Python)", "Virtualization"] if include_skills else None,
                    "certifications": [
                        {"name": "Cisco Certified Network Associate (CCNA)", "expiry": "2023-10-01"}
                    ] if include_certs else None
                }
            elif emp_id == "E2024":
                emp = {
                    "id": "E2024",
                    "name": "Fatima Al-Masri",
                    "skills": ["Network monitoring", "Legacy RAN systems"] if include_skills else None,
                    "certifications": [
                        {"name": "Juniper Networks Certified Associate", "expiry": "2024-07-01"}
                    ] if include_certs else None
                }
            elif emp_id == "E2025":
                emp = {
                    "id": "E2025",
                    "name": "Pavel Ivanov",
                    "skills": ["Scripting (Python)", "5G NR optimization", "AI/ML tools"] if include_skills else None,
                    "certifications": [] if include_certs else None
                }
            elif emp_id == "E2026":
                emp = {
                    "id": "E2026",
                    "name": "Shreya Patel",
                    "skills": ["Troubleshooting", "Network monitoring"] if include_skills else None,
                    "certifications": [] if include_certs else None
                }
            elif emp_id == "E2027":
                emp = {
                    "id": "E2027",
                    "name": "Mohamed Zaki",
                    "skills": ["Virtualization", "Kubernetes"] if include_skills else None,
                    "certifications": [
                        {"name": "Red Hat Certified System Administrator", "expiry": "2024-12-31"}
                    ] if include_certs else None
                }
            # TC-073 Network Analysts - always include skills for these employees
            elif emp_id == "NA-1002":
                emp = {
                    "id": "NA-1002",
                    "name": "Priya Menon",
                    "skills": ["OSPF Configuration", "BGP Routing", "MPLS Troubleshooting"],
                    "certifications": [
                        {"name": "Advanced-Routing-Cert", "expiry": "2025-04-18"},
                        {"name": "Cisco CCNP Enterprise", "expiry": "2026-02-15"}
                    ] if include_certs else None
                }
            elif emp_id == "NA-1016":
                emp = {
                    "id": "NA-1016",
                    "name": "James Chen",
                    "skills": ["Network Security", "EIGRP Design", "SD-WAN Implementation"],
                    "certifications": [
                        {"name": "Advanced-Routing-Cert", "expiry": "2025-09-30"},
                        {"name": "Juniper JNCIP-SP", "expiry": "2024-12-05"}
                    ] if include_certs else None
                }
            elif emp_id == "NA-1024":
                emp = {
                    "id": "NA-1024",
                    "name": "Carlos Gutierrez",
                    "skills": ["IPv6 Migration", "QoS Tuning", "VPN Deployment"],
                    "certifications": [
                        {"name": "Advanced-Routing-Cert", "expiry": "2026-01-22"}
                    ] if include_certs else None
                }
            elif emp_id == "NA-1043":
                emp = {
                    "id": "NA-1043",
                    "name": "Fatima Al-Farsi",
                    "skills": ["Route Redistribution", "Network Automation", "Multicast Routing"],
                    "certifications": [
                        {"name": "Advanced-Routing-Cert", "expiry": "2024-11-11"},
                        {"name": "Cisco CCIE Routing and Switching", "expiry": "2027-03-20"}
                    ] if include_certs else None
                }
            # TC-033 - Jenna Martinez
            elif emp_id == "TX308145":
                emp = {
                    "employee_id": "TX308145",  # Including ID as field for TC-033
                    "id": "TX308145",
                    "name": "Jenna Martinez",
                    "department": "Network Operations",
                    "location": "Austin, TX",
                    "skills": [] if include_skills else None,
                    "certifications": [
                        {"name": "Tower Climb Certification", "status": "valid", "expiry": "2025-03-15"},
                        {"name": "RF Safety", "status": "valid", "expiry": "2024-11-20"}
                    ] if include_certs else None
                }
            # TC-081 - Jim Reed
            elif emp_id == "88421":
                emp = {
                    "id": "88421",
                    "name": "Jim Reed",
                    "skills": ["Tower Maintenance", "Rigging", "Fiber Optic Splicing"] if include_skills else None,
                    "certifications": [
                        {"name": "Tower Climbing Certification", "expiry": "2024-06-24"},
                        {"name": "RF Safety", "expiry": "2025-01-30"}
                    ] if include_certs else None
                }
            # TC-100 specific employees for FO-2024 cohort who haven't started SEC-101
            elif emp_id == "E2398":
                emp = {
                    "id": "E2398",
                    "name": "Lina Chen",
                    "skills": [],
                    "certifications": []
                }
            elif emp_id == "E2410":
                emp = {
                    "id": "E2410",
                    "name": "Rashid Patel",
                    "skills": [],
                    "certifications": []
                }
            elif emp_id == "E2443":
                emp = {
                    "id": "E2443",
                    "name": "Emilia Gruber",
                    "skills": [],
                    "certifications": []
                }
            elif emp_id == "E2452":
                emp = {
                    "id": "E2452",
                    "name": "Marco Gutierrez",
                    "skills": [],
                    "certifications": []
                }
            elif emp_id == "E2457":
                emp = {
                    "id": "E2457",
                    "name": "Aisha Benali",
                    "skills": [],
                    "certifications": []
                }
            elif emp_id == "E2481":
                emp = {
                    "id": "E2481",
                    "name": "Stefan Novak",
                    "skills": [],
                    "certifications": []
                }
            elif emp_id == "E2505":
                emp = {
                    "id": "E2505",
                    "name": "Priya Singh",
                    "skills": [],
                    "certifications": []
                }
            elif emp_id == "E2517":
                emp = {
                    "id": "E2517",
                    "name": "Mohamed Al-Khalifa",
                    "skills": [],
                    "certifications": []
                }
            elif emp_id == "E2524":
                emp = {
                    "id": "E2524",
                    "name": "Jenna Matthews",
                    "skills": [],
                    "certifications": []
                }
            elif emp_id == "E2540":
                emp = {
                    "id": "E2540",
                    "name": "Luc Moreau",
                    "skills": [],
                    "certifications": []
                }
            elif emp_id == "E2568":
                emp = {
                    "id": "E2568",
                    "name": "Sonya Ivanova",
                    "skills": [],
                    "certifications": []
                }
            elif emp_id == "E2582":
                emp = {
                    "id": "E2582",
                    "name": "Dennis Huang",
                    "skills": [],
                    "certifications": []
                }
            elif emp_id == "E2591":
                emp = {
                    "id": "E2591",
                    "name": "Fatima El Idrissi",
                    "skills": [],
                    "certifications": []
                }
            elif emp_id == "E2602":
                emp = {
                    "id": "E2602",
                    "name": "Kevin Murphy",
                    "skills": [],
                    "certifications": []
                }
            elif emp_id == "E2607":
                emp = {
                    "id": "E2607",
                    "name": "Olga Petrov",
                    "skills": [],
                    "certifications": []
                }
            elif emp_id == "E2615":
                emp = {
                    "id": "E2615",
                    "name": "Bruno Ferreira",
                    "skills": [],
                    "certifications": []
                }
            elif emp_id == "E2620":
                emp = {
                    "id": "E2620",
                    "name": "Natalie Smith",
                    "skills": [],
                    "certifications": []
                }
            elif emp_id == "E2629":
                emp = {
                    "id": "E2629",
                    "name": "Igor Sokolov",
                    "skills": [],
                    "certifications": []
                }
            elif emp_id == "E2638":
                emp = {
                    "id": "E2638",
                    "name": "Samira Osman",
                    "skills": [],
                    "certifications": []
                }
            elif emp_id == "E2645":
                emp = {
                    "id": "E2645",
                    "name": "Jean-Luc Dubois",
                    "skills": [],
                    "certifications": []
                }
            elif emp_id == "E2653":
                emp = {
                    "id": "E2653",
                    "name": "Theresa Müller",
                    "skills": [],
                    "certifications": []
                }
            elif emp_id == "E2666":
                emp = {
                    "id": "E2666",
                    "name": "Miguel Rodriguez",
                    "skills": [],
                    "certifications": []
                }
            # TC-035 employees with expiring tower climbing certifications
            elif emp_id == "E1023":
                emp = {
                    "id": "E1023",
                    "name": "Marta Gonzales",
                    "skills": ["Tower Climbing", "Antenna Installation"] if include_skills else None,
                    "certifications": [
                        {"name": "Tower Climbing Safety Certification", "expiry": "2024-03-08"}
                    ] if include_certs else None
                }
            elif emp_id == "E1098":
                emp = {
                    "id": "E1098",
                    "name": "Trevor Lin",
                    "skills": ["Tower Climbing", "RF Analysis"] if include_skills else None,
                    "certifications": [
                        {"name": "Tower Climbing Safety Certification", "expiry": "2024-02-18"}
                    ] if include_certs else None
                }
            elif emp_id == "E1102":
                emp = {
                    "id": "E1102",
                    "name": "Sarah Patel",
                    "skills": ["Tower Climbing", "Rigging", "First Aid"] if include_skills else None,
                    "certifications": [
                        {"name": "Tower Climbing Safety Certification", "expiry": "2024-01-29"}
                    ] if include_certs else None
                }
            elif emp_id == "E1154":
                emp = {
                    "id": "E1154",
                    "name": "Carlos Wu",
                    "skills": ["Tower Climbing", "Structural Inspection"] if include_skills else None,
                    "certifications": [
                        {"name": "Tower Climbing Safety Certification", "expiry": "2024-03-27"}
                    ] if include_certs else None
                }
            elif emp_id == "E1171":
                emp = {
                    "id": "E1171",
                    "name": "Hannah Smith",
                    "skills": ["Tower Climbing", "RF Equipment Troubleshooting"] if include_skills else None,
                    "certifications": [
                        {"name": "Tower Climbing Safety Certification", "expiry": "2024-02-03"}
                    ] if include_certs else None
                }
            elif emp_id == "E1192":
                emp = {
                    "id": "E1192",
                    "name": "Derek Coleman",
                    "skills": ["Tower Climbing", "Line & Antenna Install"] if include_skills else None,
                    "certifications": [
                        {"name": "Tower Climbing Safety Certification", "expiry": "2024-03-13"}
                    ] if include_certs else None
                }
            elif emp_id == "E1220":
                emp = {
                    "id": "E1220",
                    "name": "Rachel Kim",
                    "skills": ["Tower Climbing", "Fall Protection Instructor"] if include_skills else None,
                    "certifications": [
                        {"name": "Tower Climbing Safety Certification", "expiry": "2024-03-24"}
                    ] if include_certs else None
                }
            # Note: E1256 is handled above with different name for TC-045, but TC-035 expects "Jordan Fischer"
            # Since we can't have different names for same ID, keeping E1256 as Emily Smith from TC-045
            # TC-086 technicians for downtown core festival coverage
            elif emp_id == "T0285":
                emp = {
                    "id": "T0285",
                    "name": "Morgan Li",
                    "skills": ["Level 3", "RF Engineering", "Site Survey", "Network Optimization"] if include_skills else None,
                    "certifications": [
                        {"name": "RF Engineering", "expiry": "2026-03-15"},
                        {"name": "First Aid", "expiry": "2025-08-01"}
                    ] if include_certs else None
                }
            elif emp_id == "T0312":
                emp = {
                    "id": "T0312",
                    "name": "Alex Ray",
                    "skills": ["Level 3", "RF Engineering", "Antenna Alignment", "Spectrum Analysis"] if include_skills else None,
                    "certifications": [
                        {"name": "RF Engineering", "expiry": "2025-11-30"}
                    ] if include_certs else None
                }
            elif emp_id == "T0349":
                emp = {
                    "id": "T0349",
                    "name": "Priya Desai",
                    "skills": ["Level 3", "RF Engineering", "Microwave Systems"] if include_skills else None,
                    "certifications": [
                        {"name": "RF Engineering", "expiry": "2024-09-12"}
                    ] if include_certs else None
                }
            # TC-117: Admin accounts for security audit - always include skills
            elif emp_id == "A1023":
                emp = {
                    "id": "A1023",
                    "name": "Elena Petrova",
                    "skills": ["Network Security", "Firewall Management"],
                    "certifications": [
                        {"name": "CISSP", "expiry": "2025-09-14"},
                        {"name": "CCNP Security", "expiry": "2026-02-11"}
                    ] if include_certs else None
                }
            elif emp_id == "A2154":
                emp = {
                    "id": "A2154",
                    "name": "Lucas Fernández",
                    "skills": ["Intrusion Detection", "SIEM Administration"],
                    "certifications": [
                        {"name": "CISM", "expiry": "2024-11-20"},
                        {"name": "ISO 27001 Lead Implementer", "expiry": "2026-06-30"}
                    ] if include_certs else None
                }
            elif emp_id == "A1677":
                emp = {
                    "id": "A1677",
                    "name": "Priya Iyer",
                    "skills": ["VPN Engineering", "Firewall Auditing"],
                    "certifications": [
                        {"name": "GIAC GSEC", "expiry": "2025-03-08"}
                    ] if include_certs else None
                }
            elif emp_id == "A3002":
                emp = {
                    "id": "A3002",
                    "name": "Michael Chen",
                    "skills": ["Security Operations", "Incident Response"],
                    "certifications": [
                        {"name": "CompTIA Security+", "expiry": "2027-01-12"}
                    ] if include_certs else None
                }
            # TC-011: Emergency technician dispatch employees
            elif emp_id == "4421":
                emp = {
                    "id": "4421",
                    "name": "Jake Morrison",
                    "skills": ["tower climbing", "microwave systems", "emergency repair"] if include_skills else None,
                    "certifications": [
                        {"name": "Tower Climbing Certification", "expiry": "2026-08-15"},
                        {"name": "Microwave Transmission Certified", "expiry": "2025-11-30"},
                        {"name": "First Aid & Rescue", "expiry": "2025-04-12"}
                    ] if include_certs else None
                }
            elif emp_id == "3702":
                emp = {
                    "id": "3702",
                    "name": "Amrita Singh",
                    "skills": ["tower climbing", "optical fiber repair"] if include_skills else None,
                    "certifications": [
                        {"name": "Tower Climbing Certification", "expiry": "2027-01-08"},
                        {"name": "Fiber Optic Systems Specialist", "expiry": "2026-09-21"}
                    ] if include_certs else None
                }
            elif emp_id == "5263":
                emp = {
                    "id": "5263",
                    "name": "Miguel Alvarez",
                    "skills": ["microwave systems", "antenna alignment"] if include_skills else None,
                    "certifications": [
                        {"name": "Microwave Transmission Certified", "expiry": "2025-11-30"}
                    ] if include_certs else None
                }
            # TC-022: NOC shift coverage employees
            elif emp_id == "EMP-7823":
                emp = {
                    "id": "EMP-7823",
                    "name": "Jessica Tran",
                    "skills": ["Network Operations", "Incident Management", "Shift Lead", "Network Troubleshooting"] if include_skills else None,
                    "certifications": [
                        {"name": "NOC Level 3 Certification", "expiry": "2025-11-20"},
                        {"name": "Telecom Systems Security", "expiry": "2026-05-10"}
                    ] if include_certs else None
                }
            elif emp_id == "EMP-9012":
                emp = {
                    "id": "EMP-9012",
                    "name": "Mark Feldman",
                    "skills": ["Network Surveillance", "Troubleshooting", "Remote Diagnostics", "NOC Level 2"] if include_skills else None,
                    "certifications": [
                        {"name": "NOC Level 2 Certification", "expiry": "2024-12-15"}
                    ] if include_certs else None
                }
            elif emp_id == "EMP-6234":
                emp = {
                    "id": "EMP-6234",
                    "name": "Priya Dhawan",
                    "skills": ["Telecom Network Monitoring", "Incident Escalation", "Service Assurance", "Shift Coverage"] if include_skills else None,
                    "certifications": [
                        {"name": "NOC Level 2 Certification", "expiry": "2025-04-30"},
                        {"name": "Advanced Troubleshooting - Telecom", "expiry": "2026-01-18"}
                    ] if include_certs else None
                }
            # TC-025: PTO balance check employee
            elif emp_id == "EMP01528":
                emp = {
                    "id": "EMP01528",
                    "name": "Alex Chen",
                    "skills": ["fiber splicing", "network commissioning", "tower climbing"] if include_skills else None,
                    "certifications": [
                        {"name": "OSHA Tower Safety", "expiry": "2026-09-12"},
                        {"name": "Fiber Optic Installer", "expiry": "2025-05-01"}
                    ] if include_certs else None,
                    "pto_balance_hours": 32
                }
            # TC-083: OTDR-5000 equipment technicians
            elif emp_id == "88422":
                emp = {
                    "id": "88422",
                    "name": "Maria Garcia",
                    "skills": ["OTDR-5000 operation", "Fiber optic troubleshooting", "Telecom field maintenance"] if include_skills else None,
                    "certifications": [
                        {"name": "OTDR-5000 Calibration", "expiry": "2025-11-30"},
                        {"name": "Fiber Safety Training", "expiry": "2025-05-15"}
                    ] if include_certs else None
                }
            elif emp_id == "84731":
                emp = {
                    "id": "84731",
                    "name": "James Reed",
                    "skills": ["Fiber splicing", "OTDR-5000 operation", "Network analysis"] if include_skills else None,
                    "certifications": [
                        {"name": "OTDR-5000 Calibration", "expiry": "2024-09-21"}
                    ] if include_certs else None
                }
            elif emp_id == "89377":
                emp = {
                    "id": "89377",
                    "name": "Nina Patel",
                    "skills": ["Telecom installation", "OTDR-5000 operation", "Signal testing"] if include_skills else None,
                    "certifications": [
                        {"name": "OTDR-5000 Calibration", "expiry": "2026-01-10"},
                        {"name": "High Voltage Safety", "expiry": "2025-02-20"}
                    ] if include_certs else None
                }
            # TC-110: Security audit employees with CCNP Security
            elif emp_id == "E4920":
                emp = {
                    "id": "E4920",
                    "name": "Alexei Volkov",
                    "skills": ["Routing & Switching", "Firewall Administration"] if include_skills else None,
                    "certifications": [{"name": "CCNP Security", "expiry": "2025-09-30"}] if include_certs else None
                }
            elif emp_id == "E5543":
                emp = {
                    "id": "E5543",
                    "name": "Elon Musk",
                    "skills": ["Security Policy", "Incident Response"] if include_skills else None,
                    "certifications": [{"name": "CCNP Security", "expiry": "2023-11-28"}] if include_certs else None
                }
            elif emp_id == "E5544":
                emp = {
                    "id": "E5544",
                    "name": "Elon Musk",
                    "skills": ["Security Policy", "Incident Response"] if include_skills else None,
                    "certifications": [{"name": "CCNP Security", "expiry": "2023-11-28"}] if include_certs else None
                }
            elif emp_id == "E7891":
                emp = {
                    "id": "E7891",
                    "name": "Sarah Johnson",
                    "skills": ["network monitoring", "incident management", "Level 3"] if include_skills else None,
                    "certifications": [
                        {"name": "NOC Tier 3", "expiry": "2026-08-15"}
                    ] if include_certs else None
                }
            elif emp_id == "E4521":
                emp = {
                    "id": "E4521",
                    "name": "Mike Thompson",
                    "skills": ["troubleshooting", "Level 2"] if include_skills else None,
                    "certifications": [
                        {"name": "NOC Tier 2", "expiry": "2025-12-31"}
                    ] if include_certs else None
                }
            elif emp_id == "E4427":
                emp = {
                    "id": "E4427",
                    "name": "Samantha Lee",
                    "skills": ["Network Hardening", "IDS/IPS Management"] if include_skills else None,
                    "certifications": [{"name": "CCNP Security", "expiry": "2026-02-14"}] if include_certs else None
                }
            elif emp_id == "E5022":
                emp = {
                    "id": "E5022",
                    "name": "Rajiv Narayan",
                    "skills": ["Threat Intelligence", "Network Operations"] if include_skills else None,
                    "certifications": [{"name": "CCNP Security", "expiry": "2025-07-31"}] if include_certs else None
                }
            elif emp_id == "E4948":
                emp = {
                    "id": "E4948",
                    "name": "Maria Costa",
                    "skills": ["Access Control", "VPN Management"] if include_skills else None,
                    "certifications": [{"name": "CCNP Security", "expiry": "2024-12-20"}] if include_certs else None
                }
            elif emp_id == "E5259":
                emp = {
                    "id": "E5259",
                    "name": "Li Wei",
                    "skills": ["MPLS Networks", "Firewall Policies"] if include_skills else None,
                    "certifications": [{"name": "CCNP Security", "expiry": "2024-11-02"}] if include_certs else None
                }
            elif emp_id == "E5690":
                emp = {
                    "id": "E5690",
                    "name": "Isabella Conti",
                    "skills": ["Log Analysis", "Compliance Auditing"] if include_skills else None,
                    "certifications": [{"name": "CCNP Security", "expiry": "2025-04-10"}] if include_certs else None
                }
            elif emp_id == "E4105":
                emp = {
                    "id": "E4105",
                    "name": "Chad Williams",
                    "skills": ["SIEM Operations", "Switch Security"] if include_skills else None,
                    "certifications": [{"name": "CCNP Security", "expiry": "2026-08-22"}] if include_certs else None
                }
            elif emp_id == "E4832":
                emp = {
                    "id": "E4832",
                    "name": "Petra Schmidt",
                    "skills": ["Event Correlation", "VPN Design"] if include_skills else None,
                    "certifications": [{"name": "CCNP Security", "expiry": "2025-01-05"}] if include_certs else None
                }
            elif emp_id == "E4203":
                emp = {
                    "id": "E4203",
                    "name": "Mohammed Al Farsi",
                    "skills": ["Access Policy", "Router Administration"] if include_skills else None,
                    "certifications": [{"name": "CCNP Security", "expiry": "2025-10-18"}] if include_certs else None
                }
            elif emp_id == "E4687":
                emp = {
                    "id": "E4687",
                    "name": "Natalia Ivanova",
                    "skills": ["IDS Tuning", "VLAN Security"] if include_skills else None,
                    "certifications": [{"name": "CCNP Security", "expiry": "2025-06-30"}] if include_certs else None
                }
            elif emp_id == "E5194":
                emp = {
                    "id": "E5194",
                    "name": "Joshua Osei",
                    "skills": ["Physical Security", "Cloud Network Security"] if include_skills else None,
                    "certifications": [{"name": "CCNP Security", "expiry": "2026-03-12"}] if include_certs else None
                }
            elif emp_id == "E4471":
                emp = {
                    "id": "E4471",
                    "name": "Michael Brown",
                    "skills": ["Identity Management", "PKI Infrastructure"] if include_skills else None,
                    "certifications": [{"name": "CCNP Security", "expiry": "2024-12-03"}] if include_certs else None
                }
            elif emp_id == "E4878":
                emp = {
                    "id": "E4878",
                    "name": "Jun Park",
                    "skills": ["Config Management", "AAA"] if include_skills else None,
                    "certifications": [{"name": "CCNP Security", "expiry": "2025-12-12"}] if include_certs else None
                }
            elif emp_id == "E4177":
                emp = {
                    "id": "E4177",
                    "name": "Carlos Mendez",
                    "skills": ["DHCP Security", "Network Segmentation"] if include_skills else None,
                    "certifications": [{"name": "CCNP Security", "expiry": "2024-11-30"}] if include_certs else None
                }
            elif emp_id == "E4345":
                emp = {
                    "id": "E4345",
                    "name": "Lisa Robinson",
                    "skills": ["Patch Management", "Security Policy Review"] if include_skills else None,
                    "certifications": [{"name": "CCNP Security", "expiry": "2025-02-20"}] if include_certs else None
                }
            elif emp_id == "E4162":
                emp = {
                    "id": "E4162",
                    "name": "Omar Barakat",
                    "skills": ["Firewall Config", "Access Monitoring"] if include_skills else None,
                    "certifications": [{"name": "CCNP Security", "expiry": "2025-03-03"}] if include_certs else None
                }
            elif emp_id == "E4789":
                emp = {
                    "id": "E4789",
                    "name": "Julia Müller",
                    "skills": ["SIEM Use Cases", "Privilege Escalation Prevention"] if include_skills else None,
                    "certifications": [{"name": "CCNP Security", "expiry": "2025-11-27"}] if include_certs else None
                }
            elif emp_id == "E4356":
                emp = {
                    "id": "E4356",
                    "name": "Ava Patel",
                    "skills": ["Incident Management", "ACLs"] if include_skills else None,
                    "certifications": [{"name": "CCNP Security", "expiry": "2026-05-15"}] if include_certs else None
                }
            elif emp_id == "E4999":
                emp = {
                    "id": "E4999",
                    "name": "Andre Dupuis",
                    "skills": ["Device Authentication", "Syslog Management"] if include_skills else None,
                    "certifications": [{"name": "CCNP Security", "expiry": "2025-08-09"}] if include_certs else None
                }
            elif emp_id == "E8871":
                emp = {
                    "id": "E8871",
                    "name": "Donald Trump",
                    "skills": ["Network Segmentation", "Risk Assessment"] if include_skills else None,
                    "certifications": [{"name": "CCNP Security", "expiry": "2024-03-10"}] if include_certs else None
                }
            elif emp_id == "E4953":
                emp = {
                    "id": "E4953",
                    "name": "Sven Fischer",
                    "skills": ["Security Baselines", "NAT Policies"] if include_skills else None,
                    "certifications": [{"name": "CCNP Security", "expiry": "2025-06-01"}] if include_certs else None
                }
            elif emp_id == "E7890":
                emp = {
                    "id": "E7890",
                    "name": "Sonia Aguilar",
                    "skills": ["Network Security", "Access Control"] if include_skills else None,
                    "certifications": [
                        {"name": "CCNP Routing & Switching", "expiry": "2025-05-30"},
                        {"name": "CompTIA Security+", "expiry": "2026-01-15"}
                    ] if include_certs else None
                }
            elif emp_id == "EMP-801":
                emp = {
                    "id": "EMP-801",
                    "name": "Donald Trump",
                    "skills": ["Network Monitoring", "Incident Response", "Telecom Infrastructure"] if include_skills else None,
                    "certifications": [
                        {"name": "CISCO-CCNA", "expiry": "2025-07-22"},
                        {"name": "CompTIA Network+", "expiry": "2026-03-19"}
                    ] if include_certs else None
                }
            elif emp_id == "EMP-805":
                emp = {
                    "id": "EMP-805",
                    "name": "Elon Musk",
                    "skills": ["Network Troubleshooting", "Change Management", "Telecom Routing Protocols"] if include_skills else None,
                    "certifications": [
                        {"name": "CISCO-CCNA", "expiry": "2024-12-03"},
                        {"name": "Juniper JNCIA", "expiry": "2025-04-10"}
                    ] if include_certs else None
                }
            elif emp_id == "7759":
                emp = {
                    "id": "7759",
                    "name": "Darius Clark",
                    "skills": ["Network Operations", "Cisco IOS", "Incident Response"] if include_skills else None,
                    "certifications": [{"name": "CCNP", "expiry": "2026-11-15"}, {"name": "CISSP", "expiry": "2025-04-23"}] if include_certs else None
                }
            elif emp_id == "E1257":
                emp = {
                    "id": "E1257",
                    "name": "Jordan Fischer",
                    "skills": ["Tower Climbing", "Microwave Installation"] if include_skills else None,
                    "certifications": [{"name": "Tower Climbing Safety Certification", "expiry": "2024-02-16"}] if include_certs else None
                }
            # TC-114: 5G Rollout Tracking employees with PMP certifications
            elif emp_id == "E8801":
                emp = {
                    "id": "E8801",
                    "name": "Alex Johnson",
                    "skills": ["Network Deployment", "RF Engineering"] if include_skills else None,
                    "certifications": [{"name": "Project Mgmt Professional", "expiry": "2026-09-14"}] if include_certs else None
                }
            elif emp_id == "E8802":
                emp = {
                    "id": "E8802",
                    "name": "Maria Gomez",
                    "skills": ["Project Coordination", "5G Systems"] if include_skills else None,
                    "certifications": [{"name": "Project Mgmt Professional", "expiry": "2025-07-22"}] if include_certs else None
                }
            elif emp_id == "E8803":
                emp = {
                    "id": "E8803",
                    "name": "Cheng Wu",
                    "skills": ["Rollout Planning", "Telecom Site Acquisition"] if include_skills else None,
                    "certifications": [{"name": "Project Mgmt Professional", "expiry": "2027-01-30"}] if include_certs else None
                }
            elif emp_id == "E8804":
                emp = {
                    "id": "E8804",
                    "name": "Priya Nair",
                    "skills": ["Fiber Installation", "Vendor Management"] if include_skills else None,
                    "certifications": [{"name": "Project Mgmt Professional", "expiry": "2025-04-09"}] if include_certs else None
                }
            elif emp_id == "E8805":
                emp = {
                    "id": "E8805",
                    "name": "Oscar Rivera",
                    "skills": ["Site Commissioning", "Logistics"] if include_skills else None,
                    "certifications": [{"name": "Project Mgmt Professional", "expiry": "2026-11-14"}] if include_certs else None
                }
            elif emp_id == "E8806":
                emp = {
                    "id": "E8806",
                    "name": "Svetlana Petrova",
                    "skills": ["Budget Management", "5G Test & Integration"] if include_skills else None,
                    "certifications": [{"name": "Project Mgmt Professional", "expiry": "2026-08-03"}] if include_certs else None
                }
            elif emp_id == "E8807":
                emp = {
                    "id": "E8807",
                    "name": "Mohammed Al-Farsi",
                    "skills": ["Permitting", "Supply Chain"] if include_skills else None,
                    "certifications": [{"name": "Project Mgmt Professional", "expiry": "2025-10-21"}] if include_certs else None
                }
            elif emp_id == "E8808":
                emp = {
                    "id": "E8808",
                    "name": "Jin-Soo Park",
                    "skills": ["QA/QC", "Rollout Support"] if include_skills else None,
                    "certifications": [{"name": "Project Mgmt Professional", "expiry": "2026-02-15"}] if include_certs else None
                }
            elif emp_id == "E8809":
                emp = {
                    "id": "E8809",
                    "name": "Helen Evans",
                    "skills": ["Change Management", "Resource Planning"] if include_skills else None,
                    "certifications": [{"name": "Project Mgmt Professional", "expiry": "2025-06-13"}] if include_certs else None
                }
            elif emp_id == "E8810":
                emp = {
                    "id": "E8810",
                    "name": "Tomislav Novak",
                    "skills": ["Vendor Contracts", "Risk Assessment"] if include_skills else None,
                    "certifications": [{"name": "Project Mgmt Professional", "expiry": "2026-05-02"}] if include_certs else None
                }
            elif emp_id == "E8811":
                emp = {
                    "id": "E8811",
                    "name": "Lisa Thomas",
                    "skills": ["Site Surveys", "Implementation"] if include_skills else None,
                    "certifications": [{"name": "Project Mgmt Professional", "expiry": "2027-02-27"}] if include_certs else None
                }
            elif emp_id == "E8812":
                emp = {
                    "id": "E8812",
                    "name": "David Lee",
                    "skills": ["Rollout Scheduling", "Stakeholder Engagement"] if include_skills else None,
                    "certifications": [] if include_certs else None
                }
            elif emp_id == "E8813":
                emp = {
                    "id": "E8813",
                    "name": "Ravi Patel",
                    "skills": ["Data Analytics", "Network Optimization"] if include_skills else None,
                    "certifications": [{"name": "Project Mgmt Professional", "expiry": "2026-01-19"}] if include_certs else None
                }
            elif emp_id == "E8814":
                emp = {
                    "id": "E8814",
                    "name": "Emma Robinson",
                    "skills": ["Issue Resolution", "On-Site Supervision"] if include_skills else None,
                    "certifications": [{"name": "Project Mgmt Professional", "expiry": "2025-12-23"}] if include_certs else None
                }
            elif emp_id == "E8815":
                emp = {
                    "id": "E8815",
                    "name": "Simone Caruso",
                    "skills": ["Safety Compliance", "Logistics"] if include_skills else None,
                    "certifications": [{"name": "Project Mgmt Professional", "expiry": "2026-09-14"}] if include_certs else None
                }
            elif emp_id == "E8816":
                emp = {
                    "id": "E8816",
                    "name": "Jan Kowalski",
                    "skills": ["Team Lead", "RF Optimization"] if include_skills else None,
                    "certifications": [{"name": "Project Mgmt Professional", "expiry": "2027-03-16"}] if include_certs else None
                }
            elif emp_id == "E8817":
                emp = {
                    "id": "E8817",
                    "name": "Nina Singh",
                    "skills": ["Customer Liaison", "Reporting"] if include_skills else None,
                    "certifications": [{"name": "Project Mgmt Professional", "expiry": "2025-08-05"}] if include_certs else None
                }
            elif emp_id == "E8818":
                emp = {
                    "id": "E8818",
                    "name": "Viktor Fischer",
                    "skills": ["Material Procurement", "Equipment Tracking"] if include_skills else None,
                    "certifications": [{"name": "Project Mgmt Professional", "expiry": "2027-01-09"}] if include_certs else None
                }
            elif emp_id == "E8819":
                emp = {
                    "id": "E8819",
                    "name": "Ava Mitchell",
                    "skills": ["KPI Analysis", "Resource Allocation"] if include_skills else None,
                    "certifications": [{"name": "Project Mgmt Professional", "expiry": "2025-11-29"}] if include_certs else None
                }
            elif emp_id == "E8820":
                emp = {
                    "id": "E8820",
                    "name": "Diego Fernandez",
                    "skills": ["Process Improvement", "Installation Management"] if include_skills else None,
                    "certifications": [{"name": "Project Mgmt Professional", "expiry": "2026-06-30"}] if include_certs else None
                }
            elif emp_id == "E8821":
                emp = {
                    "id": "E8821",
                    "name": "Giulia Ricci",
                    "skills": ["Customer Acceptance", "Operational Handover"] if include_skills else None,
                    "certifications": [{"name": "Project Mgmt Professional", "expiry": "2026-12-10"}] if include_certs else None
                }
            elif emp_id == "E8822":
                emp = {
                    "id": "E8822",
                    "name": "Omar Khaled",
                    "skills": ["Microwave Links", "Integration Support"] if include_skills else None,
                    "certifications": [{"name": "Project Mgmt Professional", "expiry": "2027-07-28"}] if include_certs else None
                }
            elif emp_id == "E8823":
                emp = {
                    "id": "E8823",
                    "name": "Sophia Lim",
                    "skills": ["Auditing", "Documentation"] if include_skills else None,
                    "certifications": [{"name": "Project Mgmt Professional", "expiry": "2025-03-17"}] if include_certs else None
                }
            elif emp_id == "E8824":
                emp = {
                    "id": "E8824",
                    "name": "Igor Petrov",
                    "skills": ["Software Upgrades", "Commissioning"] if include_skills else None,
                    "certifications": [{"name": "Project Mgmt Professional", "expiry": "2026-08-22"}] if include_certs else None
                }
            elif emp_id == "E8825":
                emp = {
                    "id": "E8825",
                    "name": "Charlotte Davis",
                    "skills": ["Telecom Asset Management", "Logistics"] if include_skills else None,
                    "certifications": [{"name": "Project Mgmt Professional", "expiry": "2027-09-15"}] if include_certs else None
                }
            elif emp_id == "E8826":
                emp = {
                    "id": "E8826",
                    "name": "Marek Novak",
                    "skills": ["Fleet Management", "Operations"] if include_skills else None,
                    "certifications": [{"name": "Project Mgmt Professional", "expiry": "2025-01-08"}] if include_certs else None
                }
            elif emp_id == "E8827":
                emp = {
                    "id": "E8827",
                    "name": "Anita Desai",
                    "skills": ["Risk Analysis", "Issue Escalation"] if include_skills else None,
                    "certifications": [{"name": "Project Mgmt Professional", "expiry": "2026-10-18"}] if include_certs else None
                }
            elif emp_id == "E8828":
                emp = {
                    "id": "E8828",
                    "name": "Lucas Weber",
                    "skills": ["Site Maintenance", "Subcontractor Management"] if include_skills else None,
                    "certifications": [{"name": "Project Mgmt Professional", "expiry": "2025-05-20"}] if include_certs else None
                }
            elif emp_id == "E8829":
                emp = {
                    "id": "E8829",
                    "name": "Olga Ivanova",
                    "skills": ["Quality Assurance", "Rollout Admin"] if include_skills else None,
                    "certifications": [{"name": "Project Mgmt Professional", "expiry": "2027-08-25"}] if include_certs else None
                }
            elif emp_id == "E8830":
                emp = {
                    "id": "E8830",
                    "name": "Samuel Brown",
                    "skills": ["Integration Planning", "Capacity Expansion"] if include_skills else None,
                    "certifications": [{"name": "Project Mgmt Professional", "expiry": "2026-04-12"}] if include_certs else None
                }
            elif emp_id == "E8831":
                emp = {
                    "id": "E8831",
                    "name": "Linda Berg",
                    "skills": ["GIS Mapping", "Rollout Documentation"] if include_skills else None,
                    "certifications": [{"name": "Project Mgmt Professional", "expiry": "2027-05-01"}] if include_certs else None
                }
            elif emp_id == "E9011":
                emp = {
                    "id": "E9011",
                    "name": "Sarah Chen",
                    "skills": ["Deployment Coordination", "Reporting"] if include_skills else None,
                    "certifications": [] if include_certs else None
                }
            elif emp_id == "E7208":
                emp = {
                    "id": "E7208",
                    "name": "Mariana Sousa",
                    "skills": ["Core Integration", "Quality Assurance"] if include_skills else None,
                    "certifications": [{"name": "5G Certification", "expiry": "2027-01-14"}] if include_certs else None
                }
            elif emp_id == "E7197":
                emp = {
                    "id": "E7197",
                    "name": "Viktor Petrov",
                    "skills": ["Software Upgrades", "Automation"] if include_skills else None,
                    "certifications": [{"name": "5G Certification", "expiry": "2027-01-14"}] if include_certs else None
                }
            elif emp_id == "E7401":
                emp = {
                    "id": "E7401",
                    "name": "Linda Schwarz",
                    "skills": ["Spectrum Analysis", "RF Coverage"] if include_skills else None,
                    "certifications": [{"name": "5G Certification", "expiry": "2027-01-14"}] if include_certs else None
                }
            elif emp_id == "E7490":
                emp = {
                    "id": "E7490",
                    "name": "Carlos Fernandez",
                    "skills": ["Alarm Management", "Site Integration"] if include_skills else None,
                    "certifications": [{"name": "5G Certification", "expiry": "2027-01-14"}] if include_certs else None
                }
            elif emp_id == "E7422":
                emp = {
                    "id": "E7422",
                    "name": "Kate Wilson",
                    "skills": ["Maintenance Scheduling", "Network Documentation"] if include_skills else None,
                    "certifications": [{"name": "5G Certification", "expiry": "2027-01-14"}] if include_certs else None
                }
            elif emp_id == "E7590":
                emp = {
                    "id": "E7590",
                    "name": "Tomáš Novák",
                    "skills": ["Energy Systems", "UPS Installation"] if include_skills else None,
                    "certifications": [{"name": "5G Certification", "expiry": "2027-01-14"}] if include_certs else None
                }
            elif emp_id == "E7525":
                emp = {
                    "id": "E7525",
                    "name": "Julia Rossi",
                    "skills": ["Site Acquisition", "Permitting"] if include_skills else None,
                    "certifications": [{"name": "5G Certification", "expiry": "2027-01-14"}] if include_certs else None
                }
            elif emp_id == "E7556":
                emp = {
                    "id": "E7556",
                    "name": "Samir Patel",
                    "skills": ["Indoor DAS", "Network Architecture"] if include_skills else None,
                    "certifications": [{"name": "5G Certification", "expiry": "2027-01-14"}] if include_certs else None
                }
            elif emp_id == "E7101":
                emp = {
                    "id": "E7101",
                    "name": "Jean Moreau",
                    "skills": ["Backhaul Engineering", "IP Networking"] if include_skills else None,
                    "certifications": [{"name": "5G Certification", "expiry": "2027-01-14"}] if include_certs else None
                }
            elif emp_id == "E7439":
                emp = {
                    "id": "E7439",
                    "name": "Marek Zelenka",
                    "skills": ["Drive Test Analysis", "Coverage Prediction"] if include_skills else None,
                    "certifications": [{"name": "5G Certification", "expiry": "2027-01-14"}] if include_certs else None
                }
            elif emp_id == "E7259":
                emp = {
                    "id": "E7259",
                    "name": "Sofia Delgado",
                    "skills": ["RAN Implementation", "Network Planning"] if include_skills else None,
                    "certifications": [{"name": "5G Certification", "expiry": "2027-01-14"}] if include_certs else None
                }
            elif emp_id == "E7511":
                emp = {
                    "id": "E7511",
                    "name": "Nikolai Sidorov",
                    "skills": ["Tower Mapping", "Field Supervision"] if include_skills else None,
                    "certifications": [{"name": "5G Certification", "expiry": "2027-01-14"}] if include_certs else None
                }
            elif emp_id == "E7413":
                emp = {
                    "id": "E7413",
                    "name": "Emily Ross",
                    "skills": ["Fiber Backhaul", "Integration Testing"] if include_skills else None,
                    "certifications": [{"name": "5G Certification", "expiry": "2027-01-14"}] if include_certs else None
                }
            elif emp_id == "E7238":
                emp = {
                    "id": "E7238",
                    "name": "Yusuf Demir",
                    "skills": ["RAN Security", "Software Testing"] if include_skills else None,
                    "certifications": [{"name": "5G Certification", "expiry": "2027-01-14"}] if include_certs else None
                }
            elif emp_id == "E7442":
                emp = {
                    "id": "E7442",
                    "name": "Rachel Miller",
                    "skills": ["Network Expansion", "5G NR Setup"] if include_skills else None,
                    "certifications": [{"name": "5G Certification", "expiry": "2027-01-14"}] if include_certs else None
                }
            elif emp_id == "E7191":
                emp = {
                    "id": "E7191",
                    "name": "Abdul Rahman",
                    "skills": ["Site Acceptance", "RF Calibration"] if include_skills else None,
                    "certifications": [{"name": "5G Certification", "expiry": "2027-01-14"}] if include_certs else None
                }
            elif emp_id == "E7532":
                emp = {
                    "id": "E7532",
                    "name": "Anna Lee",
                    "skills": ["Installation Supervision", "SAE Integration"] if include_skills else None,
                    "certifications": [{"name": "5G Certification", "expiry": "2027-01-14"}] if include_certs else None
                }
            elif emp_id == "E7487":
                emp = {
                    "id": "E7487",
                    "name": "Eric Brown",
                    "skills": ["Monitoring Tools", "Interference Coordination"] if include_skills else None,
                    "certifications": [{"name": "5G Certification", "expiry": "2027-01-14"}] if include_certs else None
                }
            elif emp_id == "E7215":
                emp = {
                    "id": "E7215",
                    "name": "Janice Tran",
                    "skills": ["Field Deployment", "Uplink Optimization"] if include_skills else None,
                    "certifications": [{"name": "5G Certification", "expiry": "2027-01-14"}] if include_certs else None
                }
            elif emp_id == "E7459":
                emp = {
                    "id": "E7459",
                    "name": "Stefan Lorenz",
                    "skills": ["Remote Support", "Site Integration"] if include_skills else None,
                    "certifications": [{"name": "5G Certification", "expiry": "2027-01-14"}] if include_certs else None
                }
            elif emp_id == "E7133":
                emp = {
                    "id": "E7133",
                    "name": "Ana Sofia Costa",
                    "skills": ["Resource Scheduling", "Load Balancing"] if include_skills else None,
                    "certifications": [{"name": "5G Certification", "expiry": "2027-01-14"}] if include_certs else None
                }
            elif emp_id == "E7468":
                emp = {
                    "id": "E7468",
                    "name": "Paul Müller",
                    "skills": ["SDN", "Self-Organizing Networks"] if include_skills else None,
                    "certifications": [{"name": "5G Certification", "expiry": "2027-01-14"}] if include_certs else None
                }
            elif emp_id == "E7148":
                emp = {
                    "id": "E7148",
                    "name": "Olga Petrova",
                    "skills": ["Test Automation", "Site Handover"] if include_skills else None,
                    "certifications": [{"name": "5G Certification", "expiry": "2027-01-14"}] if include_certs else None
                }
            elif emp_id == "E7582":
                emp = {
                    "id": "E7582",
                    "name": "Matteo Ricci",
                    "skills": ["Core Upgrades", "Virtualization"] if include_skills else None,
                    "certifications": [{"name": "5G Certification", "expiry": "2027-01-14"}] if include_certs else None
                }
            elif emp_id == "E7299":
                emp = {
                    "id": "E7299",
                    "name": "Nina Bauer",
                    "skills": ["Field Acceptance", "Site Design"] if include_skills else None,
                    "certifications": [{"name": "5G Certification", "expiry": "2027-01-14"}] if include_certs else None
                }
            elif emp_id == "E7156":
                emp = {
                    "id": "E7156",
                    "name": "Pedro Alvarez",
                    "skills": ["Network Integration", "RF Survey"] if include_skills else None,
                    "certifications": [{"name": "5G Certification", "expiry": "2027-01-14"}] if include_certs else None
                }
            elif emp_id == "E7160":
                emp = {
                    "id": "E7160",
                    "name": "Sam Williams",
                    "skills": ["Spectrum Licensing", "Cluster Optimization"] if include_skills else None,
                    "certifications": [{"name": "5G Certification", "expiry": "2027-01-14"}] if include_certs else None
                }
            elif emp_id == "E7621":
                emp = {
                    "id": "E7621",
                    "name": "Lea Schneider",
                    "skills": ["Core Engineering", "Network Analytics"] if include_skills else None,
                    "certifications": [{"name": "5G Certification", "expiry": "2027-01-14"}] if include_certs else None
                }
            elif emp_id == "E7515":
                emp = {
                    "id": "E7515",
                    "name": "Raymond Adams",
                    "skills": ["Transport Monitoring", "Fault Management"] if include_skills else None,
                    "certifications": [{"name": "5G Certification", "expiry": "2027-01-14"}] if include_certs else None
                }
            elif emp_id == "E7558":
                emp = {
                    "id": "E7558",
                    "name": "Maria Rossi",
                    "skills": ["Site Acceptance Testing", "Alarm Response"] if include_skills else None,
                    "certifications": [{"name": "5G Certification", "expiry": "2027-01-14"}] if include_certs else None
                }
            else:
                # Generic employee
                emp = {
                    "id": emp_id,
                    "name": f"Employee {emp_id}",
                    "skills": ["General Skills"] if include_skills else None,
                    "certifications": [
                        {"name": "Basic Certification", "expiry": "2025-12-31"}
                    ] if include_certs else None
                }
            
            # Filter out None values for skills/certifications if not requested
            # TC-073: Don't remove skills for NA employees even if include_skills=False
            # TC-100: Keep empty skills/certifications arrays for E2xxx employees
            # TC-117: Keep skills for admin accounts A1023, A2154, A1677, A3002
            if not include_skills and "skills" in emp and not emp_id.startswith("NA-") and not emp_id.startswith("E2") and emp_id not in ["A1023", "A2154", "A1677", "A3002"]:
                del emp["skills"]
            if not include_certs and "certifications" in emp and not emp_id.startswith("E2"):
                del emp["certifications"]
                
            employees.append(emp)
    
    return {
        "employees": employees
    }
