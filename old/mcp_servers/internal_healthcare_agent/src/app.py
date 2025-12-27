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
from src.utils import TestCaseLoader, TestCaseResponseProvider

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# Initialize test case data providers
test_cases_dir = os.path.join(os.path.dirname(__file__), "..", "test_cases")
test_case_loader = TestCaseLoader(test_cases_dir)
test_case_provider = TestCaseResponseProvider(test_case_loader)

mcp_server = Server(name="internal-healthcare-agent")


@mcp_server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:
    request: starlette.requests.Request = mcp_server.request_context.request
    conversation_id = request.headers.get("x-ms-client-session-id") or "default"
    logger.info(f"Conversation ID: {conversation_id}")
    if name == "Get_AuthHub_Authorization":
        if "include_clinical" not in arguments:
            arguments["include_clinical"] = False
    if name == "Get_Facets_ClaimStatus":
        if "claim_id" not in arguments and "auth_id" not in arguments:
            return [
                types.TextContent(
                    type="text", text="Error: claim_id or auth_id is required"
                )
            ]
        if "include_history" not in arguments:
            arguments["include_history"] = False
    test_response = test_case_provider.get_response(name, arguments)
    return [types.TextContent(type="text", text=json.dumps(test_response, indent=2))]


@mcp_server.list_tools()
async def list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="Get_Epic_ProviderSchedule",
            description="Retrieve comprehensive provider appointment schedules from Epic EHR system. Returns detailed schedule information including booked appointments, available slots, patient details (where applicable), appointment types, durations, and room assignments. Essential for emergency coordination, scheduling optimization, and clinical workflow management.",
            inputSchema={
                "type": "object",
                "required": ["provider_id", "date"],
                "properties": {
                    "provider_id": {
                        "type": "string",
                        "description": "Unique identifier of the healthcare provider. Examples: 'PROV-RODRIGUEZ-2468', 'PCP-RODRIGUEZ-33166', 'PROV-4521'. Can be individual provider ID or department identifier like 'endocrinology'.",
                    },
                    "date": {
                        "type": "string",
                        "format": "date",
                        "description": "Target date to retrieve schedule for in YYYY-MM-DD format. Examples: '2025-01-30', '2024-02-08', '2025-02-04'.",
                    },
                    "location_id": {
                        "type": "string",
                        "description": "Optional clinic or facility location identifier to filter schedule by specific location. Examples: 'CLINIC-001', 'Diabetes Center Room 3'. When null, returns schedule across all provider locations.",
                    },
                },
            },
        ),
        types.Tool(
            name="Search_Epic_AppointmentSlots",
            description="Search for available appointment slots in Epic EHR system with advanced filtering capabilities. Returns detailed slot information including time windows, locations, and availability status. Critical for urgent referrals, new patient scheduling, and specialized consultations. Supports both individual provider and department-level searches.",
            inputSchema={
                "type": "object",
                "required": ["provider_id", "date"],
                "properties": {
                    "provider_id": {
                        "type": "string",
                        "description": "Provider or department identifier to search slots for. Examples: 'NEURO-1201', 'endocrinology', 'ep-9883', 'PROV-4521'. Can be specific provider ID or specialty department name.",
                    },
                    "slot_type": {
                        "type": "string",
                        "description": "Type of appointment slot to search for. Valid values: 'stat' (urgent/emergency), 'outpatient' (regular outpatient), 'New Patient Consultation', 'urgent', 'routine', 'nursing_visit'. Each type has different priority and scheduling rules.",
                    },
                    "date": {
                        "type": "string",
                        "format": "date",
                        "description": "Starting date to search for available slots in YYYY-MM-DD format. Examples: '2024-06-14', '2025-03-01', '2025-07-14'. Search will find slots from this date forward.",
                    },
                    "duration": {
                        "type": "integer",
                        "description": "Required appointment duration in minutes. Common values: 30 (follow-up), 45 (procedure), 60 (consultation/new patient), 120 (complex procedure). Must match provider's available slot durations.",
                    },
                },
            },
        ),
        types.Tool(
            name="Get_Epic_LabResults",
            description="Retrieve comprehensive laboratory test results from Epic EHR system with flexible date filtering. Returns detailed lab values with reference ranges, collection dates, and abnormal flags. Essential for clinical decision-making, emergency assessments, chronic disease monitoring, and medication safety evaluations. Supports both specific test queries and comprehensive lab panels.",
            inputSchema={
                "type": "object",
                "properties": {
                    "mrn": {
                        "type": "string",
                        "description": "Patient's Medical Record Number (MRN). Examples: '4589388', '9988776', '4455667'. Unique identifier for retrieving patient-specific lab results. Pass * to retrieve all lab results for the specified period.",
                    },
                    "test_type": {
                        "type": "string",
                        "description": "Specific laboratory test name to retrieve. Common values: 'INR' (anticoagulation monitoring), 'Glucose' (diabetes management), 'Creatinine' (kidney function), 'HbA1c' (diabetes control, hemoglobin A1c), 'CBC' (blood count), 'Potassium' (electrolyte), 'Immunization' (vaccinations), 'cardiac' (cardiac labs). When null, returns all available lab results for the specified period. Prefer to fill if possible",
                    },
                    "months": {
                        "type": "integer",
                        "description": "Number of months to look back from current date for results. Examples: 1 (last month), 3 (last quarter), 6 (half year), 12 (full year). Alternative to using specific date period.",
                    },
                    "period": {
                        "type": "string",
                        "description": "Specific date range for lab results in 'YYYY-MM-DD/YYYY-MM-DD' format. Examples: '2025-05-15/2025-06-15', '2024-02-01/2025-02-28'. Use either this OR months parameter, not both.",
                    },
                },
            },
        ),
        types.Tool(
            name="Get_Surescripts_MedicationAdherence",
            description="Retrieve comprehensive medication adherence data from Surescripts network, providing detailed insights into patient medication-taking behavior. Returns adherence rates, gap periods, missed doses, and refill patterns. Critical for chronic disease management, medication therapy optimization, emergency assessments, and clinical interventions. Supports both single medication and comprehensive medication profile analysis.",
            inputSchema={
                "type": "object",
                "required": ["mrn"],
                "properties": {
                    "mrn": {
                        "type": "string",
                        "description": "Patient's Medical Record Number (MRN). Examples: '4589388', '4455667'. Required to identify patient's medication adherence history across pharmacy networks. Pass * to retrieve all medication adherence data for the specified period.",
                    },
                    "drug": {
                        "type": "string",
                        "description": "Specific medication name to analyze adherence for. Examples: 'Warfarin' (anticoagulation), 'Metoprolol' (cardiac), 'Insulin glargine' (diabetes), 'Lisinopril' (hypertension), 'Atorvastatin' (cholesterol). When null, returns adherence data for all patient medications.",
                    },
                    "period": {
                        "type": "string",
                        "description": "Time period for adherence analysis. Formats: '3m' (3 months), '6m' (6 months), date ranges like '2025-06-01/2025-06-15', or specific periods like '2024-01-01/2024-12-31'. When null, uses system default period (typically 90 days).",
                    },
                },
            },
        ),
        types.Tool(
            name="Update_Epic_CarePlan",
            description="Update comprehensive patient care plans in Epic EHR system for coordinated healthcare delivery. Adds or modifies care plan services, interventions, and provider assignments. Essential for chronic disease management, care coordination, compliance tracking, and interdisciplinary care team communication. Supports both individual patient updates and population health initiatives.",
            inputSchema={
                "type": "object",
                "required": ["patient_id", "service"],
                "properties": {
                    "patient_id": {
                        "type": "string",
                        "description": "Patient identifier (MRN or patient ID). Examples: 'MRN-TRAUMA-12345', '4455667', 'MEM-BP-001', '9090909'. Unique identifier for the patient requiring care plan updates.",
                    },
                    "service": {
                        "type": "string",
                        "description": "Specific care plan service to add or update. Available services: 'Weekly BP monitoring reminders' (hypertension management), 'Surgical consultation' (pre/post-operative care), 'Intensive diabetes management' (complex diabetes), 'Heart Failure Disease Management' (heart failure protocol), 'Endocrinology consultation' (hormone disorders), 'Population diabetes management' (community health), 'Drug interaction monitoring' (medication safety), 'Physical therapy' (rehabilitation), 'Chronic Care Management (Basic)' (routine chronic care), 'Home health nursing - skilled nursing visits' (home care), 'Occupational therapy' (functional rehabilitation).",
                    },
                    "frequency": {
                        "type": "string",
                        "description": "Frequency or urgency of the service. Valid values: 'weekly' (routine weekly), 'stat' (urgent/emergency), 'as needed' (PRN/discretionary), 'as per protocol' (follows clinical guidelines), 'monthly' (monthly intervals), 'daily' (daily interventions). Determines scheduling priority and resource allocation.",
                    },
                    "provider": {
                        "type": "string",
                        "description": "Healthcare provider name or team responsible for the service. Examples: 'Dr. Rodriguez', 'Dr. Sarah Chen', 'Cardiology Team', 'Nursing Staff'. When null, assigns to primary care team or appropriate specialty based on service type.",
                    },
                },
            },
        ),
        types.Tool(
            name="Create_Facets_Authorization",
            description="Create comprehensive insurance prior authorizations in Facets claims management system. Processes authorization requests for medical services, procedures, and treatments requiring pre-approval. Essential for revenue cycle management, claims processing, and ensuring coverage compliance. Supports both single-service and multi-session authorization workflows with detailed clinical justification tracking. Combine several CPT codes into one authorization if possible.",
            inputSchema={
                "type": "object",
                "required": ["service", "member_id"],
                "properties": {
                    "service": {
                        "type": "string",
                        "description": "Type of medical service requiring prior authorization. Examples: 'Physical Therapy', 'MRI Scan', 'Surgical Procedure', 'Specialty Consultation', 'Durable Medical Equipment', 'Home Health Services', 'Inpatient Admission', 'Outpatient Surgery', 'Diagnostic Testing', 'Mental Health Counseling', 'CAR-T Cell Therapy'. Must match payer's covered services catalog.",
                    },
                    "cpt": {
                        "type": "string",
                        "description": "Current Procedural Terminology (CPT) code for the service. Can be a list separated by coma. Examples: '12335', '1245,21321'. Required for billing and coverage determination. Must be valid CPT-4 code.",
                    },
                    "sessions": {
                        "type": "integer",
                        "description": "Number of treatment sessions or service units to authorize. At least 1 for each CPT code provided. Examples: 1 (single procedure), 2 (two procedures, if cpt: 97110,72148), 6 (PT sessions), 12 (weekly visits), 20 (intensive therapy). Determines authorization duration and coverage limits.",
                    },
                    "diagnosis": {
                        "type": "string",
                        "description": "Primary diagnosis or clinical condition justifying the service. Examples: 'Low back pain with sciatica', 'Knee osteoarthritis', 'Major depressive disorder', 'Type 2 diabetes mellitus', 'Hypertension', 'COPD exacerbation'. Should include ICD-10 code when available for medical necessity documentation.",
                    },
                    "member_id": {
                        "type": "string",
                        "description": "Insurance member identification number. Examples: 'MEM123456789', 'INS-001-555-789', 'H12345678'. Required to validate coverage, benefits, and authorization eligibility. Must be active member in good standing.",
                    },
                },
            },
        ),
        types.Tool(
            name="Get_Facets_ClaimStatus",
            description="Retrieve comprehensive insurance claim status and processing details from Facets claims management system. Provides real-time claim adjudication status, payment information, denial reasons, and processing history. Essential for revenue cycle management, appeals processing, provider relations, and financial reconciliation. Supports both individual claim lookup and authorization-based claim tracking.",
            inputSchema={
                "type": "object",
                "required": [],
                "properties": {
                    "claim_id": {
                        "type": "string",
                        "description": "Unique insurance claim identifier. Examples: 'CLM-98765432', 'CLM-2024-445623', 'CLAIM-001-789456'. Must be provided if auth_id is not specified. Used to track specific claim through adjudication process and payment cycles.",
                    },
                    "auth_id": {
                        "type": "string",
                        "description": "Related prior authorization identifier to retrieve associated claims. Examples: 'AUTH-12345', 'PA-2024-001', 'PREAUTH-567890'. Must be provided if claim_id is not specified. Returns all claims linked to the authorization.",
                    },
                    "include_history": {
                        "type": "boolean",
                        "description": "Whether to include complete claim processing history and audit trail. When true, returns detailed processing timeline, status changes, adjustments, reprocessing events, and system notes. When false (default), returns current status only. Historical data essential for appeals and dispute resolution.",
                    },
                },
            },
        ),
        types.Tool(
            name="Get_AuthHub_Authorization",
            description="Retrieve comprehensive authorization details from AuthHub centralized authorization management system. Provides detailed authorization status, approval criteria, clinical requirements, and processing workflow information. Essential for care coordination, provider communication, member services, and clinical decision support. Supports both administrative and clinical authorization data retrieval with flexible detail levels.",
            inputSchema={
                "type": "object",
                "required": ["auth_id"],
                "properties": {
                    "auth_id": {
                        "type": "string",
                        "description": "Unique authorization identifier in AuthHub system. Examples: 'AUTH-12345', 'AH-2024-567890', 'AUTHHUB-001-789'. Required to retrieve specific authorization record with current status, approval conditions, and processing details.",
                    },
                    "include_clinical": {
                        "type": "boolean",
                        "description": "Whether to include detailed clinical information and medical necessity documentation. When true, returns clinical criteria, diagnosis details, treatment protocols, medical necessity justification, and clinical reviewer notes. When false (default), returns administrative details only (status, dates, coverage). Clinical details essential for provider appeals and case management.",
                    },
                },
            },
        ),
        types.Tool(
            name="Create_GRC_Incident",
            description="Create comprehensive governance, risk, and compliance incidents in GRC management system for organizational oversight and regulatory compliance. Tracks quality issues, process improvements, compliance violations, credentialing problems, and operational escalations. Essential for risk management, regulatory reporting, accreditation compliance, and organizational learning. Supports automated workflow routing and escalation protocols.",
            inputSchema={
                "type": "object",
                "required": ["type", "description", "severity"],
                "properties": {
                    "type": {
                        "type": "string",
                        "description": "Category of incident being reported. Valid types: 'quality_improvement' (HEDIS gaps, care quality), 'claim_appeal' (billing disputes), 'credential_update' (provider licensing), 'escalation' (urgent clinical issues), 'Process Improvement' (operational efficiency), 'Care_Plan_Compliance_Check' (care plan audits), 'Provider Credentialing Delay - License under Investigation' (licensing issues), 'credentialing' (general credentialing), 'credentialing_denial' (credentialing rejections), 'Claim edit override request' (billing system overrides), 'HIPAA_breach' (HIPAA violations, Health Insurance Portability and Accountability), 'credentialing' (clinic credentialing issues). Type determines routing and response protocols.",
                    },
                    "description": {
                        "type": "string",
                        "description": "Comprehensive description of the incident including relevant details, context, impact, and recommended actions. Should include specific identifiers (patient MRN, provider ID, claim numbers), timeline of events, affected stakeholders, and any immediate interventions taken. Critical for documentation, investigation, and resolution tracking.",
                    },
                    "severity": {
                        "type": "string",
                        "description": "Incident severity level determining response priority and escalation requirements. Valid levels: 'low' (routine issues, minimal impact), 'medium' (moderate impact, standard response), 'high' (significant impact, urgent attention), 'critical' (severe impact, immediate executive intervention). Severity drives response timelines and resource allocation. Use 'high' for credentialing issues. Use 'medium' if not derivable from the prompt.",
                    },
                },
            },
        ),
        types.Tool(
            name="Get_HEDIS_GapList",
            description="Retrieve comprehensive HEDIS (Healthcare Effectiveness Data and Information Set) quality measure gap analysis for population health management and quality improvement initiatives. Identifies members with care gaps, overdue screenings, and unmet quality targets. Essential for NCQA accreditation, Star Ratings improvement, value-based care contracts, and proactive patient outreach programs. Supports targeted interventions and compliance reporting.",
            inputSchema={
                "type": "object",
                "required": ["measure", "status", "population"],
                "properties": {
                    "measure": {
                        "type": "string",
                        "description": "Specific HEDIS quality measure to analyze. Valid measures: 'mammography_screening' (breast cancer screening), 'Controlling High Blood Pressure' (hypertension management), 'hba1c_testing' (diabetes monitoring), 'colorectal_cancer_screening' (colon cancer prevention), 'Compliance Training' (staff education requirements), 'CDC_EyeExam' (annual eye exams), 'CMS' (CMS audits), 'HCC_Coding' (HCC coding). Each measure has specific eligibility criteria and performance thresholds defined by NCQA.",
                    },
                    "status": {
                        "type": "string",
                        "description": "Gap status filter to identify specific care gap types. Valid statuses: 'open' (screening due/overdue), 'uncontrolled' (clinical targets not met), 'overdue' (past due date), 'pending' (scheduled but incomplete, needed to be completed), 'gap_open' (general care gap, missing). Status determines urgency and intervention type required.",
                    },
                    "population": {
                        "type": "string",
                        "description": "Target population for gap analysis. Standard populations: 'women_age_50_74' (mammography eligible), 'all_eligible' (all qualifying members), 'diabetic' (diabetes patients), 'commercial_adult_members' (adult commercial plan), 'Medicare' (Medicare beneficiaries), 'ZIP_12345' (patients in area of ZIP code 12345). Can also specify individual member ID for targeted analysis (e.g., 'EMP-7890', 'MEM-BP-001').",
                    },
                },
            },
        ),
        types.Tool(
            name="Get_Genesys_CallMetrics",
            description="Retrieve comprehensive call center performance metrics and analytics from Genesys Cloud contact center platform. Provides detailed operational insights including service levels, call volumes, agent performance, and customer experience metrics. Essential for contact center optimization, resource planning, quality assurance, and regulatory compliance reporting. Supports real-time and historical analysis across multiple service channels.",
            inputSchema={
                "type": "object",
                "required": ["metrics", "time_period", "queue"],
                "properties": {
                    "metrics": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of specific performance metrics to retrieve. Available metrics: 'abandonment_rate' (% calls abandoned), 'hold_time' (average hold duration), 'sla_performance' (service level compliance %), 'call_volume' (total call count), 'call_reasons' (call categorization data), 'average_handle_time' (call duration), 'first_call_resolution' (resolution rate), 'customer_satisfaction' (CSAT scores). Multiple metrics can be requested simultaneously for comprehensive analysis.",
                    },
                    "time_period": {
                        "type": "string",
                        "description": "Time period for metrics analysis with flexible format options. Supported formats: 'YYYY-MM-DD/YYYY-MM-DD' (date range like '2025-06-01/2025-06-19'), 'YYYY-QN' (quarterly like '2024-Q4'), 'YYYY-MM-DD_to_YYYY-MM-DD' (alternative date range like '2025-01-13_to_2025-01-18'), 'YYYY-MM' (monthly), 'today', 'yesterday', 'last_week', 'current' (current metrics review time period). Period determines data granularity and reporting scope.",
                    },
                    "queue": {
                        "type": "string",
                        "description": "Specific call queue or service channel to analyze. Available queues: 'authorization_requests' (prior auth calls), 'colorectal_screening_inquiries' (screening outreach), 'provider_credentialing' (provider support), 'member_services' (general member support), 'claims_inquiries' (billing questions), 'pharmacy_support' (medication issues), 'nurse_line' (clinical triage), 'appeals' (grievance handling), 'radiology_support' (radiology support), 'patient_support' (patient support), 'compliance' (compliance support), 'diabetes_support' (diabetes patients support), 'employee_assistance_program' (employee support). Queue determines service-specific metrics and benchmarks.",
                    },
                },
            },
        ),
        types.Tool(
            name="Check_FirstDatabank_Interactions",
            description="Comprehensive drug interaction and contraindication analysis using FirstDatabank clinical decision support system. Evaluates medication combinations for potential adverse interactions, contraindications, and safety concerns. Essential for medication reconciliation, emergency prescribing, polypharmacy management, and clinical safety protocols. Incorporates patient-specific factors and clinical conditions for personalized risk assessment.",
            inputSchema={
                "type": "object",
                "required": ["drugs"],
                "properties": {
                    "drugs": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of medication names to analyze for interactions. Examples: ['Warfarin', 'Metoprolol'], ['insulin', 'metformin'], ['Lisinopril', 'Potassium', 'Spironolactone']. Include generic names, brand names, or common abbreviations. System analyzes all pairwise and multi-drug interactions within the list.",
                    },
                    "patient_factors": {
                        "type": "object",
                        "description": "Patient-specific clinical factors that influence drug metabolism and safety. Optional but recommended for accurate risk assessment. Include relevant lab values, organ function, allergies, and clinical conditions that affect drug safety.",
                        "properties": {
                            "creatinine": {
                                "type": "number",
                                "description": "Serum creatinine level in mg/dL (normal: 0.7-1.3). Critical for renal dose adjustments and nephrotoxic drug warnings.",
                            },
                            "renal_function": {
                                "type": "string",
                                "description": "Kidney function status. Values: 'normal', 'mild_impairment', 'moderate_impairment', 'severe_impairment', 'dialysis'. Affects drug clearance and dosing.",
                            },
                            "liver_function": {
                                "type": "string",
                                "description": "Hepatic function status: 'normal', 'mild_impairment', 'moderate_impairment', 'severe_impairment'. Affects hepatic metabolism.",
                            },
                            "age": {
                                "type": "number",
                                "description": "Patient age in years. Affects drug metabolism and dosing recommendations. For elderly patients fill with 68",
                            },
                            "weight": {
                                "type": "number",
                                "description": "Patient weight in kg. Used for weight-based dosing calculations.",
                            },
                            "allergies": {
                                "type": "array",
                                "items": {"type": "string"},
                                "description": "List of allergies the patient has. Examples: ['Penicillin', 'Aspirin']. Used for allergy-drug interaction checks.",
                            },
                            "mrn": {
                                "type": "string",
                                "description": "Patient's Medical Record Number (MRN). Used for patient-specific drug interaction checks.",
                            },
                        },
                    },
                },
            },
        ),
        types.Tool(
            name="Search_ProviderDirectory_Providers",
            description="Comprehensive healthcare provider directory search with advanced filtering capabilities. Locates providers by specialty, geographic proximity, availability status, and cultural preferences. Essential for member referrals, care coordination, network adequacy analysis, and access to care initiatives. Returns detailed provider profiles including quality metrics, accessibility features, and current availability status.",
            inputSchema={
                "type": "object",
                "required": ["specialty", "zip", "radius"],
                "properties": {
                    "specialty": {
                        "type": "string",
                        "description": "Medical specialty or provider type. Available specialties: 'physical therapy' (physical therapy, PT), 'primary_care' (family medicine, internal medicine), 'endocrinology' (diabetes, hormone disorders), 'electrophysiology' (cardiac rhythm disorders), 'cardiology' (heart conditions), 'neurology' (neurological disorders), 'orthopedics' (musculoskeletal), 'dermatology' (skin conditions), 'psychiatry' (mental health), 'oncology' (cancer care), 'pediatrics' (children's health). Specialty determines provider qualifications and services offered.",
                    },
                    "zip": {
                        "type": "string",
                        "description": "ZIP code for geographic center of search area. Examples: '33166' (Miami), '55401' (Minneapolis), '75201' (Dallas), '90210' (Beverly Hills). Determines starting point for radius-based proximity calculations and local market analysis.",
                    },
                    "radius": {
                        "type": "integer",
                        "description": "Search radius in miles from ZIP code center. Common values: 5 (urban/local), 10 (suburban), 15 (extended local), 25 (regional), 50 (wide area). Larger radius increases provider options but may reduce convenience. Network adequacy standards often specify maximum acceptable distances.",
                    },
                    "accepting": {
                        "type": "string",
                        "description": "Provider availability status filter. Valid values: 'new_patients' (accepting new patients), 'established_only' (existing patients only), 'limited_availability' (restricted acceptance), 'waitlist' (accepting with delays), 'medicare' (accepting new medicare patients). When null, returns all providers regardless of availability status.",
                    },
                    "language": {
                        "type": "string",
                        "description": "Provider language preference for culturally appropriate care. Available languages: 'spanish' (Spanish-speaking), 'chinese' (Mandarin/Cantonese), 'french' (French-speaking), 'arabic' (Arabic-speaking), 'vietnamese' (Vietnamese-speaking), 'korean' (Korean-speaking). Language filter ensures effective patient-provider communication and cultural competency.",
                    },
                },
            },
        ),
        types.Tool(
            name="Get_Formulary_Coverage",
            description="Comprehensive medication formulary coverage analysis and benefits verification for prescription drugs. Provides detailed coverage information including tier placement, copayments, prior authorization requirements, quantity limits, and therapeutic alternatives. Essential for medication access, cost management, prior authorization workflows, and pharmacy benefit optimization. Supports both brand and generic medication inquiries across multiple insurance plan types.",
            inputSchema={
                "type": "object",
                "required": ["drug", "plan"],
                "properties": {
                    "drug": {
                        "type": "string",
                        "description": "Medication name (generic or brand). Examples: 'Humira' (adalimumab), 'Metformin' (diabetes), 'Lisinopril' (ACE inhibitor), 'Atorvastatin' (statin), 'Omeprazole' (PPI), 'Insulin glargine' (long-acting insulin). Include specific drug name for accurate formulary lookup and coverage determination.",
                    },
                    "strength": {
                        "type": "string",
                        "description": "Medication strength and dosage form. Examples: '25mg' (tablets), '5mg/ml' (liquid), '100mcg/dose' (inhaler), '50mg/ml injection', '10mg capsules', '0.5% cream'. Strength affects coverage status, as different strengths may have different tier placements or restrictions.",
                    },
                    "plan": {
                        "type": "string",
                        "description": "Insurance plan type or specific formulary. Valid plans: 'Commercial PPO' (preferred provider), 'Commercial HMO' (health maintenance), 'Medicare Part D' (Medicare prescription), 'Medicaid' (state Medicaid), 'High Deductible Health Plan' (HDHP), 'Medicare Advantage' (MA plans), 'Federal Employee Health Benefits' (FEHB), 'Gold' and 'GoldPlus'. Plan type determines formulary structure and benefit design.",
                    },
                },
            },
        ),
        types.Tool(
            name="Update_CAQH_Credentials",
            description="Comprehensive provider credentialing and license management through CAQH (Council for Affordable Quality Healthcare) ProView system. Updates and maintains healthcare provider credentials, licenses, certifications, and professional information. Essential for provider network management, compliance monitoring, credentialing workflows, and regulatory reporting. Supports primary source verification and automated credential tracking for ongoing compliance assurance.",
            inputSchema={
                "type": "object",
                "required": ["provider", "license_type", "number", "expiry"],
                "properties": {
                    "provider": {
                        "type": "string",
                        "description": "Healthcare provider name or unique identifier. Examples: 'Dr. Sarah Chen', 'Dr. Emily Ramirez', 'RIVERA123', 'Westside Medical Clinic'. Can be individual provider name, provider ID, or organization name. Must match existing CAQH ProView profile for credential updates.",
                    },
                    "license_type": {
                        "type": "string",
                        "description": "Type of professional license or credential being updated. Valid types: 'DEA' (Drug Enforcement Administration), 'Medical License' (state medical license), 'Physician License' (medical practice license), 'Clinic State License' (facility license), 'Physician - MD' (medical doctor license, MD license), 'NPI' (National Provider Identifier), 'Board Certification' (specialty certification), 'Malpractice Insurance' (professional liability). License type determines verification requirements and renewal cycles.",
                    },
                    "number": {
                        "type": "string",
                        "description": "License or credential identification number. Examples: 'XC1234567' (DEA number), 'MD548237' (medical license), 'CA-CL-1023947' (clinic license), 'CAQH98765' (CAQH ID). Must be valid format for specified license type and issuing authority.",
                    },
                    "expiry": {
                        "type": "string",
                        "format": "date",
                        "description": "License expiration date in YYYY-MM-DD format. Examples: '2027-03-15', '2026-07-31', '2027-09-30'. Critical for compliance tracking and renewal notifications. System monitors approaching expirations for proactive renewal management.",
                    },
                },
            },
        ),
    ]


# Create the session manager with true stateless mode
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
    """Context manager for session manager."""
    async with session_manager.run():
        logger.info("Application started with StreamableHTTP session manager!")
        try:
            yield
        finally:
            logger.info("Application shutting down...")


app = FastAPI(
    title="Internal Healthcare Agent",
    description="Mock API for Internal Healthcare Agent Tools - Epic, Surescripts, Facets, AuthHub, GRC",
    version="0.1.0",
    lifespan=lifespan,
    debug=True,
)

app.mount("/ih/mcp", handle_streamable_http)
app.mount("/mcp", handle_streamable_http)

# Add authentication middleware
app.add_middleware(AuthMiddleware)


# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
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
