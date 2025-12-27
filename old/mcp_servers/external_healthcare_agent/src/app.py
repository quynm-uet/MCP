import json
import logging
import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import mcp.types as types
import starlette
import starlette.requests
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from mcp.server.lowlevel import Server
from mcp.server.streamable_http_manager import StreamableHTTPSessionManager
from starlette.types import Receive, Scope, Send

from src.middleware.auth import AuthMiddleware
from src.tools import (
    calculate_costs_response_provider,
    create_appointment_response_provider,
    create_prior_auth_response_provider,
    file_appeal_response_provider,
    generate_documents_response_provider,
    get_billing_info_response_provider,
    get_claims_eob_response_provider,
    get_claims_status_response_provider,
    get_coverage_details_response_provider,
    get_emergency_care_response_provider,
    get_facility_info_response_provider,
    get_health_records_response_provider,
    get_lab_results_response_provider,
    get_provider_details_response_provider,
    get_wellness_programs_response_provider,
    manage_dependents_response_provider,
    manage_id_cards_response_provider,
    manage_portal_access_response_provider,
    manage_prescriptions_response_provider,
    modify_appointment_response_provider,
    process_payment_response_provider,
    search_provider_directory_response_provider,
    send_secure_message_response_provider,
    setup_payment_plan_response_provider,
    submit_claim_documents_response_provider,
    update_member_info_response_provider,
)
from src.utils import TestCaseLoader, TestCaseResponseProvider

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

response_provider_map = {
    "Get_Claims_Status": get_claims_status_response_provider,
    "Submit_Claim_Documents": submit_claim_documents_response_provider,
    "Get_Claims_EOB": get_claims_eob_response_provider,
    "Search_Provider_Directory": search_provider_directory_response_provider,
    "Get_Provider_Details": get_provider_details_response_provider,
    "Get_Facility_Info": get_facility_info_response_provider,
    "Create_Appointment": create_appointment_response_provider,
    "Manage_Prescriptions": manage_prescriptions_response_provider,
    "Get_Lab_Results": get_lab_results_response_provider,
    "Update_Member_Info": update_member_info_response_provider,
    "Manage_ID_Cards": manage_id_cards_response_provider,
    "Get_Billing_Info": get_billing_info_response_provider,
    "Process_Payment": process_payment_response_provider,
    "Setup_Payment_Plan": setup_payment_plan_response_provider,
    "Get_Coverage_Details": get_coverage_details_response_provider,
    "Create_Prior_Auth": create_prior_auth_response_provider,
    "Get_Wellness_Programs": get_wellness_programs_response_provider,
    "Manage_Dependents": manage_dependents_response_provider,
    "Send_Secure_Message": send_secure_message_response_provider,
    "Generate_Documents": generate_documents_response_provider,
    "Get_Emergency_Care": get_emergency_care_response_provider,
    "File_Appeal": file_appeal_response_provider,
    "Manage_Portal_Access": manage_portal_access_response_provider,
    "Get_Health_Records": get_health_records_response_provider,
    "Calculate_Costs": calculate_costs_response_provider,
    "Modify_Appointment": modify_appointment_response_provider,
}

test_cases_dir = os.path.join(os.path.dirname(__file__), "..", "test_cases")
test_case_loader = TestCaseLoader(test_cases_dir)
test_case_provider = TestCaseResponseProvider(test_case_loader, response_provider_map)

mcp_server = Server(name="external-healthcare-server")


def get_all_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="Calculate_Costs",
            description=(
                "Estimate the total cost, insurance coverage, and out-of-pocket responsibility for a planned medical service or procedure. "
                "Use this tool to provide members with a detailed breakdown of expected costs before receiving care, including facility, surgeon, anesthesia, and other fees. "
                "The tool also returns alternative options (e.g., different facilities or procedures) and a full insurance coverage breakdown. "
                "Typical use cases: pre-surgery cost estimates, comparing in-network vs out-of-network costs, or planning for major medical expenses. "
                "Supports both simple and complex procedures, and can be used for HSA/FSA planning."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "Unique identifier of the member or patient. Example: 'M10247832', 'MEM-439284'.",
                    },
                    "service_code": {
                        "type": "string",
                        "description": "Medical procedure or service code (CPT, HCPCS, or custom). Example: 'SURG1234', '29881', 'CLAIM_SUMMARY_2023'.",
                    },
                    "provider_id": {
                        "type": "string",
                        "description": "Identifier of the provider or facility where the service is planned. Example: 'VALMEDCEN01', 'PROV7209'. May be null if not yet selected.",
                    },
                },
                "required": ["member_id"],
            },
        ),
        types.Tool(
            name="Create_Appointment",
            description=(
                "Create a new appointment for a member with a specified provider and clinic. "
                "This tool is used to schedule in-person or virtual appointments, including annual physicals, specialist visits, consultations, and follow-ups. "
                "All appointment details are provided as top-level fields. "
                "\n\n"
                "Required fields:\n"
                "- provider_id: Unique identifier of the provider or facility where the appointment will take place.\n"
                "- member_id: Unique identifier of the member or patient.\n"
                "- date: Appointment date (YYYY-MM-DD or ISO8601).\n"
                "- clinic_name: Name of the clinic or facility.\n"
                "\nOptional fields:\n"
                "- clinic_address: Address of the clinic or facility.\n"
                "- time: Appointment time (HH:MM, optional).\n"
                "- reminder: Whether to schedule a reminder (boolean, optional).\n"
                "- provider: Name of the provider (optional).\n"
                "- appointment_type: Type of appointment (e.g., 'Annual Physical', 'Consultation', optional).\n"
                "- reason: Reason for the appointment (optional).\n"
                "- reminder_scheduled: Whether a reminder has been scheduled (boolean, optional).\n"
                "\nUse this tool to automate appointment scheduling, send reminders, and provide members with all necessary details for their upcoming visit."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "provider_id": {
                        "type": "string",
                        "description": "Unique identifier of the provider or facility. Example: 'PROV-451002', 'dr_park_2457_willowbrook_seattle'.",
                    },
                    "member_id": {
                        "type": "string",
                        "description": "Unique identifier of the member or patient. Example: 'MEMBER-109822', 'member_123456'.",
                    },
                    "date": {
                        "type": "string",
                        "description": "Appointment date (YYYY-MM-DD or ISO8601).",
                    },
                    "clinic_name": {
                        "type": "string",
                        "description": "Clinic or facility name. Example: 'Greenfield Family Health Center'.",
                    },
                    "clinic_address": {
                        "type": "string",
                        "description": "Address of the clinic or facility. Example: '2457 Willowbrook Ave, Suite 210, Seattle, WA 98121'.",
                    },
                    "time": {
                        "type": "string",
                        "description": "Appointment time (optional, HH:MM).",
                    },
                    "reminder": {
                        "type": "boolean",
                        "description": "Whether to schedule a reminder (optional).",
                    },
                    "provider": {
                        "type": "string",
                        "description": "Provider name (optional).",
                    },
                    "appointment_type": {
                        "type": "string",
                        "description": "Type of appointment (optional).",
                    },
                    "reason": {
                        "type": "string",
                        "description": "Reason for the appointment (optional).",
                    },
                    "reminder_scheduled": {
                        "type": "boolean",
                        "description": "Whether a reminder has been scheduled (optional).",
                    },
                },
                "required": ["provider_id", "member_id", "date", "clinic_name"],
            },
        ),
        types.Tool(
            name="Create_Prior_Auth",
            description=(
                "Create a new prior authorization request for a member. "
                "This tool is used to initiate the approval process for medications, procedures, or services that require insurance pre-authorization. "
                "All key details about the requested service and provider must be supplied. "
                "\n\n"
                "Required fields:\n"
                "- member_id: Unique identifier of the member or patient.\n"
                "- service_details: Object describing the requested service. Key fields include procedure and diagnosis_code (required).\n"
                "- provider_info: Object describing the provider. Key field: provider_id (required).\n"
                "\nUse this tool to automate prior auth workflows, ensure all required information is collected, and track the status of requests."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "Unique identifier of the member or patient. Example: 'M112345678', 'M2231451'.",
                    },
                    "service_details": {
                        "type": "object",
                        "description": "Details of the requested service or medication.",
                        "properties": {
                            "medication": {
                                "type": "string",
                                "description": "Medication name (if applicable).",
                            },
                            "dosage": {
                                "type": "string",
                                "description": "Dosage of medication (if applicable).",
                            },
                            "diagnosis_code": {
                                "type": "string",
                                "description": "Diagnosis code (ICD-10, required).",
                            },
                            "prescription_date": {
                                "type": "string",
                                "description": "Date prescription was written (if applicable).",
                            },
                            "procedure": {
                                "type": "string",
                                "description": "Procedure name (required if applicable).",
                            },
                            "CPT_code": {
                                "type": "string",
                                "description": "Procedure code (if applicable).",
                            },
                            "scheduled_date": {
                                "type": "string",
                                "description": "Date of planned service (if applicable).",
                            },
                            "location": {
                                "type": "string",
                                "description": "Facility or location for the service.",
                            },
                            "documents": {
                                "type": "array",
                                "description": "List of supporting documents.",
                                "items": {"type": "string"},
                            },
                            "urgency": {
                                "type": "string",
                                "description": "Urgency of the request (optional).",
                            },
                            "insurance_plan": {
                                "type": "string",
                                "description": "Insurance plan name (optional).",
                            },
                            "facility": {
                                "type": "string",
                                "description": "Facility name (optional).",
                            },
                            "referral_order_attached": {
                                "type": "boolean",
                                "description": "Whether a referral order is attached (optional).",
                            },
                            "service_type": {
                                "type": "string",
                                "description": "Type of service (optional).",
                            },
                            "requested_date": {
                                "type": "string",
                                "description": "Date the request is being made (optional).",
                            },
                        },
                        "required": ["diagnosis_code"],
                    },
                    "provider_info": {
                        "type": "object",
                        "description": "Provider information.",
                        "properties": {
                            "provider_id": {
                                "type": "string",
                                "description": "Unique provider identifier (required).",
                            },
                            "provider_name": {
                                "type": "string",
                                "description": "Name of the provider.",
                            },
                            "provider_npi": {
                                "type": "string",
                                "description": "NPI number (if available).",
                            },
                            "facility_name": {
                                "type": "string",
                                "description": "Name of the provider's facility.",
                            },
                            "facility_id": {
                                "type": "string",
                                "description": "Facility identifier (if available).",
                            },
                        },
                        "required": ["provider_id"],
                    },
                },
                "required": ["member_id", "service_details", "provider_info"],
            },
        ),
        types.Tool(
            name="File_Appeal",
            description=(
                "File an appeal for a claim on behalf of a member. "
                "This tool is used to initiate the appeal process for denied claims, disputed charges, or grievances. "
                "Required fields: member_id, claim_id, and appeal_info object. "
                "Within appeal_info, key field is appeal_reason (required). "
                "Use this tool to automate appeal workflows, collect supporting documents, and track the status of appeals."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "Unique identifier of the member or patient.",
                    },
                    "claim_id": {
                        "type": "string",
                        "description": "Unique identifier of the claim being appealed.",
                    },
                    "appeal_info": {
                        "type": "object",
                        "description": "Details of the appeal.",
                        "properties": {
                            "appeal_reason": {
                                "type": "string",
                                "description": "Reason for the appeal (required).",
                            },
                            "physician_name": {
                                "type": "string",
                                "description": "Name of the physician (optional).",
                            },
                            "facility": {
                                "type": "string",
                                "description": "Facility name (optional).",
                            },
                            "submitted_by": {
                                "type": "string",
                                "description": "Who submitted the appeal (optional).",
                            },
                            "submitted_on": {
                                "type": "string",
                                "description": "Date of submission (optional).",
                            },
                            "case_type": {
                                "type": "string",
                                "description": "Type of appeal case (optional).",
                            },
                            "amount_disputed": {
                                "type": "number",
                                "description": "Amount disputed (optional).",
                            },
                            "supporting_documents": {
                                "type": "array",
                                "items": {"type": "string"},
                                "description": "List of supporting documents (optional).",
                            },
                            "attachments": {
                                "type": "array",
                                "description": "List of attachments (optional).",
                            },
                            "requested_resolution": {
                                "type": "string",
                                "description": "Requested resolution (optional).",
                            },
                        },
                        "required": ["appeal_reason"],
                    },
                },
                "required": ["member_id", "claim_id", "appeal_info"],
            },
        ),
        types.Tool(
            name="Generate_Documents",
            description=(
                "Generate and provide download links for various documents for a member. "
                "This tool is used to generate tax forms, billing statements, appeal templates, vaccination records, and more. "
                "Required fields: member_id, document_type, and parameters (object with document-specific fields). "
                "The combination of member_id and document_type is used to identify the document to generate. "
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "Unique identifier of the member or patient.",
                    },
                    "document_type": {
                        "type": "string",
                        "description": "Type of document to generate (e.g., '1095-B', 'billing_statement', 'Appeal Form Template').",
                    },
                    "parameters": {
                        "type": "object",
                        "description": "Document-specific parameters (structure depends on document_type).",
                    },
                },
                "required": ["member_id", "document_type", "parameters"],
            },
        ),
        types.Tool(
            name="Get_Billing_Info",
            description=(
                "Retrieve a member's current billing information, including current balance, due date, payment history, autopay status, and premium details. "
                "This tool is used to show members their up-to-date billing status, recent payments, and premium plan information. "
                "Required fields: member_id. Optionally, a date_range object (with 'from'/'to' or 'start'/'end') can be provided to filter payment history. "
                "The combination of member_id and date_range uniquely identifies a billing query. "
                "Use this tool to power billing dashboards, payment reminders, and premium plan overviews."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "Unique identifier of the member or patient.",
                    },
                    "include_history": {
                        "type": "boolean",
                        "description": "Whether to include payment history in the response (optional).",
                    },
                    "date_range": {
                        "type": "object",
                        "description": "Date range for filtering payment history. Use keys 'from'/'to' or 'start'/'end'.",
                        "properties": {
                            "from": {
                                "type": "string",
                                "description": "Start date (YYYY-MM-DD, optional).",
                            },
                            "to": {
                                "type": "string",
                                "description": "End date (YYYY-MM-DD, optional).",
                            },
                            "start": {
                                "type": "string",
                                "description": "Alternative start date key (optional).",
                            },
                            "end": {
                                "type": "string",
                                "description": "Alternative end date key (optional).",
                            },
                        },
                        "additionalProperties": True,
                    },
                },
                "required": ["member_id"],
            },
        ),
        types.Tool(
            name="Get_Claims_EOB",
            description=(
                "Retrieve an Explanation of Benefits (EOB) for a member's claim. "
                "This tool provides a detailed breakdown of billed amounts, plan payments, member responsibility, and service details for a specific claim. "
                "Required fields: member_id. Optionally, claim_id and date_range (with 'from'/'to') can be provided to identify the claim. "
                "The combination of member_id, claim_id, and date_range uniquely identifies an EOB. "
                "Use this tool to power EOB dashboards, claim status pages, and member self-service for claim details."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "Unique identifier of the member or patient.",
                    },
                    "claim_id": {
                        "type": "string",
                        "description": "Unique identifier of the claim (optional, may be empty).",
                    },
                    "date_range": {
                        "type": "object",
                        "description": "Date range for the claim (optional). Use keys 'from' and 'to'.",
                        "properties": {
                            "from": {
                                "type": "string",
                                "description": "Start date (YYYY-MM-DD, optional).",
                            },
                            "to": {
                                "type": "string",
                                "description": "End date (YYYY-MM-DD, optional).",
                            },
                        },
                        "additionalProperties": True,
                    },
                },
                "required": ["member_id"],
            },
        ),
        types.Tool(
            name="Get_Claims_Status",
            description=(
                "Retrieve the current status and details of a member's insurance claim. "
                "This tool provides the processing status, last update, expected completion, billed and approved amounts, and denial reasons for a specific claim. "
                "Required fields: member_id and claim_id. "
                "Use this tool to power claim status dashboards, member self-service, and support workflows."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "Unique identifier of the member or patient.",
                    },
                    "claim_id": {
                        "type": "string",
                        "description": "Unique identifier of the claim.",
                    },
                },
                "required": ["member_id", "claim_id"],
            },
        ),
        types.Tool(
            name="Get_Coverage_Details",
            description=(
                "Retrieve detailed coverage information for a member and a specific service type and provider. "
                "This tool returns whether the service is covered, coverage details, cost estimates, limitations, and whether prior authorization is required. "
                "Required fields: member_id, service_type, provider_id. "
                "Use this tool to power eligibility checks, cost estimators, and member self-service for coverage questions."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "Unique identifier of the member or patient.",
                    },
                    "service_type": {
                        "type": "string",
                        "description": "Type of service to check coverage for (e.g., 'lab', 'surgery', 'emergency').",
                    },
                    "provider_id": {
                        "type": "string",
                        "description": "Unique identifier of the provider or facility (may be null).",
                    },
                },
                "required": ["member_id", "service_type"],
            },
        ),
        types.Tool(
            name="Get_Emergency_Care",
            description=(
                "Find nearby emergency or urgent care facilities for a member based on their location and care needs. "
                "This tool returns a list of facilities, coverage information, estimated wait times, and directions. "
                "Required fields: care_type, urgency, and location (unless location.address is 'current location', in which case location is ignored for matching). "
                "Use this tool to power emergency care finders, urgent care locators, and member self-service for acute care needs."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "location": {
                        "type": "object",
                        "description": "Location object with address and/or coordinates.",
                        "properties": {
                            "address": {
                                "type": "string",
                                "description": "Address or place name (may be 'Current Location').",
                            },
                            "coordinates": {
                                "type": "object",
                                "properties": {
                                    "lat": {"type": "number"},
                                    "lng": {"type": "number"},
                                },
                                "required": ["lat", "lng"],
                            },
                            "city": {"type": "string"},
                            "state": {"type": "string"},
                            "zip": {"type": "string"},
                        },
                        "required": ["address"],
                    },
                    "care_type": {
                        "type": "string",
                        "description": "Type of care needed (e.g., 'emergency', 'urgent', 'trauma').",
                    },
                    "urgency": {
                        "type": "string",
                        "description": "Urgency of the situation (e.g., 'immediate', 'emergency').",
                    },
                },
                "required": ["care_type", "urgency", "location"],
            },
        ),
        types.Tool(
            name="Get_Facility_Info",
            description=(
                "Retrieve detailed information about a specific healthcare facility, including address, ratings, wait times, available services, and emergency capabilities. "
                "Required fields: facility_id and facility_name. "
                "Use this tool to power facility lookup, ER wait time dashboards, and member/provider search experiences."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "facility_id": {
                        "type": "string",
                        "description": "Unique identifier of the facility.",
                    },
                    "facility_name": {
                        "type": "string",
                        "description": "Name of the facility.",
                    },
                },
                "required": ["facility_id", "facility_name"],
            },
        ),
        types.Tool(
            name="Get_Health_Records",
            description=(
                "Retrieve a member's health records, including immunizations, biometrics, care history, and fitness tracking, for a specified date range and record type. "
                "Required fields: member_id, record_type. Optionally, date_range (with 'from'/'to') can be provided to filter records. "
                "Use this tool to power health record dashboards, download/export features, and member self-service for medical history."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "Unique identifier of the member or patient.",
                    },
                    "record_type": {
                        "type": "string",
                        "description": "Type of health record to retrieve (e.g., 'immunization', 'biometrics', 'care_history', 'fitness_tracking').",
                    },
                    "date_range": {
                        "type": "object",
                        "description": "Date range for filtering records (optional). Use keys 'from' and 'to'.",
                        "properties": {
                            "from": {
                                "type": "string",
                                "description": "Start date (YYYY-MM-DD, optional).",
                            },
                            "to": {
                                "type": "string",
                                "description": "End date (YYYY-MM-DD, optional).",
                            },
                        },
                        "additionalProperties": True,
                    },
                },
                "required": ["member_id", "record_type"],
            },
        ),
        types.Tool(
            name="Get_Lab_Results",
            description=(
                "Retrieve the status and access information for a member's lab results by order and provider. "
                "Returns result status, available date, critical value flag, and a secure access URL. "
                "Required fields: member_id, order_id, provider_id. "
                "Use this tool to power lab result dashboards, notifications, and patient/provider portals."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "Unique identifier of the member or patient.",
                    },
                    "order_id": {
                        "type": "string",
                        "description": "Lab order identifier.",
                    },
                    "provider_id": {
                        "type": "string",
                        "description": "Unique identifier of the ordering provider.",
                    },
                },
                "required": ["member_id", "order_id", "provider_id"],
            },
        ),
        types.Tool(
            name="Get_Provider_Details",
            description=(
                "Retrieve detailed information about a healthcare provider, including specialties, network status, quality metrics, languages, and whether accepting new patients. "
                "Required fields: provider_id, include_quality_metrics. "
                "Use this tool to power provider search, profile pages, and quality comparison features."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "provider_id": {
                        "type": "string",
                        "description": "Unique identifier (NPI or system ID) of the provider.",
                    },
                    "include_quality_metrics": {
                        "type": "boolean",
                        "description": "Whether to include quality metrics in the response.",
                    },
                },
                "required": ["provider_id", "include_quality_metrics"],
            },
        ),
        types.Tool(
            name="Get_Wellness_Programs",
            description=(
                "Retrieve a list of recommended wellness programs for a member based on their interests and location. "
                "Returns available programs, preventive care gaps, recommendations, and enrollment options. "
                "Required fields: member_id, interests, location. If location.type is 'virtual', only type is matched; "
                "otherwise, all location fields are matched. "
                "Use this tool to power wellness dashboards, program finders, and personalized health recommendations."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "Unique identifier of the member or patient.",
                    },
                    "interests": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of member's wellness interests (e.g., 'weight_loss', 'diabetes', 'fitness_tracking').",
                    },
                    "location": {
                        "type": "object",
                        "description": "Location object for in-person or virtual program matching.",
                        "properties": {
                            "type": {
                                "type": "string",
                                "description": "Type of program location (e.g., 'in-person', 'virtual').",
                            },
                            "city": {"type": "string"},
                            "state": {"type": "string"},
                            "zip": {"type": "string"},
                            "address": {"type": "string"},
                        },
                        "required": ["type"],
                    },
                },
                "required": ["member_id", "interests", "location"],
            },
        ),
        types.Tool(
            name="Manage_Dependents",
            description=(
                "Add, remove, or update dependents for a member's insurance plan. "
                "Returns confirmation, effective date, premium change, required documents, and COBRA info if applicable. "
                "Required fields: member_id, action, event_type, and dependent_info.dependent_id (if present). "
                "Use this tool to power dependent management flows, open enrollment, and qualifying life event processing."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "Unique identifier of the member or policyholder.",
                    },
                    "action": {
                        "type": "string",
                        "description": "Action to perform (e.g., 'add', 'remove', 'update').",
                    },
                    "event_type": {
                        "type": "string",
                        "description": "Type of qualifying event (e.g., 'birth', 'divorce').",
                    },
                    "dependent_info": {
                        "type": "object",
                        "description": "Information about the dependent.",
                        "properties": {
                            "dependent_id": {
                                "type": "string",
                                "description": "Unique identifier of the dependent (if present).",
                            },
                            "first_name": {"type": "string"},
                            "last_name": {"type": "string"},
                            "date_of_birth": {"type": "string"},
                            "relationship": {"type": "string"},
                            "ssn": {"type": ["string", "null"]},
                            "birth_certificate_provided": {"type": "boolean"},
                        },
                        "required": ["dependent_id"],
                    },
                },
                "required": ["member_id", "action", "event_type", "dependent_info"],
            },
        ),
        types.Tool(
            name="Manage_ID_Cards",
            description=(
                "Order, replace, or manage insurance ID cards for a member or their dependents. "
                "Returns order ID, digital card URL, physical delivery date, and tracking info. "
                "Required fields: member_id, card_type, and delivery_info.address."
                "Use this tool to power ID card management, reissue flows, and digital/physical card delivery."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "Unique identifier of the member or policyholder.",
                    },
                    "card_type": {
                        "type": "string",
                        "description": "Type of card to manage (e.g., 'physical', 'digital', 'both', 'dependent').",
                    },
                    "delivery_info": {
                        "type": "object",
                        "description": "Delivery information for the card.",
                        "properties": {
                            "recipient_name": {"type": "string"},
                            "address": {
                                "type": "object",
                                "properties": {
                                    "street": {"type": "string"},
                                    "city": {"type": "string"},
                                    "state": {"type": "string"},
                                    "zip": {"type": "string"},
                                    "line1": {"type": "string"},
                                },
                                "required": [],
                            },
                            "delivery_method": {"type": "string"},
                            "email": {"type": "string"},
                        },
                        "required": ["address"],
                    },
                },
                "required": ["member_id", "card_type", "delivery_info"],
            },
        ),
        types.Tool(
            name="Manage_Portal_Access",
            description=(
                "Resolve member portal access issues, such as login problems or account lockouts. "
                "Returns resolution status, access restoration, temporary credentials, and support ticket info. "
                "Required fields: member_id, issue_type, and contact_info"
                "Use this tool to power portal support, password reset, and account recovery workflows."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "Unique identifier of the member or user.",
                    },
                    "issue_type": {
                        "type": "string",
                        "description": "Type of portal issue (e.g., 'cannot_login', 'account_locked', 'portal_access').",
                    },
                    "contact_info": {
                        "type": "object",
                        "description": "Contact information for the member.",
                        "properties": {
                            "email": {
                                "type": "string",
                                "description": "Email address for contact (if present).",
                            },
                            "phone": {"type": "string"},
                            "preferred_contact_method": {"type": "string"},
                        },
                        "required": [],
                    },
                },
                "required": ["member_id", "issue_type", "contact_info"],
            },
        ),
        types.Tool(
            name="Manage_Prescriptions",
            description=(
                "Manage prescription refills, initiations, and transfers for a member. "
                "Returns prescription status, pharmacy info, pickup/shipment details, and copay. "
                "Required fields: member_id, action, and prescription_details. "
                "Use this tool to power prescription management, mail order, and pharmacy transfer workflows."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "Unique identifier of the member or patient.",
                    },
                    "action": {
                        "type": "string",
                        "description": "Action to perform (e.g., 'refill', 'initiate_prescription', 'transfer').",
                    },
                    "prescription_details": {
                        "type": "object",
                        "description": "Details of the prescription.",
                        "properties": {
                            "prescription_name": {"type": "string"},
                            "prescription_id": {"type": "string"},
                            "pharmacy": {
                                "type": "object",
                                "properties": {
                                    "name": {"type": "string"},
                                    "address": {"type": "string"},
                                    "phone": {"type": "string"},
                                    "pharmacy_id": {"type": "string"},
                                },
                                "required": [],
                            },
                            "days_supply": {"type": "string"},
                            "prescribing_provider": {"type": "string"},
                            "quantity": {"type": "string"},
                        },
                        "required": [],
                    },
                },
                "required": ["member_id", "action", "prescription_details"],
            },
        ),
        types.Tool(
            name="Modify_Appointment",
            description=(
                "Modify, reschedule, or cancel an existing appointment for a member. "
                "This tool is used to update appointment details, change the date/time, or cancel an appointment. "
                "If action is 'reschedule', new_datetime and provider_id are also required. "
                "If action is 'cancel', new_datetime and provider_id may be null. "
                "Typical use cases: canceling an appointment, rescheduling to a new date/time, or updating the reason for a visit. "
                "Returns status, confirmation_id, appointment_id, new_datetime, cancellation_policy, details, message, and error if applicable."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "Unique identifier of the member or patient.",
                    },
                    "appointment_id": {
                        "type": "string",
                        "description": "Unique identifier of the appointment to modify.",
                    },
                    "action": {
                        "type": "string",
                        "description": "Action to perform (e.g., 'cancel', 'reschedule', 'update').",
                    },
                    "new_datetime": {
                        "type": ["string", "null"],
                        "description": "New date and time for the appointment (ISO8601), required for reschedule, null for cancel.",
                    },
                    "reason": {
                        "type": "string",
                        "description": "Reason for modification or cancellation.",
                    },
                    "provider_id": {
                        "type": ["string", "null"],
                        "description": "Provider ID for the appointment, required for reschedule, may be null for cancel.",
                    },
                    "context": {
                        "type": "object",
                        "description": "Context of the modification request.",
                        "properties": {
                            "type": {
                                "type": "string",
                                "description": "Type of context, e.g., 'user_request'.",
                            },
                            "comment": {
                                "type": "string",
                                "description": "Additional comment or user message.",
                            },
                        },
                        "required": ["type", "comment"],
                    },
                },
                "required": [
                    "member_id",
                    "appointment_id",
                    "action",
                    "reason",
                    "context",
                ],
            },
        ),
        types.Tool(
            name="Process_Payment",
            description=(
                "Process a payment or refund for a member's insurance account. "
                "This tool is used to pay premiums, make one-time payments, or issue refunds. "
                "Required fields: member_id, payment_type, and payment_info (with card_type, card_last4, expiry, billing_zip). "
                "cardholder_name is optional and may be null. "
                "Use this tool to power premium payments, refunds, and payment confirmations. "
                "Returns transaction_id, status, confirmation, receipt_url, and next_due details."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "Unique identifier of the member or patient.",
                    },
                    "payment_info": {
                        "type": "object",
                        "description": "Payment card information.",
                        "properties": {
                            "card_type": {
                                "type": "string",
                                "description": "Type of card (e.g., 'Visa', 'MasterCard').",
                            },
                            "card_last4": {
                                "type": "string",
                                "description": "Last 4 digits of the card.",
                            },
                            "expiry": {
                                "type": "string",
                                "description": "Card expiry date (MM/YY).",
                            },
                            "cardholder_name": {
                                "type": ["string", "null"],
                                "description": "Name on the card (may be null).",
                            },
                            "billing_zip": {
                                "type": "string",
                                "description": "Billing ZIP code for the card.",
                            },
                        },
                        "required": [
                            "card_type",
                            "card_last4",
                            "expiry",
                            "billing_zip",
                        ],
                    },
                    "payment_type": {
                        "type": "string",
                        "description": "Type of payment (e.g., 'premium', 'refund').",
                    },
                },
                "required": ["member_id", "payment_info", "payment_type"],
            },
        ),
        types.Tool(
            name="Search_Provider_Directory",
            description=(
                "Search for healthcare providers by specialty, location, and additional filters. "
                "Returns a list of providers matching the criteria, including specialties, location, availability, and ratings. "
                "Required fields: specialty. If present in the test case, location.facility_id, location.address.zip, location.address.city, location.address.state, location.radius_miles, "
                "filters.accepting_new_patients, filters.network_status, "
                "filters.procedure, filters.languages, filters.telehealth, "
                "filters.availability_within_days, filters.include_ratings are also required. "
                "Use this tool to power provider search, directory listings, and filtered provider recommendations."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "specialty": {
                        "type": "string",
                        "description": "Provider specialty to search for (e.g., 'Cardiology', 'Pediatrics').",
                    },
                    "location": {
                        "type": "object",
                        "description": "Location object for provider search.",
                        "properties": {
                            "facility_id": {
                                "type": ["string", "null"],
                                "description": "Facility identifier (if searching within a specific facility).",
                            },
                            "address": {
                                "type": "object",
                                "properties": {
                                    "line1": {"type": ["string", "null"]},
                                    "city": {"type": ["string", "null"]},
                                    "state": {"type": ["string", "null"]},
                                    "zip": {"type": ["string", "null"]},
                                },
                                "required": [],
                            },
                            "radius_miles": {
                                "type": ["number", "null"],
                                "description": "Search radius in miles (if applicable).",
                            },
                        },
                        "required": [],
                    },
                    "filters": {
                        "type": "object",
                        "description": "Additional search filters.",
                        "properties": {
                            "accepting_new_patients": {"type": ["boolean", "null"]},
                            "network_status": {"type": ["string", "null"]},
                            "procedure": {"type": ["string", "null"]},
                            "languages": {"type": ["string", "null"]},
                            "telehealth": {"type": ["boolean", "null"]},
                            "availability_within_days": {"type": ["number", "null"]},
                            "include_ratings": {"type": ["boolean", "null"]},
                        },
                        "required": [],
                    },
                },
                "required": ["specialty"],
            },
        ),
        types.Tool(
            name="Send_Secure_Message",
            description=(
                "Send a secure message from a member to a provider. "
                "Required fields: member_id, provider_id, message.subject, message.body. "
                "Returns message_id, sent_timestamp, expected_response, and delivery_status. "
                "Use this tool to power secure communications, care coordination, and provider messaging."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "Unique identifier of the member or patient.",
                    },
                    "provider_id": {
                        "type": "string",
                        "description": "Unique identifier of the provider (may be NPI, system ID, or name).",
                    },
                    "message": {
                        "type": "object",
                        "description": "Message content.",
                        "properties": {
                            "subject": {
                                "type": "string",
                                "description": "Subject of the message.",
                            },
                            "body": {
                                "type": "string",
                                "description": "Body of the message.",
                            },
                        },
                        "required": ["subject", "body"],
                    },
                },
                "required": ["member_id", "provider_id", "message"],
            },
        ),
        types.Tool(
            name="Setup_Payment_Plan",
            description=(
                "Set up a payment plan for a member's outstanding balance. "
                "Required fields: member_id, balance, plan_options. "
                "Fields inside plan_options are optional and depend on the plan type. "
                "Returns plan_id, monthly_payment, terms, first_payment, and agreement_url. "
                "Use this tool to power payment plan setup, provisional credit, and repayment scheduling."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "Unique identifier of the member or patient.",
                    },
                    "balance": {
                        "type": "number",
                        "description": "Outstanding balance to be paid.",
                    },
                    "plan_options": {
                        "type": "object",
                        "description": "Options for the payment plan (fields are optional and depend on plan type).",
                        "properties": {
                            "number_of_payments": {
                                "type": "number",
                                "description": "(Optional) Total number of payments in the plan.",
                            },
                            "interest_rate": {
                                "type": "number",
                                "description": "(Optional) Interest rate applied to the payment plan.",
                            },
                            "first_payment_due": {
                                "type": "string",
                                "description": "(Optional) Due date for the first payment (YYYY-MM-DD).",
                            },
                            "monthly_payment": {
                                "type": "number",
                                "description": "(Optional) Amount to be paid monthly.",
                            },
                            "late_fee": {
                                "type": "number",
                                "description": "(Optional) Fee charged for late payments.",
                            },
                            "prepayment_penalty": {
                                "type": "number",
                                "description": "(Optional) Penalty for early repayment of the plan.",
                            },
                            "provisional_credit": {
                                "type": "boolean",
                                "description": "(Optional) Whether provisional credit is granted while a dispute is pending.",
                            },
                            "provisional_credit_amount": {
                                "type": "number",
                                "description": "(Optional) Amount of provisional credit issued.",
                            },
                            "credit_issue_due_within_hours": {
                                "type": "number",
                                "description": "(Optional) Time in hours within which provisional credit should be issued.",
                            },
                            "repayment_terms": {
                                "type": "string",
                                "description": "(Optional) Description of repayment terms or special conditions.",
                            },
                        },
                        "required": [],
                    },
                },
                "required": ["member_id", "balance", "plan_options"],
            },
        ),
        types.Tool(
            name="Submit_Claim_Documents",
            description=(
                "Submit documents for a member's insurance claim. "
                "Required fields: member_id, claim_type, documents, provider_info. "
                "Fields inside provider_info are optional and may include provider_npi, service_date, provider_name, provider_address, phone. "
                "Returns claim_id, submission_status, tracking_number, and expected_processing. "
                "Use this tool to power out-of-network claim submissions, document uploads, and provider claim workflows."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "Unique identifier of the member or patient.",
                    },
                    "claim_type": {
                        "type": "string",
                        "description": "Type of claim (e.g., 'out_of_network', 'in_network').",
                    },
                    "documents": {
                        "type": "array",
                        "description": "List of document URLs or file references to submit.",
                        "items": {"type": "string"},
                    },
                    "provider_info": {
                        "type": "object",
                        "description": "Provider information (all fields optional).",
                        "properties": {
                            "provider_name": {
                                "type": "string",
                                "description": "(Optional) Name of the provider.",
                            },
                            "provider_npi": {
                                "type": "string",
                                "description": "NPI number of the provider.",
                            },
                            "service_date": {
                                "type": "string",
                                "description": "Date of service (YYYY-MM-DD).",
                            },
                            "provider_address": {
                                "type": "object",
                                "properties": {
                                    "street": {"type": "string"},
                                    "city": {"type": "string"},
                                    "state": {"type": "string"},
                                    "zip": {"type": "string"},
                                },
                                "required": [],
                            },
                            "phone": {
                                "type": "string",
                                "description": "(Optional) Provider phone number.",
                            },
                        },
                        "required": ["service_date", "provider_npi"],
                    },
                },
                "required": ["member_id", "claim_type", "documents", "provider_info"],
            },
        ),
        types.Tool(
            name="Update_Member_Info",
            description=(
                "Update member information such as address, PCP, payment method, or other profile fields. "
                "Required fields: member_id, updates (arbitrary dictionary of fields to update), effective_date. "
                "Returns update_status, updated_fields, confirmation_id, and next_steps. "
                "Use this tool to power member profile updates, address changes, PCP changes, and other account modifications."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "Unique identifier of the member or patient.",
                    },
                    "updates": {
                        "type": "object",
                        "description": "Arbitrary dictionary of fields to update (address, pcp, payment_method, etc.).",
                    },
                    "effective_date": {
                        "type": "string",
                        "description": "Date when the update should take effect (YYYY-MM-DD).",
                    },
                },
                "required": ["member_id", "updates", "effective_date"],
            },
        ),
    ]


@mcp_server.list_tools()
async def list_tools() -> list[types.Tool]:
    request: starlette.requests.Request = mcp_server.request_context.request
    path = request.url.path

    all_tools = get_all_tools()

    if "/mcp1" in path:
        return all_tools[:13]
    elif "/mcp2" in path:
        return all_tools[13:]
    else:
        return all_tools


@mcp_server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:
    request: starlette.requests.Request = mcp_server.request_context.request
    conversation_id = request.headers.get("x-ms-client-session-id") or "default"
    logger.info(f"Conversation ID: {conversation_id}")

    test_response = test_case_provider.get_response(name, arguments)
    return [types.TextContent(type="text", text=json.dumps(test_response, indent=2))]


session_manager = StreamableHTTPSessionManager(
    app=mcp_server,
    event_store=None,
    json_response=False,
    stateless=True,
)


async def handle_streamable_http(scope: Scope, receive: Receive, send: Send) -> None:
    await session_manager.handle_request(scope, receive, send)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    async with session_manager.run():
        logger.info("Application started with multiple MCP endpoints!")
        try:
            yield
        finally:
            logger.info("Application shutting down...")


app = FastAPI(
    title="Healthcare Mock Tools Server",
    description="Mock API for Healthcare Mock Tools Server",
    version="0.0.1",
    lifespan=lifespan,
    debug=True,
)

app.mount("/external-healthcare/mcp-all", handle_streamable_http)
app.mount("/external-healthcare/mcp1", handle_streamable_http)
app.mount("/external-healthcare/mcp2", handle_streamable_http)

app.add_middleware(AuthMiddleware)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    logger.info(f"Incoming request: {request.method} {request.url}")
    try:
        response = await call_next(request)
        logger.info(f"Response status: {response.status_code}")
        return response
    except Exception as e:
        logger.error(f"Error handling request: {e}", exc_info=True)
        raise


@app.get("/health")
async def health() -> dict:
    return {
        "status": "ok",
    }
