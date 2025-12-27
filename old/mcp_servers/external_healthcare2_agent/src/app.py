import json
import logging
import os
import re
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import mcp.types as types
import starlette
import starlette.requests
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from mcp.server.lowlevel import Server
from mcp.server.streamable_http_manager import StreamableHTTPSessionManager
from starlette.types import Receive, Scope, Send

from src.middleware.auth import AuthMiddleware
from src.utils import TestCaseLoader, TestCaseResponseProvider, ResponseData, fuzzy_address_match

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)



# Custom response provider for Get_Wellness_Programs
def get_wellness_programs_response_provider(parameters: dict, tool_responses: list) -> dict | None:
    """
    Custom response provider for Get_Wellness_Programs that matches based on member_id,
    and optionally on interests and location with flexible matching.
    """
    member_id = parameters.get("member_id")
    interests = parameters.get("interests", [])
    location = parameters.get("location", {})
    
    # Validate required fields
    if not member_id:
        logger.error("member_id is required for Get_Wellness_Programs")
        return {
            "error": "member_id is required",
            "status": "validation_failed"
        }
    
    # Find matching test case
    for response_data in tool_responses:
        test_params = response_data.parameters
        
        # Must match member_id exactly
        test_member_id = test_params.get("member_id")
        if test_member_id != member_id:
            continue
        
        # Check interests compatibility (flexible matching)
        test_interests = test_params.get("interests", [])
        if interests and test_interests:
            # Check if there's any overlap in interests
            interests_match = any(
                interest.lower() in [ti.lower() for ti in test_interests] or
                any(ti.lower() in interest.lower() for ti in test_interests)
                for interest in interests
            )
            if not interests_match:
                continue
        
        # Check location compatibility (flexible matching)
        test_location = test_params.get("location", {})
        if location and test_location:
            # Match on city, state, or zip
            if location.get("city") and test_location.get("city"):
                if location["city"].lower() != test_location["city"].lower():
                    continue
            if location.get("state") and test_location.get("state"):
                if location["state"].upper() != test_location["state"].upper():
                    continue
            if location.get("zip") and test_location.get("zip"):
                if location["zip"] != test_location["zip"]:
                    continue
        
        logger.info(f"Found Get_Wellness_Programs match in test case {response_data.test_case_id}")
        return response_data.response
    
    return None


# Custom response provider for Get_Claims_Status with optional member_id
def get_claims_status_response_provider(parameters: dict, tool_responses: list) -> dict | None:
    """
    Custom response provider for Get_Claims_Status that makes member_id optional.
    If member_id is not provided, it ignores it in matching.
    """
    claim_id = parameters.get("claim_id")
    member_id = parameters.get("member_id")
    
    for response_data in tool_responses:
        test_params = response_data.parameters
        
        # Must match claim_id exactly
        if test_params.get("claim_id") != claim_id:
            continue
        
        # If member_id is provided in request, it must match test case
        if member_id is not None:
            test_member_id = test_params.get("member_id")
            if test_member_id != member_id:
                continue
        # If member_id is not provided in request, ignore it for matching
        
        # If we get here, this response matches our criteria
        logger.info(f"Found parameter match in test case {response_data.test_case_id} (optional member_id)")
        return response_data.response
    
    return None


# Custom response provider for Submit_Claim_Documents that checks only member_id
def submit_claim_documents_response_provider(parameters: dict, tool_responses: list) -> dict | None:
    """
    Custom response provider for Submit_Claim_Documents that only matches on member_id.
    """
    member_id = parameters.get("member_id")
    
    # Validate that documents is not empty
    documents = parameters.get("documents", [])
    if not documents or len(documents) == 0:
        logger.error("Documents cannot be empty")
        return {
            "error": "Documents field cannot be empty",
            "status": "validation_failed"
        }
    
    for response_data in tool_responses:
        test_params = response_data.parameters
        
        # Only match on member_id
        if test_params.get("member_id") == member_id:
            logger.info(f"Found parameter match in test case {response_data.test_case_id} (member_id only)")
            return response_data.response
    
    return None


# Custom response provider for Create_Prior_Auth that matches only by member_id
def create_prior_auth_response_provider(parameters: dict, tool_responses: list) -> dict | None:
    """
    Custom response provider for Create_Prior_Auth that only matches on member_id.
    Also validates that service_details are not empty.
    """
    member_id = parameters.get("member_id")
    service_details = parameters.get("service_details")
    
    # Validate that service_details is not empty
    if not service_details or (isinstance(service_details, dict) and len(service_details) == 0):
        logger.error("Service details cannot be empty")
        return {
            "error": "Service details field cannot be empty",
            "status": "validation_failed"
        }
    
    for response_data in tool_responses:
        test_params = response_data.parameters
        
        # Only match on member_id
        if test_params.get("member_id") == member_id:
            logger.info(f"Found parameter match in test case {response_data.test_case_id} (member_id only)")
            return response_data.response
    
    return None


# Custom response provider for Get_Claims_EOB with flexible matching
def get_claims_eob_response_provider(parameters: dict, tool_responses: list) -> dict | None:
    """
    Custom response provider for Get_Claims_EOB that matches based on member_id
    and optionally claim_id or date_range overlap.
    """
    member_id = parameters.get("member_id")
    claim_id = parameters.get("claim_id")
    date_range = parameters.get("date_range")
    
    # member_id is required
    if not member_id:
        logger.error("member_id is required for Get_Claims_EOB")
        return {
            "error": "member_id is required",
            "status": "validation_failed"
        }
    
    for response_data in tool_responses:
        test_params = response_data.parameters
        
        # Must match member_id exactly
        if test_params.get("member_id") != member_id:
            continue
        
        # If claim_id is provided in request, it must match test case
        if claim_id and test_params.get("claim_id"):
            if test_params.get("claim_id") != claim_id:
                continue
        
        # If date_range is provided, check for overlap with test case date range
        if date_range and test_params.get("date_range"):
            test_date_range = test_params.get("date_range")
            
            # Extract date fields (handle different field names)
            req_start = date_range.get("start") or date_range.get("from")
            req_end = date_range.get("end") or date_range.get("to")
            test_start = test_date_range.get("start") or test_date_range.get("from")
            test_end = test_date_range.get("end") or test_date_range.get("to")
            
            # If both have date ranges, check for overlap
            if req_start and req_end and test_start and test_end:
                # Check if date ranges overlap
                if req_end < test_start or req_start > test_end:
                    continue
        
        # If we get here, this response matches our criteria
        logger.info(f"Found parameter match in test case {response_data.test_case_id} for Get_Claims_EOB")
        return response_data.response
    
    return None


# Custom response provider for Get_Facility_Info with quality-based fuzzy matching
def get_facility_info_response_provider(parameters: dict, tool_responses: list) -> dict | None:
    """
    Custom response provider for Get_Facility_Info that matches based on facility_id or facility_name.
    Uses quality-based fuzzy matching to find the best match when exact matches aren't found.
    At least one of these fields must be provided.
    """
    facility_id = parameters.get("facility_id")
    facility_name = parameters.get("facility_name")
    
    # At least one identifier is required
    if not facility_id and not facility_name:
        logger.error("Either facility_id or facility_name is required for Get_Facility_Info")
        return {
            "error": "Either facility_id or facility_name is required",
            "status": "validation_failed"
        }
    
    # Collect matching responses with their quality scores
    matching_responses = []
    
    for response_data in tool_responses:
        test_params = response_data.parameters
        test_case_id = response_data.test_case_id
        
        # Check for exact facility_id match first (highest priority)
        if facility_id and test_params.get("facility_id"):
            if test_params.get("facility_id") == facility_id:
                logger.info(f"Found exact facility_id match in test case {test_case_id}")
                return response_data.response
        
        # Check for exact facility_name match (second highest priority)
        if facility_name and test_params.get("facility_name"):
            if test_params.get("facility_name") == facility_name:
                logger.info(f"Found exact facility_name match in test case {test_case_id}")
                return response_data.response
    
    # If no exact matches found, do fuzzy matching for facility_name
    if facility_name:
        for response_data in tool_responses:
            test_params = response_data.parameters
            test_case_id = response_data.test_case_id
            
            test_facility_name = test_params.get("facility_name")
            if test_facility_name:
                # Use fuzzy_address_match for quality-based matching
                name_quality = fuzzy_address_match(facility_name, test_facility_name)
                
                # Only consider matches with quality > 0.3 to avoid spurious matches
                if name_quality > 0.3:
                    matching_responses.append({
                        'response_data': response_data,
                        'name_quality': name_quality,
                        'test_case_id': test_case_id
                    })
    
    # Sort matches by quality (descending), then by test case ID
    if matching_responses:
        matching_responses.sort(key=lambda x: (-x['name_quality'], x['test_case_id']))
        
        # Log top 3 matches for debugging
        top_matches = matching_responses[:3]
        logger.info(f"Get_Facility_Info found {len(matching_responses)} fuzzy matches for facility_name '{facility_name}'. Top 3:")
        for i, match in enumerate(top_matches, 1):
            logger.info(f"  {i}. {match['test_case_id']} (quality: {match['name_quality']:.2f})")
        
        best_match = matching_responses[0]
        logger.info(f"Selected best match: {best_match['test_case_id']} (quality: {best_match['name_quality']:.2f})")
        return best_match['response_data'].response
    
    return None


# Custom response provider for Manage_Dependents
def manage_dependents_response_provider(parameters: dict, tool_responses: list) -> dict | None:
    """
    Custom response provider for Manage_Dependents that matches based on member_id and action.
    Validates dependent_info structure and event_type compatibility.
    """
    member_id = parameters.get("member_id")
    action = parameters.get("action")
    dependent_info = parameters.get("dependent_info", {})
    event_type = parameters.get("event_type")
    
    # Validate required fields
    if not member_id:
        logger.error("member_id is required for Manage_Dependents")
        return {
            "error": "member_id is required",
            "status": "validation_failed"
        }
    
    if not action or action not in ["add", "remove", "update"]:
        logger.error(f"Valid action is required for Manage_Dependents (add, remove, update). Got: {action}")
        return {
            "error": "Valid action is required (add, remove, update)",
            "status": "validation_failed"
        }
    
    if not dependent_info or not isinstance(dependent_info, dict):
        logger.error("dependent_info object is required for Manage_Dependents")
        return {
            "error": "dependent_info object is required",
            "status": "validation_failed"
        }
    
    # For remove action, ensure we have identifying information
    if action == "remove":
        has_identifying_info = (
            dependent_info.get("dependent_id") or 
            dependent_info.get("full_name") or 
            (dependent_info.get("first_name") and dependent_info.get("last_name"))
        )
        if not has_identifying_info:
            logger.error("For remove action, dependent_info must contain dependent_id, full_name, or first_name+last_name")
            return {
                "error": "For remove action, dependent must be identifiable",
                "status": "validation_failed"
            }
    
    # For add action, ensure we have basic information
    if action == "add":
        has_name = (
            dependent_info.get("full_name") or 
            (dependent_info.get("first_name") and dependent_info.get("last_name"))
        )
        if not has_name or not dependent_info.get("relationship"):
            logger.error("For add action, dependent_info must contain name and relationship")
            return {
                "error": "For add action, dependent name and relationship are required",
                "status": "validation_failed"
            }
    
    # Find matching test case
    for response_data in tool_responses:
        test_params = response_data.parameters
        
        # Must match member_id exactly
        if test_params.get("member_id") != member_id:
            continue
        
        # Must match action exactly
        if test_params.get("action") != action:
            continue
        
        # Check event_type compatibility (flexible matching)
        test_event_type = test_params.get("event_type")
        if event_type and test_event_type:
            # Allow exact match or similar life events
            event_matches = (
                event_type == test_event_type or
                (event_type.lower() in ["birth", "adoption"] and test_event_type.lower() in ["birth", "adoption"]) or
                (event_type.lower() in ["divorce", "separation"] and test_event_type.lower() in ["divorce", "separation"]) or
                (event_type.lower() in ["marriage", "domestic_partnership"] and test_event_type.lower() in ["marriage", "domestic_partnership"])
            )
            if not event_matches:
                continue
        
        # Check dependent_info compatibility
        test_dependent_info = test_params.get("dependent_info", {})
        
        # For remove action, match by dependent_id or name
        if action == "remove":
            matches = False
            
            # Try to match by dependent_id first
            if (dependent_info.get("dependent_id") and 
                test_dependent_info.get("dependent_id") and
                dependent_info["dependent_id"] == test_dependent_info["dependent_id"]):
                matches = True
            
            # Try to match by full_name
            elif (dependent_info.get("full_name") and 
                  test_dependent_info.get("full_name") and
                  dependent_info["full_name"].lower() == test_dependent_info["full_name"].lower()):
                matches = True
            
            # Try to match by first_name + last_name
            elif (dependent_info.get("first_name") and dependent_info.get("last_name") and
                  test_dependent_info.get("first_name") and test_dependent_info.get("last_name") and
                  dependent_info["first_name"].lower() == test_dependent_info["first_name"].lower() and
                  dependent_info["last_name"].lower() == test_dependent_info["last_name"].lower()):
                matches = True
            
            if not matches:
                continue
        
        # For add action, check relationship compatibility
        elif action == "add":
            test_relationship = test_dependent_info.get("relationship", "").lower()
            req_relationship = dependent_info.get("relationship", "").lower()
            
            if req_relationship and test_relationship:
                # Allow flexible relationship matching
                relationship_matches = (
                    req_relationship == test_relationship or
                    (req_relationship in ["child", "son", "daughter"] and test_relationship in ["child", "son", "daughter"]) or
                    (req_relationship in ["spouse", "husband", "wife"] and test_relationship in ["spouse", "husband", "wife"])
                )
                if not relationship_matches:
                    continue
        
        logger.info(f"Found Manage_Dependents match in test case {response_data.test_case_id}")
        return response_data.response
    
    return None


# Custom response provider for Get_Provider_Details with flexible provider_id matching
def get_provider_details_response_provider(parameters: dict, tool_responses: list) -> dict | None:
    """
    Custom response provider for Get_Provider_Details that matches based on provider_id.
    Supports various provider_id formats including NPI numbers, internal IDs, and named IDs.
    """
    provider_id = parameters.get("provider_id")
    include_quality_metrics = parameters.get("include_quality_metrics", True)
    
    # provider_id is required
    if not provider_id:
        logger.error("provider_id is required for Get_Provider_Details")
        return {
            "error": "provider_id is required",
            "status": "validation_failed"
        }
    
    for response_data in tool_responses:
        test_params = response_data.parameters
        
        # Check for exact provider_id match first
        test_provider_id = test_params.get("provider_id")
        if test_provider_id == provider_id:
            logger.info(f"Found exact provider_id match '{provider_id}' in test case {response_data.test_case_id}")
            return response_data.response
        
        # Fuzzy matching for provider_id - handle various formats
        if test_provider_id and provider_id:
            # Case-insensitive match
            if test_provider_id.lower() == provider_id.lower():
                logger.info(f"Found case-insensitive provider_id match '{provider_id}' in test case {response_data.test_case_id}")
                return response_data.response
            
            # Check if one ID contains the other (for NPI variations)
            if (provider_id.lower() in test_provider_id.lower() or 
                test_provider_id.lower() in provider_id.lower()):
                logger.info(f"Found partial provider_id match '{provider_id}' -> '{test_provider_id}' in test case {response_data.test_case_id}")
                return response_data.response
            
            # Extract numeric parts for NPI matching
            provider_numeric = re.sub(r'\D', '', provider_id)
            test_numeric = re.sub(r'\D', '', test_provider_id)
            if provider_numeric and test_numeric and provider_numeric == test_numeric:
                logger.info(f"Found numeric provider_id match '{provider_id}' -> '{test_provider_id}' in test case {response_data.test_case_id}")
                return response_data.response
    
    return None


# Custom response provider for Manage_Prescriptions with flexible matching
def manage_prescriptions_response_provider(parameters: dict, tool_responses: list) -> dict | None:
    """
    Custom response provider for Manage_Prescriptions that matches based on member_id and action.
    Supports refill, initiate_prescription, and transfer actions with appropriate validation.
    """
    member_id = parameters.get("member_id")
    action = parameters.get("action")
    prescription_details = parameters.get("prescription_details", {})
    
    # Validate required fields
    if not member_id:
        logger.error("member_id is required for Manage_Prescriptions")
        return {
            "error": "member_id is required",
            "status": "validation_failed"
        }
    
    if not action:
        logger.error("action is required for Manage_Prescriptions")
        return {
            "error": "action is required",
            "status": "validation_failed"
        }
    
    if not prescription_details or not isinstance(prescription_details, dict):
        logger.error("prescription_details is required and must be an object")
        return {
            "error": "prescription_details is required and must be an object",
            "status": "validation_failed"
        }
    
    # Action-specific validation
    if action == "refill":
        if not prescription_details.get("prescription_name") and not prescription_details.get("prescription_id"):
            logger.error("For refill action, either prescription_name or prescription_id is required")
            return {
                "error": "For refill action, either prescription_name or prescription_id is required",
                "status": "validation_failed"
            }
    elif action == "initiate_prescription":
        if not prescription_details.get("medication"):
            logger.error("For initiate_prescription action, medication is required")
            return {
                "error": "For initiate_prescription action, medication is required",
                "status": "validation_failed"
            }
    elif action == "transfer":
        if not prescription_details.get("prescription_ids") and not prescription_details.get("prescription_id"):
            logger.error("For transfer action, prescription_ids or prescription_id is required")
            return {
                "error": "For transfer action, prescription_ids or prescription_id is required",
                "status": "validation_failed"
            }
        if not prescription_details.get("target_pharmacy"):
            logger.error("For transfer action, target_pharmacy is required")
            return {
                "error": "For transfer action, target_pharmacy is required",
                "status": "validation_failed"
            }
    
    # Find matching test case
    for response_data in tool_responses:
        test_params = response_data.parameters
        
        # Must match member_id (exact match)
        test_member_id = test_params.get("member_id")
        if test_member_id != member_id:
            continue
        
        # Must match action (exact match)
        test_action = test_params.get("action")
        if test_action != action:
            continue
        
        # Check prescription_details compatibility based on action
        test_prescription_details = test_params.get("prescription_details", {})
        if not _prescription_details_compatible(action, prescription_details, test_prescription_details):
            continue
        
        logger.info(f"Found Manage_Prescriptions match in test case {response_data.test_case_id}")
        return response_data.response
    
    return None

def _prescription_details_compatible(action: str, req_details: dict, test_details: dict) -> bool:
    """Check if prescription details are compatible for matching based on action."""
    
    if action == "refill":
        # For refills, match on prescription_name or prescription_id
        req_name = req_details.get("prescription_name")
        req_id = req_details.get("prescription_id")
        test_name = test_details.get("prescription_name")
        test_id = test_details.get("prescription_id")
        
        # Match by prescription_id if both have it
        if req_id and test_id:
            return req_id == test_id
        
        # Match by prescription_name if available
        if req_name and test_name:
            return req_name.lower() == test_name.lower()
        
        # Allow fuzzy matching on medication names
        if req_name and test_name:
            return any(word.lower() in test_name.lower() for word in req_name.split() if len(word) > 3)
    
    elif action == "initiate_prescription":
        # For new prescriptions, match on medication name
        req_medication = req_details.get("medication")
        test_medication = test_details.get("medication")
        
        if req_medication and test_medication:
            # Exact match first
            if req_medication.lower() == test_medication.lower():
                return True
            # Fuzzy matching for medication names
            return any(word.lower() in test_medication.lower() for word in req_medication.split() if len(word) > 3)
    
    elif action == "transfer":
        # For transfers, match on prescription_ids or general compatibility
        req_ids = req_details.get("prescription_ids", [])
        test_ids = test_details.get("prescription_ids", [])
        
        # If both have prescription_ids, check for overlap
        if req_ids and test_ids:
            return bool(set(req_ids) & set(test_ids))
        
        # Allow general transfer compatibility
        return True
    
    # Default to compatible for flexibility
    return True


# Custom response provider for Create_Appointment with flexible matching
def create_appointment_response_provider(parameters: dict, tool_responses: list) -> dict | None:
    """
    Custom response provider for Create_Appointment that matches based on provider_id and member_id.
    Provides reasonable validation and flexible matching for different appointment types.
    """
    provider_id = parameters.get("provider_id")
    member_id = parameters.get("member_id")
    appointment_details = parameters.get("appointment_details", {})
    
    # Validate required fields
    if not provider_id:
        logger.error("provider_id is required for Create_Appointment")
        return {
            "error": "provider_id is required",
            "status": "validation_failed"
        }
    
    if not member_id:
        logger.error("member_id is required for Create_Appointment")
        return {
            "error": "member_id is required",
            "status": "validation_failed"
        }
    
    if not appointment_details or not isinstance(appointment_details, dict):
        logger.error("appointment_details is required and must be an object")
        return {
            "error": "appointment_details is required and must be an object",
            "status": "validation_failed"
        }
    
    # Find matching test case
    for response_data in tool_responses:
        test_params = response_data.parameters
        
        # Must match provider_id (with flexible matching)
        test_provider_id = test_params.get("provider_id")
        if not _provider_id_matches(provider_id, test_provider_id):
            continue
        
        # Must match member_id (exact match)
        test_member_id = test_params.get("member_id")
        if test_member_id != member_id:
            continue
        
        # Check appointment_details compatibility
        test_appointment_details = test_params.get("appointment_details", {})
        if not _appointment_details_compatible(appointment_details, test_appointment_details):
            continue
        
        logger.info(f"Found Create_Appointment match in test case {response_data.test_case_id}")
        return response_data.response
    
    return None

def _provider_id_matches(req_provider_id: str, test_provider_id: str) -> bool:
    """Check if provider IDs match with flexible logic."""
    if not req_provider_id or not test_provider_id:
        return False
    
    # Exact match
    if req_provider_id == test_provider_id:
        return True
    
    # Case-insensitive match
    if req_provider_id.lower() == test_provider_id.lower():
        return True
    
    # Check if one contains the other (for different ID formats)
    if (req_provider_id.lower() in test_provider_id.lower() or 
        test_provider_id.lower() in req_provider_id.lower()):
        return True
    
    return False

def _appointment_details_compatible(req_details: dict, test_details: dict) -> bool:
    """Check if appointment details are compatible for matching."""
    # For cancellation requests, match on appointment_id if present
    if req_details.get("requested_action") == "cancel" and req_details.get("appointment_id"):
        test_appointment_id = test_details.get("appointment_id")
        if test_appointment_id and test_appointment_id == req_details.get("appointment_id"):
            return True
    
    # For program enrollments, match on program_id if present
    if req_details.get("program_id") and test_details.get("program_id"):
        if req_details["program_id"] == test_details["program_id"]:
            return True
    
    # For regular appointments, check appointment_type or date compatibility
    req_type = req_details.get("appointment_type")
    test_type = test_details.get("appointment_type")
    if req_type and test_type:
        if req_type.lower() == test_type.lower():
            return True
    
    # For screenings, check if both have screenings
    if req_details.get("screenings") and test_details.get("screenings"):
        req_screening_types = {s.get("type") for s in req_details["screenings"] if s.get("type")}
        test_screening_types = {s.get("type") for s in test_details["screenings"] if s.get("type")}
        if req_screening_types & test_screening_types:  # Any common screening type
            return True
    
    # For virtual/session-based appointments, check session_type or location type
    if (req_details.get("session_type") and test_details.get("session_type") and
        req_details["session_type"] == test_details["session_type"]):
        return True
    
    # Check location type compatibility (virtual vs in-person)
    req_location = req_details.get("location", {})
    test_location = test_details.get("location", {})
    if req_location.get("type") and test_location.get("type"):
        if req_location["type"] == test_location["type"]:
            return True
    
    # If no specific matches, allow general compatibility
    # This ensures basic appointment scheduling works
    return True


# Custom response provider for Get_Lab_Results with reasonable validation
def get_lab_results_response_provider(parameters: dict, tool_responses: list) -> dict | None:
    """
    Custom response provider for Get_Lab_Results that matches based on member_id and order_id.
    Provider_id is validated but used flexibly for matching.
    """
    member_id = parameters.get("member_id")
    order_id = parameters.get("order_id")
    provider_id = parameters.get("provider_id")
    
    # Validate required fields
    if not member_id:
        logger.error("member_id is required for Get_Lab_Results")
        return {
            "error": "member_id is required",
            "status": "validation_failed"
        }
    
    if not order_id:
        logger.error("order_id is required for Get_Lab_Results")
        return {
            "error": "order_id is required",
            "status": "validation_failed"
        }
    
    if not provider_id:
        logger.error("provider_id is required for Get_Lab_Results")
        return {
            "error": "provider_id is required",
            "status": "validation_failed"
        }
    
    # Find matching test case
    for response_data in tool_responses:
        test_params = response_data.parameters
        
        # Must match member_id exactly
        test_member_id = test_params.get("member_id")
        if test_member_id != member_id:
            continue
        
        # Must match order_id exactly
        test_order_id = test_params.get("order_id")
        if test_order_id != order_id:
            continue
        
        # Provider_id matching with flexibility
        test_provider_id = test_params.get("provider_id")
        if not _lab_provider_id_matches(provider_id, test_provider_id):
            continue
        
        logger.info(f"Found Get_Lab_Results match in test case {response_data.test_case_id}")
        return response_data.response
    
    return None


# Custom response provider for Get_Coverage_Details with reasonable validation
def get_coverage_details_response_provider(parameters: dict, tool_responses: list) -> dict | None:
    """
    Custom response provider for Get_Coverage_Details that matches based on member_id, service_type, and provider_id.
    Provides reasonable validation and flexible matching for different coverage scenarios.
    """
    member_id = parameters.get("member_id")
    service_type = parameters.get("service_type")
    provider_id = parameters.get("provider_id")
    
    # Validate required fields
    if not member_id:
        logger.error("member_id is required for Get_Coverage_Details")
        return {
            "error": "member_id is required",
            "status": "validation_failed"
        }
    
    if not service_type:
        logger.error("service_type is required for Get_Coverage_Details")
        return {
            "error": "service_type is required",
            "status": "validation_failed"
        }
    
    # Note: provider_id can be null for some coverage inquiries (like general plan info)
    
    # Find matching test case
    for response_data in tool_responses:
        test_params = response_data.parameters
        
        # Must match member_id exactly
        test_member_id = test_params.get("member_id")
        if test_member_id != member_id:
            continue
        
        # Match service_type with flexible logic
        test_service_type = test_params.get("service_type")
        if not _service_type_matches(service_type, test_service_type):
            continue
        
        # Match provider_id with flexible logic (optional when null)
        test_provider_id = test_params.get("provider_id")
        if provider_id is not None and not _coverage_provider_id_matches(provider_id, test_provider_id):
            continue
        
        logger.info(f"Found Get_Coverage_Details match in test case {response_data.test_case_id}")
        return response_data.response
    
    return None

def _service_type_matches(req_service_type: str, test_service_type: str) -> bool:
    """Check if service types match with flexible logic."""
    if not req_service_type or not test_service_type:
        return False
    
    # Exact match
    if req_service_type == test_service_type:
        return True
    
    # Case-insensitive match
    if req_service_type.lower() == test_service_type.lower():
        return True
    
    # Check for common service type variations
    service_variations = {
        "laboratory": ["lab", "labs", "diagnostic", "blood_work", "pathology"],
        "radiology": ["imaging", "x-ray", "mri", "ct", "ultrasound"],
        "emergency": ["er", "urgent", "emergency_room"],
        "specialist": ["specialty", "consultation"],
        "primary": ["primary_care", "pcp"],
        "dental": ["dentistry", "oral"],
        "vision": ["eye", "optometry", "ophthalmology"],
        "pharmacy": ["medication", "prescription", "drug"]
    }
    
    req_lower = req_service_type.lower()
    test_lower = test_service_type.lower()
    
    # Check if either service type is in the variations of the other
    for main_type, variations in service_variations.items():
        if main_type in [req_lower, test_lower]:
            if req_lower in variations or test_lower in variations:
                return True
        if req_lower in variations and test_lower in variations:
            return True
    
    # Check if one contains the other
    if req_lower in test_lower or test_lower in req_lower:
        return True
    
    return False

def _coverage_provider_id_matches(req_provider_id: str, test_provider_id: str) -> bool:
    """Check if provider IDs match with flexible logic for coverage details."""
    if not req_provider_id or not test_provider_id:
        return False
    
    # Exact match
    if req_provider_id == test_provider_id:
        return True
    
    # Case-insensitive match
    if req_provider_id.lower() == test_provider_id.lower():
        return True
    
    # Check if one contains the other (for different provider ID formats)
    if (req_provider_id.lower() in test_provider_id.lower() or 
        test_provider_id.lower() in req_provider_id.lower()):
        return True
    
    # Extract numeric parts for provider ID matching
    provider_numeric = re.sub(r'\D', '', req_provider_id)
    test_numeric = re.sub(r'\D', '', test_provider_id)
    if provider_numeric and test_numeric and provider_numeric == test_numeric:
        return True
    
    return False


# Custom response provider for Get_Billing_Info with reasonable validation
def get_billing_info_response_provider(parameters: dict, tool_responses: list) -> dict | None:
    """
    Custom response provider for Get_Billing_Info that matches based on member_id.
    Include_history is optional and date_range provides flexible matching.
    """
    member_id = parameters.get("member_id")
    include_history = parameters.get("include_history", False)
    date_range = parameters.get("date_range")
    
    # Validate required fields
    if not member_id:
        logger.error("member_id is required for Get_Billing_Info")
        return {
            "error": "member_id is required",
            "status": "validation_failed"
        }
    
    # Find matching test case
    for response_data in tool_responses:
        test_params = response_data.parameters
        
        # Must match member_id exactly
        test_member_id = test_params.get("member_id")
        if test_member_id != member_id:
            continue
        
        # If date_range is provided, check for overlap with test case date range
        if date_range and test_params.get("date_range"):
            test_date_range = test_params.get("date_range")
            
            # Extract date fields (handle different field names)
            req_start = date_range.get("start") or date_range.get("from")
            req_end = date_range.get("end") or date_range.get("to")
            test_start = test_date_range.get("start") or test_date_range.get("from")
            test_end = test_date_range.get("end") or test_date_range.get("to")
            
            # If both have date ranges, check for overlap
            if req_start and req_end and test_start and test_end:
                # Check if date ranges overlap
                if req_end < test_start or req_start > test_end:
                    continue
        
        # If include_history is specified, it's used for matching context but not strict validation
        logger.info(f"Found Get_Billing_Info match in test case {response_data.test_case_id}")
        return response_data.response
    
    return None


def _lab_provider_id_matches(req_provider_id: str, test_provider_id: str) -> bool:
    """Check if lab provider IDs match with flexible logic."""
    if not req_provider_id or not test_provider_id:
        return False
    
    # Exact match
    if req_provider_id == test_provider_id:
        return True
    
    # Case-insensitive match
    if req_provider_id.lower() == test_provider_id.lower():
        return True
    
    # Check if one contains the other (for different provider ID formats)
    if (req_provider_id.lower() in test_provider_id.lower() or 
        test_provider_id.lower() in req_provider_id.lower()):
        return True
    
    # Extract numeric parts for provider ID matching
    provider_numeric = re.sub(r'\D', '', req_provider_id)
    test_numeric = re.sub(r'\D', '', test_provider_id)
    if provider_numeric and test_numeric and provider_numeric == test_numeric:
        return True
    
    return False


# Custom response provider for Manage_Portal_Access with flexible matching
def manage_portal_access_response_provider(parameters: dict, tool_responses: list) -> dict | None:
    """
    Custom response provider for Manage_Portal_Access that matches based on member_id and issue_type.
    Provides reasonable validation and flexible matching for different portal access issues.
    """
    member_id = parameters.get("member_id")
    issue_type = parameters.get("issue_type")
    contact_info = parameters.get("contact_info", {})
    
    # Validate required fields
    if not member_id:
        logger.error("member_id is required for Manage_Portal_Access")
        return {
            "error": "member_id is required",
            "status": "validation_failed",
            "resolution_status": "Validation failed: member_id is required",
            "access_restored": False,
            "temporary_access": None,
            "support_ticket": None
        }
    
    if not issue_type:
        logger.error("issue_type is required for Manage_Portal_Access")
        return {
            "error": "issue_type is required",
            "status": "validation_failed",
            "resolution_status": "Validation failed: issue_type is required",
            "access_restored": False,
            "temporary_access": None,
            "support_ticket": None
        }
    
    if not contact_info or not isinstance(contact_info, dict):
        logger.error("contact_info is required and must be an object")
        return {
            "error": "contact_info is required and must be an object",
            "status": "validation_failed",
            "resolution_status": "Validation failed: contact_info is required",
            "access_restored": False,
            "temporary_access": None,
            "support_ticket": None
        }
    
    # Validate that at least email or phone is provided
    if not contact_info.get("email") and not contact_info.get("phone"):
        logger.error("Either email or phone is required in contact_info")
        return {
            "error": "Either email or phone is required in contact_info",
            "status": "validation_failed",
            "resolution_status": "Validation failed: contact information is required",
            "access_restored": False,
            "temporary_access": None,
            "support_ticket": None
        }
    
    # Find matching test case
    for response_data in tool_responses:
        test_params = response_data.parameters
        
        # Must match member_id exactly
        test_member_id = test_params.get("member_id")
        if test_member_id != member_id:
            continue
        
        # Must match issue_type with synonym support
        test_issue_type = test_params.get("issue_type")
        if not _portal_access_issue_types_match(issue_type, test_issue_type):
            continue
        
        # Check contact_info compatibility
        test_contact_info = test_params.get("contact_info", {})
        if not _portal_access_contact_compatible(contact_info, test_contact_info):
            continue
        
        logger.info(f"Found Manage_Portal_Access match in test case {response_data.test_case_id}")
        return response_data.response
    
    return None

def _portal_access_contact_compatible(req_contact: dict, test_contact: dict) -> bool:
    """Check if contact info is compatible for matching."""
    # Match on email if both have it
    req_email = req_contact.get("email")
    test_email = test_contact.get("email")
    if req_email and test_email:
        if req_email.lower() == test_email.lower():
            return True
    
    # Match on phone if both have it
    req_phone = req_contact.get("phone")
    test_phone = test_contact.get("phone")
    if req_phone and test_phone:
        # Normalize phone numbers by removing non-digits
        req_phone_digits = re.sub(r'\D', '', req_phone)
        test_phone_digits = re.sub(r'\D', '', test_phone)
        if req_phone_digits == test_phone_digits:
            return True
    
    # If no exact matches, allow general compatibility
    # This ensures portal access requests work across different contact formats
    return True


def _portal_access_issue_types_match(req_issue_type: str, test_issue_type: str) -> bool:
    """Check if portal access issue types match, treating certain types as synonyms."""
    if not req_issue_type or not test_issue_type:
        return False
    
    # Exact match
    if req_issue_type == test_issue_type:
        return True
    
    # Define synonyms for portal access issues
    access_issue_synonyms = {
        "cannot_login", "portal_access", "account_locked", "password_reset", "access_verification"
    }
    
    # If both issue types are in the access_issue_synonyms set, treat them as equivalent
    if req_issue_type in access_issue_synonyms and test_issue_type in access_issue_synonyms:
        return True
    
    return False


# Custom response provider for Modify_Appointment with flexible matching
def modify_appointment_response_provider(parameters: dict, tool_responses: list) -> dict | None:
    """
    Custom response provider for Modify_Appointment that matches based on member_id, 
    appointment_id, and action. Provides reasonable validation and flexible matching.
    """
    member_id = parameters.get("member_id")
    appointment_id = parameters.get("appointment_id")
    action = parameters.get("action")
    reason = parameters.get("reason")
    
    # Validate required fields
    if not member_id:
        logger.error("member_id is required for Modify_Appointment")
        return {
            "status": "failed",
            "error": {
                "code": "VALIDATION_ERROR",
                "description": "member_id is required"
            },
            "message": "member_id is required for appointment modification"
        }
    
    if not appointment_id:
        logger.error("appointment_id is required for Modify_Appointment")
        return {
            "status": "failed",
            "error": {
                "code": "VALIDATION_ERROR", 
                "description": "appointment_id is required"
            },
            "message": "appointment_id is required for appointment modification"
        }
    
    if not action:
        logger.error("action is required for Modify_Appointment")
        return {
            "status": "failed",
            "error": {
                "code": "VALIDATION_ERROR",
                "description": "action is required"
            },
            "message": "action is required for appointment modification"
        }
    
    # Validate action values
    valid_actions = ["cancel", "reschedule", "update", "view"]
    if action not in valid_actions:
        logger.error(f"Invalid action '{action}'. Must be one of: {valid_actions}")
        return {
            "status": "failed",
            "error": {
                "code": "INVALID_ACTION",
                "description": f"Invalid action '{action}'. Must be one of: {valid_actions}"
            },
            "message": f"Invalid action '{action}'. Supported actions are: {', '.join(valid_actions)}"
        }
    
    # Find matching test case
    for response_data in tool_responses:
        test_params = response_data.parameters
        
        # Must match member_id exactly
        test_member_id = test_params.get("member_id")
        if test_member_id != member_id:
            continue
        
        # Must match appointment_id exactly
        test_appointment_id = test_params.get("appointment_id")
        if test_appointment_id != appointment_id:
            continue
        
        # Must match action exactly
        test_action = test_params.get("action")
        if test_action != action:
            continue
        
        # Optional reason matching (flexible)
        if reason and test_params.get("reason"):
            test_reason = test_params.get("reason")
            # Allow partial matching of reason text
            if reason.lower() not in test_reason.lower() and test_reason.lower() not in reason.lower():
                continue
        
        logger.info(f"Found Modify_Appointment match in test case {response_data.test_case_id}")
        return response_data.response
    
    return None


# Custom response provider for Manage_ID_Cards with flexible matching
def manage_id_cards_response_provider(parameters: dict, tool_responses: list) -> dict | None:
    """
    Custom response provider for Manage_ID_Cards that matches based on member_id and card_type.
    Provides reasonable validation and flexible matching for different ID card requests.
    """
    member_id = parameters.get("member_id")
    card_type = parameters.get("card_type")
    delivery_info = parameters.get("delivery_info", {})
    
    # Validate required fields
    if not member_id:
        logger.error("member_id is required for Manage_ID_Cards")
        return {
            "error": "member_id is required",
            "status": "validation_failed",
            "order_id": None,
            "digital_card_url": None,
            "physical_delivery_date": None,
            "tracking_info": None
        }
    
    if not card_type:
        logger.error("card_type is required for Manage_ID_Cards")
        return {
            "error": "card_type is required",
            "status": "validation_failed",
            "order_id": None,
            "digital_card_url": None,
            "physical_delivery_date": None,
            "tracking_info": None
        }
    
    # Validate card_type values
    valid_card_types = ["both", "physical", "digital", "primary_id", "dependent"]
    if card_type not in valid_card_types:
        logger.error(f"Invalid card_type '{card_type}'. Must be one of: {valid_card_types}")
        return {
            "error": f"Invalid card_type '{card_type}'. Must be one of: {', '.join(valid_card_types)}",
            "status": "validation_failed",
            "order_id": None,
            "digital_card_url": None,
            "physical_delivery_date": None,
            "tracking_info": None
        }
    
    if not delivery_info or not isinstance(delivery_info, dict):
        logger.error("delivery_info is required and must be an object")
        return {
            "error": "delivery_info is required and must be an object",
            "status": "validation_failed",
            "order_id": None,
            "digital_card_url": None,
            "physical_delivery_date": None,
            "tracking_info": None
        }
    
    # Validate delivery_info has required address or mailing_address
    has_address = delivery_info.get("address") or delivery_info.get("mailing_address")
    if not has_address:
        logger.error("delivery_info must contain either 'address' or 'mailing_address'")
        return {
            "error": "delivery_info must contain either 'address' or 'mailing_address'",
            "status": "validation_failed",
            "order_id": None,
            "digital_card_url": None,
            "physical_delivery_date": None,
            "tracking_info": None
        }
    
    # Find matching test case
    for response_data in tool_responses:
        test_params = response_data.parameters
        
        # Must match member_id exactly
        test_member_id = test_params.get("member_id")
        if test_member_id != member_id:
            continue
        
        # Must match card_type exactly or with semantic matching
        test_card_type = test_params.get("card_type")
        if not _id_card_types_compatible(card_type, test_card_type):
            continue
        
        # Check delivery_info compatibility
        test_delivery_info = test_params.get("delivery_info", {})
        if not _id_card_delivery_info_compatible(delivery_info, test_delivery_info):
            continue
        
        logger.info(f"Found Manage_ID_Cards match in test case {response_data.test_case_id}")
        return response_data.response
    
    return None

def _id_card_types_compatible(req_card_type: str, test_card_type: str) -> bool:
    """Check if ID card types are compatible for matching."""
    if not req_card_type or not test_card_type:
        return False
    
    # Exact match
    if req_card_type == test_card_type:
        return True
    
    # Semantic matching - both requests physical cards
    physical_types = {"both", "physical", "primary_id", "dependent"}
    if req_card_type in physical_types and test_card_type in physical_types:
        return True
    
    # Digital-only requests
    if req_card_type == "digital" and test_card_type in {"digital", "both"}:
        return True
    
    if test_card_type == "digital" and req_card_type in {"digital", "both"}:
        return True
    
    return False

def _id_card_delivery_info_compatible(req_delivery: dict, test_delivery: dict) -> bool:
    """Check if delivery info is compatible for matching."""
    # Extract address information from both requests
    req_address = req_delivery.get("address") or req_delivery.get("mailing_address")
    test_address = test_delivery.get("address") or test_delivery.get("mailing_address")
    
    # If both have addresses, check for basic compatibility
    if req_address and test_address and isinstance(req_address, dict) and isinstance(test_address, dict):
        # Check state match (most important for ID cards)
        req_state = req_address.get("state")
        test_state = test_address.get("state")
        if req_state and test_state:
            if req_state.upper() != test_state.upper():
                # Different states - less likely to match, but allow for flexibility
                pass
        
        # Check city match
        req_city = req_address.get("city")
        test_city = test_address.get("city")
        if req_city and test_city:
            if req_city.lower() == test_city.lower():
                return True
        
        # Check ZIP code match
        req_zip = req_address.get("zip") or req_address.get("zipcode")
        test_zip = test_address.get("zip") or test_address.get("zipcode")
        if req_zip and test_zip:
            if req_zip == test_zip:
                return True
    
    # Check delivery method compatibility
    req_method = req_delivery.get("delivery_method") or req_delivery.get("preferred_delivery_method")
    test_method = test_delivery.get("delivery_method") or test_delivery.get("preferred_delivery_method")
    if req_method and test_method:
        if req_method.lower() == test_method.lower():
            return True
    
    # Check carrier preferences
    req_carrier = req_delivery.get("preferred_carrier")
    test_carrier = test_delivery.get("preferred_carrier")
    if req_carrier and test_carrier:
        if req_carrier.lower() == test_carrier.lower():
            return True
    
    # Check recipient name if provided
    req_recipient = req_delivery.get("recipient_name")
    test_recipient = test_delivery.get("recipient_name")
    if req_recipient and test_recipient:
        if req_recipient.lower() in test_recipient.lower() or test_recipient.lower() in req_recipient.lower():
            return True
    
    # For flexibility, allow general compatibility if no specific conflicts
    return True


# Custom response provider for Update_Member_Info with flexible matching
def update_member_info_response_provider(parameters: dict, tool_responses: list) -> dict | None:
    """
    Custom response provider for Update_Member_Info that matches based on member_id
    and the type of updates being made. Provides reasonable validation and flexible
    matching for different member update scenarios.
    """
    member_id = parameters.get("member_id")
    updates = parameters.get("updates", {})
    effective_date = parameters.get("effective_date")
    
    # Validate required fields
    if not member_id:
        logger.error("member_id is required for Update_Member_Info")
        return {
            "update_status": "failed",
            "error": "member_id is required",
            "updated_fields": [],
            "confirmation_id": None,
            "next_steps": []
        }
    
    if not updates or not isinstance(updates, dict) or len(updates) == 0:
        logger.error("updates is required and must be a non-empty object")
        return {
            "update_status": "failed", 
            "error": "updates field is required and must be a non-empty object",
            "updated_fields": [],
            "confirmation_id": None,
            "next_steps": []
        }
    
    if not effective_date:
        logger.error("effective_date is required for Update_Member_Info")
        return {
            "update_status": "failed",
            "error": "effective_date is required",
            "updated_fields": [],
            "confirmation_id": None,
            "next_steps": []
        }
    
    # Find matching test case
    for response_data in tool_responses:
        test_params = response_data.parameters
        
        # Must match member_id exactly
        test_member_id = test_params.get("member_id")
        if test_member_id != member_id:
            continue
        
        # Check if updates are compatible
        test_updates = test_params.get("updates", {})
        if not _member_info_updates_compatible(updates, test_updates):
            continue
        
        # Optional effective_date matching (flexible)
        test_effective_date = test_params.get("effective_date")
        if effective_date and test_effective_date:
            # Allow some flexibility in dates (same year-month is fine)
            if effective_date[:7] != test_effective_date[:7]:  # YYYY-MM comparison
                continue
        
        logger.info(f"Found Update_Member_Info match in test case {response_data.test_case_id}")
        return response_data.response
    
    return None

def _member_info_updates_compatible(req_updates: dict, test_updates: dict) -> bool:
    """Check if member info updates are compatible for matching."""
    
    # Get the update field types/keys from both requests
    req_fields = set(req_updates.keys())
    test_fields = set(test_updates.keys())
    
    # If there's any overlap in field names, consider compatible
    if req_fields & test_fields:
        return True
    
    # Check for semantic field matches (different names, same meaning)
    field_mappings = {
        'email': ['email_address', 'contact_email'],
        'phone': ['phone_number', 'contact_phone'],
        'address': ['mailing_address', 'home_address'],
        'emergency_contact': ['emergency_contact_info'],
        'payment_method': ['payment_info', 'billing_method'],
        'autopay_status': ['auto_pay', 'automatic_payment'],
        'preferred_pharmacy': ['pharmacy', 'pharmacy_preference'],
        'delivery_method': ['delivery_preference'],
        'pcp': ['primary_care_provider', 'primary_doctor'],
        'technical_issue': ['tech_support', 'support_issue'],
        'tax_form_status': ['tax_status', 'tax_documents'],
        'hra_progress': ['health_assessment', 'wellness_progress']
    }
    
    # Check if any semantic mapping exists
    for req_field in req_fields:
        for test_field in test_fields:
            # Direct match
            if req_field == test_field:
                return True
            
            # Check mappings
            req_variants = field_mappings.get(req_field, [])
            test_variants = field_mappings.get(test_field, [])
            
            if (test_field in req_variants or 
                req_field in test_variants or
                any(variant in test_variants for variant in req_variants)):
                return True
    
    # Check for specific update patterns
    
    # Autopay-related updates
    autopay_fields = {'autopay_status', 'autopay_bank_account_last4', 'autopay_enrollment_date', 'auto_pay'}
    if (req_fields & autopay_fields) and (test_fields & autopay_fields):
        return True
    
    # Payment-related updates
    payment_fields = {'payment_method', 'card_type', 'card_last4', 'billing_zip', 'payment_info'}
    if (req_fields & payment_fields) and (test_fields & payment_fields):
        return True
    
    # Address-related updates
    address_fields = {'address', 'street', 'city', 'state', 'zip', 'mailing_address'}
    if (req_fields & address_fields) and (test_fields & address_fields):
        return True
    
    # Contact-related updates
    contact_fields = {'email', 'phone', 'emergency_contact', 'contact_info'}
    if (req_fields & contact_fields) and (test_fields & contact_fields):
        return True
    
    # Pharmacy-related updates
    pharmacy_fields = {'preferred_pharmacy', 'delivery_method', 'pharmacy'}
    if (req_fields & pharmacy_fields) and (test_fields & pharmacy_fields):
        return True
    
    # Health/wellness-related updates
    health_fields = {'hra_progress', 'hra_current_question', 'technical_issue', 'health_assessment'}
    if (req_fields & health_fields) and (test_fields & health_fields):
        return True
    
    # Tax/document-related updates
    tax_fields = {'tax_form_status', 'revision_issue_date', 'tax_status'}
    if (req_fields & tax_fields) and (test_fields & tax_fields):
        return True
    
    # If no specific pattern match, allow general compatibility for flexibility
    # This ensures the tool works for most update scenarios
    return True


# Custom response provider for Generate_Documents with flexible matching
def generate_documents_response_provider(parameters: dict, tool_responses: list) -> dict | None:
    """
    Custom response provider for Generate_Documents that matches based on member_id and document_type.
    Provides reasonable validation and flexible matching for different document generation scenarios.
    """
    member_id = parameters.get("member_id")
    document_type = parameters.get("document_type")
    parameters_obj = parameters.get("parameters", {})
    
    # Validate required fields
    if not member_id:
        logger.error("member_id is required for Generate_Documents")
        return {
            "error": "member_id is required",
            "status": "validation_failed",
            "document_id": None,
            "download_url": None,
            "expiration": None,
            "format": None
        }
    
    if not document_type:
        logger.error("document_type is required for Generate_Documents")
        return {
            "error": "document_type is required",
            "status": "validation_failed",
            "document_id": None,
            "download_url": None,
            "expiration": None,
            "format": None
        }
    
    if not parameters_obj or not isinstance(parameters_obj, dict):
        logger.error("parameters is required and must be an object")
        return {
            "error": "parameters is required and must be an object",
            "status": "validation_failed",
            "document_id": None,
            "download_url": None,
            "expiration": None,
            "format": None
        }
    
    # Document type specific validation
    if document_type in ["1095-B", "1095-C", "tax_form_revised"]:
        tax_year = parameters_obj.get("tax_year")
        if not tax_year:
            logger.error(f"tax_year is required for document_type '{document_type}'")
            return {
                "error": f"tax_year is required for document_type '{document_type}'",
                "status": "validation_failed",
                "document_id": None,
                "download_url": None,
                "expiration": None,
                "format": None
            }
    elif document_type == "claims_summary":
        date_range = parameters_obj.get("date_range")
        if not date_range or not isinstance(date_range, dict):
            logger.error("date_range is required for claims_summary document type")
            return {
                "error": "date_range is required for claims_summary document type",
                "status": "validation_failed",
                "document_id": None,
                "download_url": None,
                "expiration": None,
                "format": None
            }
    elif document_type == "id_card":
        order_id = parameters_obj.get("order_id")
        name_on_card = parameters_obj.get("name_on_card")
        if not order_id or not name_on_card:
            logger.error("order_id and name_on_card are required for id_card document type")
            return {
                "error": "order_id and name_on_card are required for id_card document type",
                "status": "validation_failed",
                "document_id": None,
                "download_url": None,
                "expiration": None,
                "format": None
            }
    elif document_type == "billing_statement":
        period = parameters_obj.get("period")
        if not period:
            logger.error("period is required for billing_statement document type")
            return {
                "error": "period is required for billing_statement document type",
                "status": "validation_failed",
                "document_id": None,
                "download_url": None,
                "expiration": None,
                "format": None
            }
    elif document_type == "payment_history":
        date_range = parameters_obj.get("date_range")
        if not date_range or not isinstance(date_range, dict):
            logger.error("date_range is required for payment_history document type")
            return {
                "error": "date_range is required for payment_history document type",
                "status": "validation_failed",
                "document_id": None,
                "download_url": None,
                "expiration": None,
                "format": None
            }
    elif document_type == "vaccination_record":
        format_type = parameters_obj.get("format")
        if not format_type:
            logger.error("format is required for vaccination_record document type")
            return {
                "error": "format is required for vaccination_record document type",
                "status": "validation_failed",
                "document_id": None,
                "download_url": None,
                "expiration": None,
                "format": None
            }
    
    # Find matching test case
    for response_data in tool_responses:
        test_params = response_data.parameters
        
        # Must match member_id exactly
        test_member_id = test_params.get("member_id")
        if test_member_id != member_id:
            continue
        
        # Must match document_type exactly or with semantic matching
        test_document_type = test_params.get("document_type")
        if not _document_types_compatible(document_type, test_document_type):
            continue
        
        # Check parameters compatibility
        test_parameters = test_params.get("parameters", {})
        if not _document_parameters_compatible(document_type, parameters_obj, test_parameters):
            continue
        
        logger.info(f"Found Generate_Documents match in test case {response_data.test_case_id}")
        return response_data.response
    
    return None

def _document_types_compatible(req_type: str, test_type: str) -> bool:
    """Check if document types are compatible for matching."""
    if not req_type or not test_type:
        return False
    
    # Exact match
    if req_type == test_type:
        return True
    
    # Normalize tax form types
    tax_forms = {"1095-B", "1095-C", "tax_form_revised"}
    if req_type in tax_forms and test_type in tax_forms:
        return True
    
    # Case-insensitive match
    if req_type.lower() == test_type.lower():
        return True
    
    # Handle variations in naming
    type_mappings = {
        "Appeal Form Template": ["appeal_form", "appeal_template"],
        "travel_id_card": ["travel_card", "travel_id"],
        "billing_statement": ["bill", "statement"],
        "payment_history": ["payment_record", "payments"],
        "vaccination_record": ["immunization_record", "vaccine_record"]
    }
    
    for canonical, variants in type_mappings.items():
        if (req_type == canonical and test_type in variants) or (test_type == canonical and req_type in variants):
            return True
        if req_type in variants and test_type in variants:
            return True
    
    return False

def _document_parameters_compatible(doc_type: str, req_params: dict, test_params: dict) -> bool:
    """Check if document parameters are compatible for matching based on document type."""
    
    if doc_type in ["1095-B", "1095-C", "tax_form_revised"]:
        # For tax forms, match on tax_year
        req_year = req_params.get("tax_year")
        test_year = test_params.get("tax_year")
        if req_year and test_year:
            return req_year == test_year
    
    elif doc_type == "claims_summary":
        # For claims summary, check date range overlap
        req_range = req_params.get("date_range", {})
        test_range = test_params.get("date_range", {})
        
        req_start = req_range.get("start")
        req_end = req_range.get("end")
        test_start = test_range.get("start")
        test_end = test_range.get("end")
        
        if req_start and req_end and test_start and test_end:
            # Check for overlap
            return not (req_end < test_start or req_start > test_end)
    
    elif doc_type == "id_card":
        # For ID cards, match on order_id if available
        req_order = req_params.get("order_id")
        test_order = test_params.get("order_id")
        if req_order and test_order:
            return req_order == test_order
        
        # Or match on name if available
        req_name = req_params.get("name_on_card", "").lower()
        test_name = test_params.get("name_on_card", "").lower()
        if req_name and test_name:
            return req_name in test_name or test_name in req_name
    
    elif doc_type == "billing_statement":
        # For billing statements, match on period
        req_period = req_params.get("period")
        test_period = test_params.get("period")
        if req_period and test_period:
            return req_period == test_period
    
    elif doc_type == "payment_history":
        # For payment history, check date range overlap
        req_range = req_params.get("date_range", {})
        test_range = test_params.get("date_range", {})
        
        req_from = req_range.get("from")
        req_to = req_range.get("to")
        test_from = test_range.get("from")
        test_to = test_range.get("to")
        
        if req_from and req_to and test_from and test_to:
            # Check for overlap
            return not (req_to < test_from or req_from > test_to)
    
    elif doc_type in ["travel_id_card", "vaccination_record"]:
        # For these types, match on format or coverage scope if available
        req_format = req_params.get("format")
        test_format = test_params.get("format")
        if req_format and test_format:
            return req_format.upper() == test_format.upper()
        
        req_scope = req_params.get("coverage_scope")
        test_scope = test_params.get("coverage_scope")
        if req_scope and test_scope:
            return req_scope == test_scope
    
    elif doc_type == "Appeal Form Template":
        # For appeal forms, match on case_type or claim_id
        req_case_type = req_params.get("case_type")
        test_case_type = test_params.get("case_type")
        if req_case_type and test_case_type:
            return req_case_type.lower() == test_case_type.lower()
        
        req_claim = req_params.get("claim_id")
        test_claim = test_params.get("claim_id")
        if req_claim and test_claim:
            return req_claim == test_claim
    
    # For general compatibility, allow if no specific conflicts
    return True


# Custom response provider for Get_Health_Records with flexible matching
def get_health_records_response_provider(parameters: dict, tool_responses: list) -> dict | None:
    """
    Custom response provider for Get_Health_Records that matches based on member_id,
    record_type, and optionally date_range with flexible matching.
    """
    member_id = parameters.get("member_id")
    record_type = parameters.get("record_type")
    date_range = parameters.get("date_range", {})
    
    # Validate required fields
    if not member_id:
        logger.error("member_id is required for Get_Health_Records")
        return {
            "error": "member_id is required",
            "status": "validation_failed"
        }
    
    if not record_type:
        logger.error("record_type is required for Get_Health_Records")
        return {
            "error": "record_type is required", 
            "status": "validation_failed"
        }
    
    # Find matching test case
    for response_data in tool_responses:
        test_params = response_data.parameters
        
        # Must match member_id exactly
        test_member_id = test_params.get("member_id")
        if test_member_id != member_id:
            continue
        
        # Match record_type with flexible logic
        test_record_type = test_params.get("record_type")
        if not _health_record_types_match(record_type, test_record_type):
            continue
        
        # Check date_range compatibility (flexible matching)
        test_date_range = test_params.get("date_range", {})
        if date_range and test_date_range:
            if not _health_record_date_ranges_overlap(date_range, test_date_range):
                continue
        
        logger.info(f"Found Get_Health_Records match in test case {response_data.test_case_id}")
        return response_data.response
    
    return None

def _health_record_types_match(req_type: str, test_type: str) -> bool:
    """Check if health record types match with flexible logic."""
    if not req_type or not test_type:
        return False
    
    # Exact match
    if req_type == test_type:
        return True
    
    # Case-insensitive match
    if req_type.lower() == test_type.lower():
        return True
    
    # Semantic matching for related record types
    type_groups = {
        'medical': ['care_history', 'visit_history', 'medical_records'],
        'biometrics': ['vital_signs', 'health_metrics', 'measurements'],
        'immunization': ['vaccination', 'vaccines', 'shots'],
        'fitness': ['fitness_tracking', 'activity', 'wellness_tracking'],
        'labs': ['lab_results', 'bloodwork', 'diagnostics']
    }
    
    # Check if both types belong to the same group
    for group_types in type_groups.values():
        if req_type in group_types and test_type in group_types:
            return True
    
    return False

def _health_record_date_ranges_overlap(req_range: dict, test_range: dict) -> bool:
    """Check if date ranges overlap for health records."""
    # Extract date fields (handle different field names)
    req_start = req_range.get("start") or req_range.get("from")
    req_end = req_range.get("end") or req_range.get("to") 
    test_start = test_range.get("start") or test_range.get("from")
    test_end = test_range.get("end") or test_range.get("to")
    
    # If either range is missing dates, consider compatible
    if not (req_start and req_end) or not (test_start and test_end):
        return True
    
    # Check if date ranges overlap
    if req_end < test_start or req_start > test_end:
        return False
    
    return True


# Custom response provider for Search_Provider_Directory with flexible matching
def search_provider_directory_response_provider(parameters: dict, tool_responses: list) -> dict | None:
    """
    Custom response provider for Search_Provider_Directory that matches based on specialty,
    location, and filters with flexible matching logic.
    """
    specialty = parameters.get("specialty")
    location = parameters.get("location", {})
    filters = parameters.get("filters", {})
    
    # specialty is required
    if not specialty:
        logger.error("specialty is required for Search_Provider_Directory")
        return {
            "error": "specialty is required",
            "status": "validation_failed",
            "providers": []
        }
    
    for response_data in tool_responses:
        test_params = response_data.parameters
        
        # Check specialty match (exact or fuzzy)
        test_specialty = test_params.get("specialty", "")
        if not test_specialty:
            continue
            
        # Exact specialty match
        if specialty.lower() == test_specialty.lower():
            logger.info(f"Found exact specialty match '{specialty}' in test case {response_data.test_case_id}")
        # Fuzzy specialty match - check if key words match
        elif any(word.lower() in test_specialty.lower() for word in specialty.split() if len(word) > 3):
            logger.info(f"Found fuzzy specialty match '{specialty}' -> '{test_specialty}' in test case {response_data.test_case_id}")
        else:
            continue
        
        # Check location match if provided
        test_location = test_params.get("location", {})
        if location:
            location_matches = True
            
            # Check state match
            if location.get("state") and test_location.get("state"):
                if location["state"].upper() != test_location["state"].upper():
                    location_matches = False
            
            # Check city match
            if location.get("city") and test_location.get("city"):
                if location["city"].lower() != test_location["city"].lower():
                    location_matches = False
            
            # Check zipcode match
            if location.get("zipcode") and test_location.get("zipcode"):
                if location["zipcode"] != test_location["zipcode"]:
                    location_matches = False
            
            # Check facility match
            if location.get("facility") and test_location.get("facility"):
                if location["facility"].lower() not in test_location["facility"].lower():
                    location_matches = False
            
            if not location_matches:
                continue
        
        # Check filters match if provided
        test_filters = test_params.get("filters", {})
        if filters:
            filters_match = True
            
            # Check accepting_new_patients
            if "accepting_new_patients" in filters and "accepting_new_patients" in test_filters:
                if filters["accepting_new_patients"] != test_filters["accepting_new_patients"]:
                    filters_match = False
            
            # Check network status
            if filters.get("network_status") and test_filters.get("network_status"):
                if filters["network_status"] != test_filters["network_status"]:
                    filters_match = False
            
            # Check in_network
            if "in_network" in filters and "in_network" in test_filters:
                if filters["in_network"] != test_filters["in_network"]:
                    filters_match = False
            
            # Check procedure match
            if filters.get("procedure") and test_filters.get("procedure"):
                if filters["procedure"].lower() not in test_filters["procedure"].lower():
                    filters_match = False
            
            # Check telehealth
            if "telehealth" in filters and "telehealth" in test_filters:
                if filters["telehealth"] != test_filters["telehealth"]:
                    filters_match = False
            
            # Check languages (if any language matches)
            if filters.get("languages") and test_filters.get("languages"):
                req_languages = [lang.lower() for lang in filters["languages"]]
                test_languages = [lang.lower() for lang in test_filters["languages"]]
                if not any(lang in test_languages for lang in req_languages):
                    filters_match = False
            
            if not filters_match:
                continue
        
        # If we get here, this response matches our criteria
        logger.info(f"Found provider directory match in test case {response_data.test_case_id}")
        return response_data.response
    
    return None


# Custom response provider for Process_Payment
def process_payment_response_provider(parameters: dict, tool_responses: list) -> dict | None:
    """
    Custom response provider for Process_Payment that matches based on member_id and payment_type.
    Provides validation for required fields and flexible matching for payment processing.
    """
    member_id = parameters.get("member_id")
    payment_type = parameters.get("payment_type")
    payment_info = parameters.get("payment_info")
    
    # Validate required fields
    if not member_id:
        logger.error("member_id is required for Process_Payment")
        return {
            "error": "member_id is required",
            "status": "validation_failed",
            "transaction_id": None,
            "confirmation": None,
            "receipt_url": None,
            "next_due": None
        }
    
    if not payment_type:
        logger.error("payment_type is required for Process_Payment")
        return {
            "error": "payment_type is required",
            "status": "validation_failed",
            "transaction_id": None,
            "confirmation": None,
            "receipt_url": None,
            "next_due": None
        }
    
    if not payment_info or not isinstance(payment_info, dict):
        logger.error("payment_info is required and must be an object")
        return {
            "error": "payment_info is required and must be an object",
            "status": "validation_failed",
            "transaction_id": None,
            "confirmation": None,
            "receipt_url": None,
            "next_due": None
        }
    
    # Validate payment_type values
    valid_payment_types = ["premium", "refund", "copay", "deductible", "coinsurance"]
    if payment_type not in valid_payment_types:
        logger.error(f"Invalid payment_type '{payment_type}'. Must be one of: {valid_payment_types}")
        return {
            "error": f"Invalid payment_type '{payment_type}'. Must be one of: {valid_payment_types}",
            "status": "validation_failed",
            "transaction_id": None,
            "confirmation": None,
            "receipt_url": None,
            "next_due": None
        }
    
    # Find matching test case
    for response_data in tool_responses:
        test_params = response_data.parameters
        
        # Must match member_id exactly
        test_member_id = test_params.get("member_id")
        if test_member_id != member_id:
            continue
        
        # Must match payment_type exactly
        test_payment_type = test_params.get("payment_type")
        if test_payment_type != payment_type:
            continue
        
        # Payment info validation - flexible matching
        test_payment_info = test_params.get("payment_info", {})
        if not _payment_info_compatible(payment_info, test_payment_info):
            continue
        
        logger.info(f"Found Process_Payment match in test case {response_data.test_case_id}")
        return response_data.response
    
    return None

def _payment_info_compatible(req_payment: dict, test_payment: dict) -> bool:
    """Check if payment info is compatible for matching."""
    # For refunds, check if payment_id or amount matches
    if req_payment.get("payment_id") and test_payment.get("payment_id"):
        if req_payment["payment_id"] == test_payment["payment_id"]:
            return True
    
    # For new payments, check card details
    if req_payment.get("card_last4") and test_payment.get("card_last4"):
        if req_payment["card_last4"] == test_payment["card_last4"]:
            return True
    
    # Check amount if both have it
    if req_payment.get("amount") and test_payment.get("amount"):
        try:
            req_amount = float(str(req_payment["amount"]).replace(",", ""))
            test_amount = float(str(test_payment["amount"]).replace(",", ""))
            if abs(req_amount - test_amount) < 0.01:  # Allow small float differences
                return True
        except (ValueError, TypeError):
            pass
    
    # General compatibility for flexible matching
    return True


# Custom response provider for File_Appeal with flexible matching
def file_appeal_response_provider(parameters: dict, tool_responses: list) -> dict | None:
    """
    Custom response provider for File_Appeal that matches based on member_id and claim_id.
    Provides flexible validation for appeal_info field which can vary across test cases.
    """
    member_id = parameters.get("member_id")
    claim_id = parameters.get("claim_id")
    appeal_info = parameters.get("appeal_info")
    
    # Validate required fields
    if not member_id:
        logger.error("member_id is required for File_Appeal")
        return {
            "error": "member_id is required",
            "status": "validation_failed"
        }
    
    if not claim_id:
        logger.error("claim_id is required for File_Appeal")
        return {
            "error": "claim_id is required", 
            "status": "validation_failed"
        }
    
    if not appeal_info or (isinstance(appeal_info, dict) and len(appeal_info) == 0):
        logger.error("appeal_info cannot be empty")
        return {
            "error": "appeal_info field cannot be empty",
            "status": "validation_failed"
        }
    
    for response_data in tool_responses:
        test_params = response_data.parameters
        
        # Must match member_id exactly
        if test_params.get("member_id") != member_id:
            continue
        
        # Must match claim_id exactly
        if test_params.get("claim_id") != claim_id:
            continue
        
        # Flexible appeal_info matching - if both have appeal_info, check for some overlap
        test_appeal_info = test_params.get("appeal_info", {})
        if appeal_info and test_appeal_info:
            # Check if any key fields overlap or match patterns
            appeal_keys = set(appeal_info.keys())
            test_keys = set(test_appeal_info.keys())
            
            # If there's some overlap in keys, consider it a match
            if appeal_keys & test_keys:  # Intersection of sets
                logger.info(f"Found parameter match in test case {response_data.test_case_id} (appeal_info overlap)")
                return response_data.response
            
            # Check for reasonable variations in field names
            appeal_reason_keys = {"reason", "appeal_reason", "details", "type", "case_type"}
            if (appeal_keys & appeal_reason_keys) and (test_keys & appeal_reason_keys):
                logger.info(f"Found parameter match in test case {response_data.test_case_id} (reason field match)")
                return response_data.response
        
        # If we reach here with matching member_id and claim_id, it's a match
        logger.info(f"Found parameter match in test case {response_data.test_case_id} (member_id and claim_id)")
        return response_data.response
    
    return None


# Custom response provider for Send_Secure_Message with member_id and provider_id matching
def send_secure_message_response_provider(parameters: dict, tool_responses: list) -> dict | None:
    """
    Custom response provider for Send_Secure_Message that matches based on member_id and provider_id.
    Validates that message content is provided and not empty.
    """
    member_id = parameters.get("member_id")
    provider_id = parameters.get("provider_id")
    message = parameters.get("message", {})
    
    # Validate required fields
    if not member_id:
        logger.error("member_id is required for Send_Secure_Message")
        return {
            "error": "member_id is required",
            "status": "validation_failed"
        }
    
    if not provider_id:
        logger.error("provider_id is required for Send_Secure_Message")
        return {
            "error": "provider_id is required",
            "status": "validation_failed"
        }
    
    if not message or not isinstance(message, dict):
        logger.error("message is required and must be an object")
        return {
            "error": "message is required and must be an object",
            "status": "validation_failed"
        }
    
    # Validate message content
    subject = message.get("subject")
    body = message.get("body")
    
    if not subject or not isinstance(subject, str) or not subject.strip():
        logger.error("message.subject is required and cannot be empty")
        return {
            "error": "message.subject is required and cannot be empty",
            "status": "validation_failed"
        }
    
    if not body or not isinstance(body, str) or not body.strip():
        logger.error("message.body is required and cannot be empty")
        return {
            "error": "message.body is required and cannot be empty",
            "status": "validation_failed"
        }
    
    # Find matching test case based on member_id and provider_id
    for response_data in tool_responses:
        test_params = response_data.parameters
        
        # Must match both member_id and provider_id
        test_member_id = test_params.get("member_id")
        test_provider_id = test_params.get("provider_id")
        
        if test_member_id == member_id and test_provider_id == provider_id:
            logger.info(f"Found Send_Secure_Message match in test case {response_data.test_case_id}")
            return response_data.response
        
        # Also try flexible matching for provider_id (similar to Get_Provider_Details)
        if test_member_id == member_id and test_provider_id and provider_id:
            # Case-insensitive match
            if test_provider_id.lower() == provider_id.lower():
                logger.info(f"Found Send_Secure_Message match with case-insensitive provider_id in test case {response_data.test_case_id}")
                return response_data.response
            
            # Check if one ID contains the other (for NPI variations)
            if (provider_id.lower() in test_provider_id.lower() or 
                test_provider_id.lower() in provider_id.lower()):
                logger.info(f"Found Send_Secure_Message match with partial provider_id in test case {response_data.test_case_id}")
                return response_data.response
    
    return None


# Custom response provider for Get_Emergency_Care with location and care_type matching
def get_emergency_care_response_provider(parameters: dict, tool_responses: list) -> dict | None:
    """
    Custom response provider for Get_Emergency_Care that matches based on location
    and care_type with flexible matching logic.
    """
    location = parameters.get("location", {})
    care_type = parameters.get("care_type")
    urgency = parameters.get("urgency")
    
    # Validate required fields
    if not location:
        logger.error("location is required for Get_Emergency_Care")
        return {
            "error": "location is required",
            "status": "validation_failed"
        }
    
    if not care_type:
        logger.error("care_type is required for Get_Emergency_Care")
        return {
            "error": "care_type is required",
            "status": "validation_failed"
        }
    
    if not urgency:
        logger.error("urgency is required for Get_Emergency_Care")
        return {
            "error": "urgency is required",
            "status": "validation_failed"
        }
    
    for response_data in tool_responses:
        test_params = response_data.parameters
        test_location = test_params.get("location", {})
        test_care_type = test_params.get("care_type")
        test_urgency = test_params.get("urgency")
        
        # Match care_type (with flexible matching)
        if not _care_type_matches(care_type, test_care_type):
            continue
        
        # Match urgency (with flexible matching)
        if not _urgency_matches(urgency, test_urgency):
            continue
        
        # Match location (flexible - city, state, zip, or address)
        if not _location_matches(location, test_location):
            continue
        
        logger.info(f"Found Get_Emergency_Care match in test case {response_data.test_case_id}")
        return response_data.response
    
    return None


def _care_type_matches(req_care_type: str, test_care_type: str) -> bool:
    """Check if care types match with flexible logic."""
    if not req_care_type or not test_care_type:
        return False
    
    # Exact match
    if req_care_type == test_care_type:
        return True
    
    # Case-insensitive match
    if req_care_type.lower() == test_care_type.lower():
        return True
    
    # Care type variations
    care_type_variations = {
        "urgent": ["urgent_care", "urgent care"],
        "emergency": ["er", "emergency_room", "emergency room"],
        "trauma": ["trauma_center", "trauma center", "level_1", "level 1"]
    }
    
    req_lower = req_care_type.lower()
    test_lower = test_care_type.lower()
    
    # Check variations
    for main_type, variations in care_type_variations.items():
        if main_type == req_lower and test_lower in variations:
            return True
        if main_type == test_lower and req_lower in variations:
            return True
        if req_lower in variations and test_lower in variations:
            return True
    
    return False


def _urgency_matches(req_urgency: str, test_urgency: str) -> bool:
    """Check if urgency levels match with flexible logic."""
    if not req_urgency or not test_urgency:
        return False
    
    # Exact match
    if req_urgency == test_urgency:
        return True
    
    # Case-insensitive match
    if req_urgency.lower() == test_urgency.lower():
        return True
    
    # Urgency variations - treating these as similar urgency levels
    urgency_variations = {
        "immediate": ["emergency", "urgent", "asap"],
        "emergency": ["immediate", "urgent", "critical"],
        "urgent": ["immediate", "emergency", "high"]
    }
    
    req_lower = req_urgency.lower()
    test_lower = test_urgency.lower()
    
    # Check variations
    for main_urgency, variations in urgency_variations.items():
        if main_urgency == req_lower and test_lower in variations:
            return True
        if main_urgency == test_lower and req_lower in variations:
            return True
        if req_lower in variations and test_lower in variations:
            return True
    
    return False


def _location_matches(req_location: dict, test_location: dict) -> bool:
    """Check if locations match with flexible logic."""
    if not req_location or not test_location:
        return False
    
    # Check for city match
    req_city = req_location.get("city")
    test_city = test_location.get("city")
    if req_city and test_city and req_city.lower() == test_city.lower():
        return True
    
    # Check for state match
    req_state = req_location.get("state")
    test_state = test_location.get("state")
    if req_state and test_state and req_state.upper() == test_state.upper():
        return True
    
    # Check for zip code match
    req_zip = req_location.get("zip")
    test_zip = test_location.get("zip")
    if req_zip and test_zip and req_zip == test_zip:
        return True
    
    # Check for address similarity using fuzzy matching
    req_address = req_location.get("address")
    test_address = test_location.get("address")
    if req_address and test_address:
        # Use existing fuzzy_address_match function
        address_quality = fuzzy_address_match(req_address, test_address)
        if address_quality > 0.4:  # Reasonable threshold for emergency care
            return True
    
    # Check coordinates if available
    req_coords = req_location.get("coordinates") or {}
    test_coords = test_location.get("coordinates") or {}
    req_lat = req_coords.get("lat") or req_location.get("latitude")
    req_lng = req_coords.get("lng") or req_location.get("longitude")
    test_lat = test_coords.get("lat") or test_location.get("latitude")
    test_lng = test_coords.get("lng") or test_location.get("longitude")
    
    if req_lat and req_lng and test_lat and test_lng:
        # Simple distance check (within ~10 miles for emergency care)
        lat_diff = abs(float(req_lat) - float(test_lat))
        lng_diff = abs(float(req_lng) - float(test_lng))
        if lat_diff < 0.15 and lng_diff < 0.15:  # Rough approximation
            return True
    
    return False


# Custom response provider for Calculate_Costs with flexible matching
def calculate_costs_response_provider(parameters: dict, tool_responses: list) -> dict | None:
    """
    Custom response provider for Calculate_Costs that matches based on member_id 
    and optionally service_code and provider_id with flexible matching.
    """
    member_id = parameters.get("member_id")
    service_code = parameters.get("service_code", "")
    provider_id = parameters.get("provider_id")
    
    # Validate required fields
    if not member_id:
        logger.error("member_id is required for Calculate_Costs")
        return {
            "error": "member_id is required",
            "status": "validation_failed"
        }
    
    # Find matching test case
    for response_data in tool_responses:
        test_params = response_data.parameters
        
        # Must match member_id exactly
        test_member_id = test_params.get("member_id")
        if test_member_id != member_id:
            continue
        
        # Check service_code compatibility (flexible matching)
        test_service_code = test_params.get("service_code", "")
        if not _calculate_costs_service_code_matches(service_code, test_service_code):
            continue
        
        # Check provider_id compatibility (flexible matching)
        test_provider_id = test_params.get("provider_id")
        if not _calculate_costs_provider_id_matches(provider_id, test_provider_id):
            continue
        
        logger.info(f"Found Calculate_Costs match in test case {response_data.test_case_id}")
        return response_data.response
    
    return None


def _calculate_costs_service_code_matches(req_service_code: str, test_service_code: str) -> bool:
    """Check if service codes match with flexible logic for Calculate_Costs."""
    # Both empty/null - match
    if not req_service_code and not test_service_code:
        return True
    
    # One empty, one not - no match
    if not req_service_code or not test_service_code:
        return False
    
    # Exact match
    if req_service_code == test_service_code:
        return True
    
    # Case-insensitive match
    if req_service_code.lower() == test_service_code.lower():
        return True
    
    # Check if one contains the other (for different service code formats)
    if (req_service_code.lower() in test_service_code.lower() or 
        test_service_code.lower() in req_service_code.lower()):
        return True
    
    # Extract numeric parts for service code matching (e.g., CPT codes)
    req_numeric = re.sub(r'\D', '', req_service_code)
    test_numeric = re.sub(r'\D', '', test_service_code)
    if req_numeric and test_numeric and req_numeric == test_numeric:
        return True
    
    return False


def _calculate_costs_provider_id_matches(req_provider_id: str, test_provider_id: str) -> bool:
    """Check if provider IDs match with flexible logic for Calculate_Costs."""
    # Both None/null - match
    if req_provider_id is None and test_provider_id is None:
        return True
    
    # One None, one not - no match
    if req_provider_id is None or test_provider_id is None:
        return False
    
    # Both empty strings - match
    if not req_provider_id and not test_provider_id:
        return True
    
    # One empty, one not - no match
    if not req_provider_id or not test_provider_id:
        return False
    
    # Exact match
    if req_provider_id == test_provider_id:
        return True
    
    # Case-insensitive match
    if req_provider_id.lower() == test_provider_id.lower():
        return True
    
    # Check if one contains the other (for different provider ID formats)
    if (req_provider_id.lower() in test_provider_id.lower() or 
        test_provider_id.lower() in req_provider_id.lower()):
        return True
    
    # Extract numeric parts for provider ID matching
    req_numeric = re.sub(r'\D', '', req_provider_id)
    test_numeric = re.sub(r'\D', '', test_provider_id)
    if req_numeric and test_numeric and req_numeric == test_numeric:
        return True
    
    return False


# Initialize test case data providers
test_cases_dir = os.path.join(os.path.dirname(__file__), "..", "test_cases")
test_case_loader = TestCaseLoader(test_cases_dir)

# Create response provider map
# Custom response provider for Setup_Payment_Plan with flexible matching
def setup_payment_plan_response_provider(parameters: dict, tool_responses: list) -> dict | None:
    """
    Custom response provider for Setup_Payment_Plan that matches based on member_id,
    balance, and plan_options type (provisional credit vs regular payment plan).
    """
    member_id = parameters.get("member_id")
    balance = parameters.get("balance")
    plan_options = parameters.get("plan_options", {})
    
    # Validate required fields
    if not member_id:
        logger.error("member_id is required for Setup_Payment_Plan")
        return {
            "error": "member_id is required",
            "status": "validation_failed"
        }
    
    if balance is None or balance <= 0:
        logger.error("balance must be a positive number")
        return {
            "error": "balance must be a positive number",
            "status": "validation_failed"
        }
    
    if not isinstance(plan_options, dict):
        logger.error("plan_options must be an object")
        return {
            "error": "plan_options must be an object",
            "status": "validation_failed"
        }
    
    # Find matching test case
    for response_data in tool_responses:
        test_params = response_data.parameters
        
        # Must match member_id exactly
        test_member_id = test_params.get("member_id")
        if test_member_id != member_id:
            continue
        
        # Balance should be reasonably close
        test_balance = test_params.get("balance", 0)
        if abs(float(balance) - float(test_balance)) > 0.01:
            continue
        
        # Check plan type compatibility
        test_plan_options = test_params.get("plan_options", {})
        
        # Check if this is a provisional credit scenario
        is_provisional_credit = plan_options.get("provisional_credit", False)
        test_is_provisional_credit = test_plan_options.get("provisional_credit", False)
        
        if is_provisional_credit != test_is_provisional_credit:
            continue
        
        # For provisional credit, validate that key fields are present
        if is_provisional_credit:
            if not plan_options.get("provisional_credit_amount") or not plan_options.get("credit_issue_due_within_hours"):
                continue
        else:
            # For regular payment plans, check for payment structure compatibility
            if plan_options.get("number_of_payments") and test_plan_options.get("number_of_payments"):
                if plan_options["number_of_payments"] != test_plan_options["number_of_payments"]:
                    continue
            
            if plan_options.get("monthly_payment") and test_plan_options.get("monthly_payment"):
                req_payment = float(plan_options["monthly_payment"])
                test_payment = float(test_plan_options["monthly_payment"])
                if abs(req_payment - test_payment) > 0.01:
                    continue
        
        logger.info(f"Found Setup_Payment_Plan match in test case {response_data.test_case_id}")
        return response_data.response
    
    return None


response_provider_map = {
    "Calculate_Costs": calculate_costs_response_provider,
    "Get_Claims_Status": get_claims_status_response_provider,
    "Submit_Claim_Documents": submit_claim_documents_response_provider,
    "Create_Prior_Auth": create_prior_auth_response_provider,
    "Get_Claims_EOB": get_claims_eob_response_provider,
    "Get_Facility_Info": get_facility_info_response_provider,
    "Search_Provider_Directory": search_provider_directory_response_provider,
    "Get_Provider_Details": get_provider_details_response_provider,
    "Create_Appointment": create_appointment_response_provider,
    "Manage_Prescriptions": manage_prescriptions_response_provider,
    "Get_Lab_Results": get_lab_results_response_provider,
    "Manage_Portal_Access": manage_portal_access_response_provider,
    "Modify_Appointment": modify_appointment_response_provider,
    "Update_Member_Info": update_member_info_response_provider,
    "Manage_ID_Cards": manage_id_cards_response_provider,
    "Generate_Documents": generate_documents_response_provider,
    "Get_Billing_Info": get_billing_info_response_provider,
    "Get_Coverage_Details": get_coverage_details_response_provider,
    "Process_Payment": process_payment_response_provider,
    "Get_Wellness_Programs": get_wellness_programs_response_provider,
    "File_Appeal": file_appeal_response_provider,
    "Get_Emergency_Care": get_emergency_care_response_provider,
    "Send_Secure_Message": send_secure_message_response_provider,
    "Manage_Dependents": manage_dependents_response_provider,
    "Get_Health_Records": get_health_records_response_provider,
    "Setup_Payment_Plan": setup_payment_plan_response_provider,
}

test_case_provider = TestCaseResponseProvider(test_case_loader, response_provider_map)

# Create a single MCP server instance that will handle all endpoints with filtering
mcp_server = Server(name="ehc2-tools-server")



# Master function that returns all available tools
def get_all_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="Calculate_Costs",
            description="Estimate medical costs and check benefits",
            inputSchema={
                "type": "object",
                "required": ["member_id"],
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "Member identifier"
                    },
                    "service_code": {
                        "type": "string",
                        "description": "Service or procedure code (CPT code, claim summary identifier, etc.)"
                    },
                    "provider_id": {
                        "type": "string",
                        "description": "Provider identifier"
                    }
                }
            }
        ),
        types.Tool(
            name="Get_Claims_Status",
            description="Retrieve claim status and processing details",
            inputSchema={
                "type": "object",
                "required": ["claim_id"],
                "properties": {
                    "claim_id": {
                        "type": "string",
                        "description": "Unique identifier for the insurance claim"
                    },
                    "member_id": {
                        "type": "string",
                        "description": "Optional member identifier for additional context"
                    }
                }
            }
        ),
        types.Tool(
            name="Submit_Claim_Documents",
            description="Upload receipts and submit new claims",
            inputSchema={
                "type": "object",
                "required": ["member_id", "documents"],
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "Member identifier"
                    },
                    "claim_type": {
                        "type": "string",
                        "description": "Type of claim (e.g., 'out_of_network', 'in_network')"
                    },
                    "documents": {
                        "type": "array",
                        "description": "Array of document objects to upload",
                        "minItems": 1,
                        "items": {
                            "type": "object",
                            "required": ["file_name", "document_type"],
                            "properties": {
                                "file_name": {
                                    "type": "string",
                                    "description": "Name of the document file"
                                },
                                "url": {
                                    "type": "string",
                                    "description": "URL of the uploaded document"
                                },
                                "document_type": {
                                    "type": "string",
                                    "description": "Type of document (e.g., 'receipt', 'invoice')"
                                }
                            }
                        }
                    },
                    "provider_info": {
                        "type": "object",
                        "description": "Information about the healthcare provider",
                        "properties": {
                            "provider_name": {
                                "type": "string",
                                "description": "Name of the healthcare provider"
                            },
                            "provider_npi": {
                                "type": "string",
                                "description": "National Provider Identifier"
                            },
                            "service_date": {
                                "type": "string",
                                "description": "Date of service (YYYY-MM-DD)"
                            },
                            "provider_address": {
                                "type": "object",
                                "description": "Provider address information"
                            },
                            "phone": {
                                "type": "string",
                                "description": "Provider phone number"
                            }
                        }
                    }
                }
            }
        ),
        types.Tool(
            name="Create_Prior_Auth",
            description="Initiate prior authorization requests",
            inputSchema={
                "type": "object",
                "required": ["member_id", "service_details", "provider_info"],
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "Member identifier"
                    },
                    "service_details": {
                        "type": "object",
                        "description": "Details about the service requiring authorization",
                        "properties": {
                            "service_type": {
                                "type": "string",
                                "description": "Type of service (e.g., 'MRI Scan', 'Surgery')"
                            },
                            "procedure": {
                                "type": "string",
                                "description": "Name of the procedure"
                            },
                            "medication": {
                                "type": "string",
                                "description": "Name of the medication (if applicable)"
                            },
                            "dosage": {
                                "type": "string",
                                "description": "Medication dosage (if applicable)"
                            },
                            "diagnosis_code": {
                                "type": "string",
                                "description": "ICD-10 diagnosis code"
                            },
                            "CPT_code": {
                                "type": "string",
                                "description": "CPT procedure code"
                            },
                            "requested_date": {
                                "type": "string",
                                "description": "Requested date for service (YYYY-MM-DD)"
                            },
                            "scheduled_date": {
                                "type": "string",
                                "description": "Scheduled date for service (YYYY-MM-DD)"
                            },
                            "prescription_date": {
                                "type": "string",
                                "description": "Date of prescription (YYYY-MM-DD)"
                            },
                            "urgency": {
                                "type": "string",
                                "description": "Urgency level (e.g., 'Standard', 'Expedited')"
                            },
                            "location": {
                                "type": "string",
                                "description": "Location where service will be performed"
                            },
                            "facility": {
                                "type": "string",
                                "description": "Facility name"
                            },
                            "documents": {
                                "type": "array",
                                "description": "Supporting documents",
                                "items": {
                                    "type": "string"
                                }
                            },
                            "referral_order_attached": {
                                "type": "boolean",
                                "description": "Whether a referral order is attached"
                            },
                            "insurance_plan": {
                                "type": "string",
                                "description": "Insurance plan name"
                            }
                        }
                    },
                    "provider_info": {
                        "type": "object",
                        "description": "Information about the healthcare provider",
                        "properties": {
                            "provider_id": {
                                "type": "string",
                                "description": "Provider identifier"
                            },
                            "provider_name": {
                                "type": "string",
                                "description": "Name of the healthcare provider"
                            },
                            "name": {
                                "type": "string",
                                "description": "Provider name"
                            },
                            "provider_npi": {
                                "type": "string",
                                "description": "National Provider Identifier"
                            },
                            "npi": {
                                "type": "string",
                                "description": "National Provider Identifier"
                            },
                            "facility": {
                                "type": "string",
                                "description": "Facility name"
                            },
                            "facility_name": {
                                "type": "string",
                                "description": "Name of the facility"
                            },
                            "facility_id": {
                                "type": "string",
                                "description": "Facility identifier"
                            },
                            "contact_phone": {
                                "type": "string",
                                "description": "Provider contact phone number"
                            },
                            "contact": {
                                "type": "object",
                                "description": "Contact information",
                                "properties": {
                                    "phone": {
                                        "type": "string",
                                        "description": "Phone number"
                                    },
                                    "fax": {
                                        "type": "string",
                                        "description": "Fax number"
                                    },
                                    "address": {
                                        "type": "string",
                                        "description": "Address"
                                    }
                                }
                            }
                        }
                    }
                }
            }
        ),
        types.Tool(
            name="Get_Claims_EOB",
            description="Fetch Explanation of Benefits documents",
            inputSchema={
                "type": "object",
                "required": ["member_id"],
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "Member identifier"
                    },
                    "date_range": {
                        "type": "object",
                        "description": "Date range for EOB search",
                        "properties": {
                            "start": {
                                "type": "string",
                                "description": "Start date (YYYY-MM-DD)"
                            },
                            "end": {
                                "type": "string",
                                "description": "End date (YYYY-MM-DD)"
                            },
                            "from": {
                                "type": "string",
                                "description": "Start date (YYYY-MM-DD)"
                            },
                            "to": {
                                "type": "string",
                                "description": "End date (YYYY-MM-DD)"
                            }
                        }
                    },
                    "claim_id": {
                        "type": "string",
                        "description": "Optional specific claim identifier"
                    }
                }
            }
        ),
        types.Tool(
            name="Get_Coverage_Details",
            description="Get coverage details for specific services and providers",
            inputSchema={
                "type": "object",
                "required": ["member_id", "service_type"],
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "Member identifier"
                    },
                    "service_type": {
                        "type": "string",
                        "description": "Type of service for coverage inquiry (e.g., 'lab', 'radiology', 'specialist')"
                    },
                    "provider_id": {
                        "type": "string",
                        "description": "Provider identifier (optional for general plan info)"
                    }
                }
            }
        ),
        types.Tool(
            name="Get_Facility_Info",
            description="Get facility information and metrics",
            inputSchema={
                "type": "object",
                "properties": {
                    "facility_id": {
                        "type": "string",
                        "description": "Unique identifier for the healthcare facility"
                    },
                    "facility_name": {
                        "type": "string",
                        "description": "Name of the healthcare facility"
                    }
                }
            }
        ),
        types.Tool(
            name="Search_Provider_Directory",
            description="Search network providers with comprehensive filters",
            inputSchema={
                "type": "object",
                "required": ["specialty"],
                "properties": {
                    "specialty": {
                        "type": "string",
                        "description": "The medical specialty to search for (e.g., 'Cardiology', 'Orthopedic Surgery')"
                    },
                    "location": {
                        "type": "object",
                        "description": "Location-based search criteria",
                        "properties": {
                            "state": {
                                "type": "string",
                                "description": "State abbreviation (e.g., 'CA', 'TX')"
                            },
                            "city": {
                                "type": "string",
                                "description": "City name"
                            },
                            "zipcode": {
                                "type": "string",
                                "description": "ZIP code"
                            },
                            "radius_miles": {
                                "type": "number",
                                "description": "Search radius in miles"
                            },
                            "facility": {
                                "type": "string",
                                "description": "Facility name to search within"
                            },
                            "facility_id": {
                                "type": "string",
                                "description": "Facility identifier"
                            },
                            "address": {
                                "type": "string",
                                "description": "Full address"
                            }
                        }
                    },
                    "filters": {
                        "type": "object",
                        "description": "Additional filtering criteria",
                        "properties": {
                            "accepting_new_patients": {
                                "type": "boolean",
                                "description": "Filter for providers accepting new patients"
                            },
                            "network_status": {
                                "type": "string",
                                "description": "Network status filter (e.g., 'in_network', 'out_of_network')"
                            },
                            "in_network": {
                                "type": "boolean",
                                "description": "Filter for in-network providers"
                            },
                            "procedure": {
                                "type": "string",
                                "description": "Specific procedure or treatment (e.g., 'ACL Reconstruction')"
                            },
                            "telehealth": {
                                "type": "boolean",
                                "description": "Filter for telehealth availability"
                            },
                            "languages": {
                                "type": "array",
                                "description": "Languages spoken by provider",
                                "items": {
                                    "type": "string"
                                }
                            }
                        }
                    }
                }
            }
        ),
        types.Tool(
            name="Get_Provider_Details",
            description="Get detailed provider information and network status",
            inputSchema={
                "type": "object",
                "required": ["provider_id"],
                "properties": {
                    "provider_id": {
                        "type": "string",
                        "description": "Provider identifier (NPI number, internal ID, or provider name)"
                    },
                    "include_quality_metrics": {
                        "type": "boolean",
                        "description": "Whether to include quality metrics and performance data",
                        "default": True
                    }
                }
            }
        ),
        types.Tool(
            name="Create_Appointment",
            description="Schedule appointments with providers",
            inputSchema={
                "type": "object",
                "required": ["provider_id", "member_id", "appointment_details"],
                "properties": {
                    "provider_id": {
                        "type": "string",
                        "description": "Provider identifier"
                    },
                    "member_id": {
                        "type": "string",
                        "description": "Member identifier"
                    },
                    "appointment_details": {
                        "type": "object",
                        "description": "Details about the appointment to schedule",
                        "properties": {
                            "appointment_id": {
                                "type": "string",
                                "description": "Existing appointment ID (for cancellations or modifications)"
                            },
                            "appointment_type": {
                                "type": "string",
                                "description": "Type of appointment (e.g., 'Annual Physical', 'Program Enrollment Session')"
                            },
                            "date": {
                                "type": "string",
                                "description": "Appointment date (YYYY-MM-DD)"
                            },
                            "date_time": {
                                "type": "string",
                                "description": "Appointment date and time (ISO format)"
                            },
                            "time": {
                                "type": "string",
                                "description": "Appointment time (HH:MM)"
                            },
                            "status": {
                                "type": "string",
                                "description": "Current appointment status"
                            },
                            "requested_action": {
                                "type": "string",
                                "description": "Action to perform (e.g., 'cancel', 'schedule', 'reschedule')"
                            },
                            "program_id": {
                                "type": "string",
                                "description": "Program identifier for wellness programs"
                            },
                            "session_id": {
                                "type": "string",
                                "description": "Session identifier for program sessions"
                            },
                            "session_type": {
                                "type": "string",
                                "description": "Type of session (e.g., 'initial consultation')"
                            },
                            "duration_minutes": {
                                "type": "number",
                                "description": "Duration of appointment in minutes"
                            },
                            "facility": {
                                "type": "string",
                                "description": "Facility name"
                            },
                            "reason": {
                                "type": "string",
                                "description": "Reason for appointment"
                            },
                            "notes": {
                                "type": "string",
                                "description": "Additional notes for the appointment"
                            },
                            "provider": {
                                "type": "string",
                                "description": "Provider name"
                            },
                            "reminder": {
                                "type": "boolean",
                                "description": "Whether to set up reminder"
                            },
                            "instructions": {
                                "type": "string",
                                "description": "Special instructions for the appointment"
                            },
                            "mode": {
                                "type": "string",
                                "description": "Appointment mode (e.g., 'in_person', 'virtual')"
                            },
                            "preferred_dates": {
                                "type": "array",
                                "description": "List of preferred dates",
                                "items": {
                                    "type": "string"
                                }
                            },
                            "location": {
                                "type": "object",
                                "description": "Location details for the appointment",
                                "properties": {
                                    "name": {
                                        "type": "string",
                                        "description": "Location name"
                                    },
                                    "clinic_name": {
                                        "type": "string",
                                        "description": "Clinic name"
                                    },
                                    "facility_name": {
                                        "type": "string",
                                        "description": "Facility name"
                                    },
                                    "address": {
                                        "type": "string",
                                        "description": "Full address"
                                    },
                                    "room": {
                                        "type": "string",
                                        "description": "Room number or name"
                                    },
                                    "department": {
                                        "type": "string",
                                        "description": "Department name"
                                    },
                                    "suite": {
                                        "type": "string",
                                        "description": "Suite number"
                                    },
                                    "contact": {
                                        "type": "string",
                                        "description": "Contact phone number"
                                    },
                                    "contact_phone": {
                                        "type": "string",
                                        "description": "Contact phone number"
                                    },
                                    "contact_number": {
                                        "type": "string",
                                        "description": "Contact phone number"
                                    },
                                    "phone": {
                                        "type": "string",
                                        "description": "Phone number"
                                    },
                                    "type": {
                                        "type": "string",
                                        "description": "Location type (e.g., 'virtual', 'physical')"
                                    },
                                    "platform": {
                                        "type": "string",
                                        "description": "Virtual platform name"
                                    }
                                }
                            },
                            "screenings": {
                                "type": "array",
                                "description": "List of screenings to schedule",
                                "items": {
                                    "type": "object",
                                    "properties": {
                                        "type": {
                                            "type": "string",
                                            "description": "Screening type"
                                        },
                                        "location_id": {
                                            "type": "string",
                                            "description": "Location identifier"
                                        },
                                        "clinic_name": {
                                            "type": "string",
                                            "description": "Clinic name"
                                        },
                                        "address": {
                                            "type": "string",
                                            "description": "Address"
                                        },
                                        "department": {
                                            "type": "string",
                                            "description": "Department"
                                        },
                                        "preferred_date": {
                                            "type": "string",
                                            "description": "Preferred date"
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        ),
        types.Tool(
            name="Manage_Prescriptions",
            description="Handle prescription refills and transfers",
            inputSchema={
                "type": "object",
                "required": ["member_id", "action", "prescription_details"],
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "Member identifier"
                    },
                    "action": {
                        "type": "string",
                        "description": "Action to perform",
                        "enum": ["refill", "initiate_prescription", "transfer"]
                    },
                    "prescription_details": {
                        "type": "object",
                        "description": "Details about the prescription",
                        "properties": {
                            "prescription_name": {
                                "type": "string",
                                "description": "Name of the prescription medication (for refills)"
                            },
                            "prescription_id": {
                                "type": "string",
                                "description": "Unique prescription identifier (for refills)"
                            },
                            "prescription_ids": {
                                "type": "array",
                                "description": "Array of prescription IDs (for transfers)",
                                "items": {
                                    "type": "string"
                                }
                            },
                            "medication": {
                                "type": "string",
                                "description": "Medication name (for new prescriptions)"
                            },
                            "quantity": {
                                "type": "number",
                                "description": "Quantity of medication"
                            },
                            "days_supply": {
                                "type": "number",
                                "description": "Number of days the medication should last"
                            },
                            "prescribing_provider": {
                                "type": "string",
                                "description": "Name of the prescribing provider"
                            },
                            "supply_type": {
                                "type": "string",
                                "description": "Supply type (e.g., '30-day', '90-day')"
                            },
                            "delivery_start_date": {
                                "type": "string",
                                "description": "Start date for delivery (YYYY-MM-DD)"
                            },
                            "pharmacy": {
                                "type": "object",
                                "description": "Pharmacy information",
                                "properties": {
                                    "name": {
                                        "type": "string",
                                        "description": "Pharmacy name"
                                    },
                                    "pharmacy_id": {
                                        "type": "string",
                                        "description": "Pharmacy identifier"
                                    },
                                    "address": {
                                        "type": ["string", "object"],
                                        "description": "Pharmacy address"
                                    },
                                    "phone": {
                                        "type": "string",
                                        "description": "Pharmacy phone number"
                                    }
                                }
                            },
                            "target_pharmacy": {
                                "type": "object",
                                "description": "Target pharmacy for transfers",
                                "properties": {
                                    "pharmacy_name": {
                                        "type": "string",
                                        "description": "Target pharmacy name"
                                    },
                                    "pharmacy_id": {
                                        "type": "string",
                                        "description": "Target pharmacy identifier"
                                    },
                                    "address": {
                                        "type": "string",
                                        "description": "Target pharmacy address"
                                    },
                                    "contact_number": {
                                        "type": "string",
                                        "description": "Target pharmacy contact number"
                                    },
                                    "website": {
                                        "type": "string",
                                        "description": "Target pharmacy website"
                                    }
                                }
                            }
                        }
                    }
                }
            }
        ),
        types.Tool(
            name="Get_Lab_Results",
            description="Check lab results and test status",
            inputSchema={
                "type": "object",
                "required": ["member_id", "order_id", "provider_id"],
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "Member identifier"
                    },
                    "order_id": {
                        "type": "string",
                        "description": "Lab order identifier (e.g., 'LAB-445621')"
                    },
                    "provider_id": {
                        "type": "string",
                        "description": "Lab provider identifier (e.g., 'PROV-82459')"
                    }
                }
            }
        ),
        types.Tool(
            name="Manage_Portal_Access",
            description="Handle login issues and account access",
            inputSchema={
                "type": "object",
                "required": ["member_id", "issue_type", "contact_info"],
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "Member identifier"
                    },
                    "issue_type": {
                        "type": "string",
                        "description": "Type of portal access issue",
                        "enum": ["portal_access", "cannot_login", "account_locked", "password_reset", "access_verification"]
                    },
                    "contact_info": {
                        "type": "object",
                        "description": "Member contact information",
                        "properties": {
                            "email": {
                                "type": "string",
                                "description": "Member email address"
                            },
                            "phone": {
                                "type": "string",
                                "description": "Member phone number"
                            },
                            "preferred_contact_method": {
                                "type": "string",
                                "description": "Preferred contact method (email, phone, mail)"
                            },
                            "mailing_address": {
                                "type": "object",
                                "description": "Member mailing address",
                                "properties": {
                                    "street": {
                                        "type": "string",
                                        "description": "Street address"
                                    },
                                    "city": {
                                        "type": "string",
                                        "description": "City"
                                    },
                                    "state": {
                                        "type": "string",
                                        "description": "State abbreviation"
                                    },
                                    "zip": {
                                        "type": "string",
                                        "description": "ZIP code"
                                    }
                                }
                            }
                        }
                    }
                }
            }
        ),
        types.Tool(
            name="Modify_Appointment",
            description="Manage existing appointments—cancel, reschedule, update details, or view/calculate cancellation policies",
            inputSchema={
                "type": "object",
                "required": ["member_id", "appointment_id", "action"],
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "Member identifier"
                    },
                    "appointment_id": {
                        "type": "string", 
                        "description": "Unique appointment identifier"
                    },
                    "action": {
                        "type": "string",
                        "description": "Action to perform on the appointment",
                        "enum": ["cancel", "reschedule", "update", "view"]
                    },
                    "new_datetime": {
                        "type": "string",
                        "description": "New appointment date and time (ISO format) for reschedule action"
                    },
                    "updated_details": {
                        "type": "object",
                        "description": "Updated appointment details for update action",
                        "properties": {
                            "appointment_type": {
                                "type": "string",
                                "description": "Type of appointment"
                            },
                            "notes": {
                                "type": "string", 
                                "description": "Additional notes"
                            },
                            "location": {
                                "type": "object",
                                "description": "Location details"
                            }
                        }
                    },
                    "reason": {
                        "type": "string",
                        "description": "Reason for the appointment modification"
                    },
                    "provider_id": {
                        "type": "string",
                        "description": "Provider identifier (optional)"
                    },
                    "context": {
                        "type": "object",
                        "description": "Additional context information",
                        "properties": {
                            "user_request": {
                                "type": "string",
                                "description": "Original user request"
                            }
                        }
                    }
                }
            }
        ),
        types.Tool(
            name="Update_Member_Info",
            description="Update member profile and preferences",
            inputSchema={
                "type": "object",
                "required": ["member_id", "updates", "effective_date"],
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "Member identifier"
                    },
                    "updates": {
                        "type": "object",
                        "description": "Object containing the fields to update",
                        "properties": {
                            "autopay_status": {
                                "type": "string",
                                "description": "AutoPay enrollment status (e.g., 'enrolled', 'disabled')"
                            },
                            "autopay_bank_account_last4": {
                                "type": "string",
                                "description": "Last 4 digits of bank account for AutoPay"
                            },
                            "autopay_enrollment_date": {
                                "type": "string",
                                "description": "Date of AutoPay enrollment (YYYY-MM-DD)"
                            },
                            "technical_issue": {
                                "type": "string",
                                "description": "Description of technical issue to log"
                            },
                            "email": {
                                "type": "string",
                                "description": "Member email address"
                            },
                            "payment_method": {
                                "type": "object",
                                "description": "Payment method information",
                                "properties": {
                                    "card_type": {
                                        "type": "string",
                                        "description": "Type of card (e.g., 'Visa', 'MasterCard')"
                                    },
                                    "card_last4": {
                                        "type": "string",
                                        "description": "Last 4 digits of card"
                                    },
                                    "expiry": {
                                        "type": "string",
                                        "description": "Card expiry date (MM/YY)"
                                    },
                                    "cardholder_name": {
                                        "type": "string",
                                        "description": "Name on the card"
                                    },
                                    "billing_zip": {
                                        "type": "string",
                                        "description": "Billing ZIP code"
                                    }
                                }
                            },
                            "pcp": {
                                "type": "string",
                                "description": "Primary care provider ID"
                            },
                            "emergency_contact": {
                                "type": "object",
                                "description": "Emergency contact information",
                                "properties": {
                                    "name": {
                                        "type": "string",
                                        "description": "Contact name"
                                    },
                                    "relationship": {
                                        "type": "string",
                                        "description": "Relationship to member"
                                    },
                                    "phone": {
                                        "type": "string",
                                        "description": "Contact phone number"
                                    },
                                    "email": {
                                        "type": "string",
                                        "description": "Contact email address"
                                    }
                                }
                            },
                            "tax_form_status": {
                                "type": "string",
                                "description": "Tax form status (e.g., 'revised_issued')"
                            },
                            "revision_issue_date": {
                                "type": "string",
                                "description": "Date of tax form revision (YYYY-MM-DD)"
                            },
                            "preferred_pharmacy": {
                                "type": "object",
                                "description": "Preferred pharmacy information",
                                "properties": {
                                    "pharmacy_name": {
                                        "type": "string",
                                        "description": "Name of the pharmacy"
                                    },
                                    "pharmacy_id": {
                                        "type": "string",
                                        "description": "Pharmacy identifier"
                                    }
                                }
                            },
                            "delivery_method": {
                                "type": "string",
                                "description": "Delivery method preference (e.g., 'mail_order')"
                            },
                            "hra_progress": {
                                "type": "string",
                                "description": "Health Risk Assessment progress percentage"
                            },
                            "hra_current_question": {
                                "type": "number",
                                "description": "Current question number in HRA"
                            },
                            "address": {
                                "type": "object",
                                "description": "Member address information",
                                "properties": {
                                    "street": {
                                        "type": "string",
                                        "description": "Street address"
                                    },
                                    "city": {
                                        "type": "string",
                                        "description": "City"
                                    },
                                    "state": {
                                        "type": "string",
                                        "description": "State abbreviation"
                                    },
                                    "zip": {
                                        "type": "string",
                                        "description": "ZIP code"
                                    }
                                }
                            }
                        }
                    },
                    "effective_date": {
                        "type": "string",
                        "description": "Effective date for the updates (YYYY-MM-DD)"
                    }
                }
            }
        ),
        types.Tool(
            name="Manage_ID_Cards",
            description="Order physical and digital ID cards",
            inputSchema={
                "type": "object",
                "required": ["member_id", "card_type", "delivery_info"],
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "Member identifier"
                    },
                    "card_type": {
                        "type": "string",
                        "description": "Type of ID card to order",
                        "enum": ["both", "physical", "digital", "primary_id", "dependent"]
                    },
                    "delivery_info": {
                        "type": "object",
                        "description": "Delivery information for the ID card",
                        "properties": {
                            "recipient_name": {
                                "type": "string",
                                "description": "Name of the recipient"
                            },
                            "address": {
                                "type": "object",
                                "description": "Delivery address",
                                "properties": {
                                    "line1": {
                                        "type": "string",
                                        "description": "Address line 1"
                                    },
                                    "line2": {
                                        "type": "string",
                                        "description": "Address line 2 (optional)"
                                    },
                                    "street": {
                                        "type": "string",
                                        "description": "Street address"
                                    },
                                    "city": {
                                        "type": "string",
                                        "description": "City"
                                    },
                                    "state": {
                                        "type": "string",
                                        "description": "State abbreviation"
                                    },
                                    "zip": {
                                        "type": "string",
                                        "description": "ZIP code"
                                    },
                                    "zipcode": {
                                        "type": "string",
                                        "description": "ZIP code (alternative field name)"
                                    }
                                }
                            },
                            "mailing_address": {
                                "type": "object",
                                "description": "Mailing address (alternative to address)",
                                "properties": {
                                    "line1": {
                                        "type": "string",
                                        "description": "Address line 1"
                                    },
                                    "line2": {
                                        "type": "string",
                                        "description": "Address line 2 (optional)"
                                    },
                                    "city": {
                                        "type": "string",
                                        "description": "City"
                                    },
                                    "state": {
                                        "type": "string",
                                        "description": "State abbreviation"
                                    },
                                    "zip": {
                                        "type": "string",
                                        "description": "ZIP code"
                                    }
                                }
                            },
                            "delivery_method": {
                                "type": "string",
                                "description": "Delivery method preference",
                                "enum": ["mail", "USPS", "FedEx", "physical_and_digital", "standard"]
                            },
                            "preferred_delivery_method": {
                                "type": "string",
                                "description": "Preferred delivery method (alternative field name)"
                            },
                            "preferred_carrier": {
                                "type": "string",
                                "description": "Preferred shipping carrier",
                                "enum": ["USPS", "FedEx", "UPS"]
                            },
                            "email": {
                                "type": "string",
                                "description": "Email address for digital card delivery"
                            }
                        }
                    }
                }
            }
        ),
        types.Tool(
            name="Generate_Documents",
            description="Generate tax forms and official documents",
            inputSchema={
                "type": "object",
                "required": ["member_id", "document_type", "parameters"],
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "Member identifier"
                    },
                    "document_type": {
                        "type": "string",
                        "description": "Type of document to generate",
                        "enum": [
                            "1095-B", "1095-C", "tax_form_revised", "claims_summary", 
                            "id_card", "billing_statement", "travel_id_card", 
                            "payment_history", "Appeal Form Template", "vaccination_record"
                        ]
                    },
                    "parameters": {
                        "type": "object",
                        "description": "Document-specific parameters",
                        "properties": {
                            "tax_year": {
                                "type": "number",
                                "description": "Tax year for tax forms (e.g., 2023, 2024)"
                            },
                            "form_version": {
                                "type": "string",
                                "description": "Form version identifier"
                            },
                            "reason": {
                                "type": "string",
                                "description": "Reason for document generation"
                            },
                            "issue_date": {
                                "type": "string",
                                "description": "Issue date (YYYY-MM-DD)"
                            },
                            "date_range": {
                                "type": "object",
                                "description": "Date range for claims or payment history",
                                "properties": {
                                    "start": {
                                        "type": "string",
                                        "description": "Start date (YYYY-MM-DD)"
                                    },
                                    "end": {
                                        "type": "string",
                                        "description": "End date (YYYY-MM-DD)"
                                    },
                                    "from": {
                                        "type": "string",
                                        "description": "Start date (YYYY-MM-DD)"
                                    },
                                    "to": {
                                        "type": "string",
                                        "description": "End date (YYYY-MM-DD)"
                                    }
                                }
                            },
                            "include_hsa_eligible_highlight": {
                                "type": "boolean",
                                "description": "Highlight HSA-eligible expenses in claims summary"
                            },
                            "for_tax_purposes": {
                                "type": "boolean",
                                "description": "Generate document for tax purposes"
                            },
                            "order_id": {
                                "type": "string",
                                "description": "Order ID for ID card generation"
                            },
                            "name_on_card": {
                                "type": "string",
                                "description": "Name to appear on ID card"
                            },
                            "expiration_date": {
                                "type": "string",
                                "description": "Card expiration date (YYYY-MM-DD)"
                            },
                            "period": {
                                "type": "string",
                                "description": "Billing period (e.g., 'Q2-2025')"
                            },
                            "coverage_period_start": {
                                "type": "string",
                                "description": "Coverage period start date (YYYY-MM-DD)"
                            },
                            "coverage_period_end": {
                                "type": "string",
                                "description": "Coverage period end date (YYYY-MM-DD)"
                            },
                            "dependents": {
                                "type": "array",
                                "description": "List of dependents for billing statement",
                                "items": {
                                    "type": "object",
                                    "properties": {
                                        "name": {
                                            "type": "string",
                                            "description": "Dependent name"
                                        },
                                        "relationship": {
                                            "type": "string",
                                            "description": "Relationship to member"
                                        },
                                        "dob": {
                                            "type": "string",
                                            "description": "Date of birth (YYYY-MM-DD)"
                                        }
                                    }
                                }
                            },
                            "coverage_scope": {
                                "type": "string",
                                "description": "Coverage scope for travel ID (e.g., 'international')"
                            },
                            "valid_through": {
                                "type": "string",
                                "description": "Valid through date (YYYY-MM-DD)"
                            },
                            "include_balance": {
                                "type": "boolean",
                                "description": "Include balance information in payment history"
                            },
                            "company_name": {
                                "type": "string",
                                "description": "Company name for payment history"
                            },
                            "division": {
                                "type": "string",
                                "description": "Division name for payment history"
                            },
                            "billing_contact": {
                                "type": "string",
                                "description": "Billing contact information"
                            },
                            "appeal_id": {
                                "type": "string",
                                "description": "Appeal ID for appeal form template"
                            },
                            "claim_id": {
                                "type": "string",
                                "description": "Claim ID for appeal form template"
                            },
                            "case_type": {
                                "type": "string",
                                "description": "Case type for appeal form template"
                            },
                            "include_history": {
                                "type": "boolean",
                                "description": "Include historical data in vaccination record"
                            },
                            "format": {
                                "type": "string",
                                "description": "Document format (e.g., 'PDF', 'CSV')",
                                "enum": ["PDF", "pdf", "CSV", "csv"]
                            }
                        }
                    }
                }
            }
        ),
        types.Tool(
            name="Get_Billing_Info",
            description="Retrieve billing balance and payment history",
            inputSchema={
                "type": "object",
                "required": ["member_id"],
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "Member identifier"
                    },
                    "include_history": {
                        "type": "boolean",
                        "description": "Include payment history in response"
                    },
                    "date_range": {
                        "type": "object",
                        "description": "Date range for payment history",
                        "properties": {
                            "start": {
                                "type": "string",
                                "description": "Start date (YYYY-MM-DD)"
                            },
                            "end": {
                                "type": "string",
                                "description": "End date (YYYY-MM-DD)"
                            },
                            "from": {
                                "type": "string",
                                "description": "Start date (YYYY-MM-DD)"
                            },
                            "to": {
                                "type": "string",
                                "description": "End date (YYYY-MM-DD)"
                            }
                        }
                    }
                }
            }
        ),
        types.Tool(
            name="Process_Payment",
            description="Process premium and medical payments",
            inputSchema={
                "type": "object",
                "required": ["member_id", "payment_info", "payment_type"],
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "Member identifier"
                    },
                    "payment_info": {
                        "type": "object",
                        "description": "Payment information including card details or refund details",
                        "properties": {
                            "payment_id": {
                                "type": "string",
                                "description": "Payment ID for refunds or existing payments"
                            },
                            "amount": {
                                "type": "string",
                                "description": "Payment amount"
                            },
                            "method": {
                                "type": "string",
                                "description": "Payment method (e.g., 'Visa ****4821')"
                            },
                            "card_type": {
                                "type": "string",
                                "description": "Credit card type (e.g., 'Visa', 'Mastercard')"
                            },
                            "card_last4": {
                                "type": "string",
                                "description": "Last 4 digits of card number"
                            },
                            "expiry": {
                                "type": "string",
                                "description": "Card expiry date (MM/YY)"
                            },
                            "cardholder_name": {
                                "type": "string",
                                "description": "Name on the card"
                            },
                            "billing_zip": {
                                "type": "string",
                                "description": "Billing zip code"
                            }
                        }
                    },
                    "payment_type": {
                        "type": "string",
                        "description": "Type of payment operation",
                        "enum": ["premium", "refund", "copay", "deductible", "coinsurance"]
                    }
                }
            }
        ),
        types.Tool(
            name="Get_Wellness_Programs",
            description="Find wellness and preventive care programs",
            inputSchema={
                "type": "object",
                "required": ["member_id"],
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "Member identifier"
                    },
                    "interests": {
                        "type": "array",
                        "description": "Array of wellness interests (e.g., 'weight management', 'cardiovascular health')",
                        "items": {
                            "type": "string"
                        }
                    },
                    "location": {
                        "type": "object",
                        "description": "Location information for finding local programs",
                        "properties": {
                            "city": {
                                "type": "string",
                                "description": "City name"
                            },
                            "state": {
                                "type": "string",
                                "description": "State abbreviation"
                            },
                            "country": {
                                "type": "string",
                                "description": "Country code"
                            },
                            "zip": {
                                "type": "string",
                                "description": "Zip code"
                            }
                        }
                    }
                }
            }
        ),
        types.Tool(
            name="File_Appeal",
            description="File claim appeals and grievances",
            inputSchema={
                "type": "object",
                "required": ["member_id", "claim_id", "appeal_info"],
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "Member identifier"
                    },
                    "claim_id": {
                        "type": "string",
                        "description": "Claim identifier for the appeal"
                    },
                    "appeal_info": {
                        "type": "object",
                        "description": "Appeal information and details",
                        "properties": {
                            "case_type": {
                                "type": "string",
                                "description": "Type of appeal case (e.g., 'Balance Billing', 'dental_implant')"
                            },
                            "type": {
                                "type": "string", 
                                "description": "Appeal type (e.g., 'grievance', 'dental_implant')"
                            },
                            "topic": {
                                "type": "string",
                                "description": "Appeal topic (e.g., 'claim_delays')"
                            },
                            "reason": {
                                "type": "string",
                                "description": "Reason for the appeal"
                            },
                            "appeal_reason": {
                                "type": "string", 
                                "description": "Detailed reason for the appeal"
                            },
                            "details": {
                                "type": "string",
                                "description": "Detailed explanation of the appeal"
                            },
                            "requested_action": {
                                "type": "string",
                                "description": "Requested action for resolution"
                            },
                            "requested_resolution": {
                                "type": "string",
                                "description": "Requested resolution"
                            },
                            "supporting_notes": {
                                "type": "string",
                                "description": "Supporting notes for the appeal"
                            },
                            "physician_name": {
                                "type": "string",
                                "description": "Name of the physician"
                            },
                            "facility": {
                                "type": "string",
                                "description": "Healthcare facility name"
                            },
                            "submitted_by": {
                                "type": "string",
                                "description": "Name of person submitting the appeal"
                            },
                            "submitted_on": {
                                "type": "string",
                                "description": "Date and time of submission (ISO format)"
                            },
                            "amount_disputed": {
                                "type": "number",
                                "description": "Amount being disputed"
                            },
                            "reference_number": {
                                "type": "string",
                                "description": "Reference number for the appeal"
                            },
                            "submitted_documents": {
                                "type": "array",
                                "description": "List of submitted documents",
                                "items": {
                                    "type": "string"
                                }
                            },
                            "supporting_documents": {
                                "type": "array",
                                "description": "List of supporting documents",
                                "items": {
                                    "type": "string"
                                }
                            },
                            "requested_documents": {
                                "type": "array",
                                "description": "List of requested documents",
                                "items": {
                                    "type": "string"
                                }
                            },
                            "documents": {
                                "type": "array",
                                "description": "List of documents",
                                "items": {
                                    "type": "object",
                                    "properties": {
                                        "type": {
                                            "type": "string",
                                            "description": "Document type"
                                        },
                                        "description": {
                                            "type": "string",
                                            "description": "Document description"
                                        }
                                    }
                                }
                            },
                            "attachments": {
                                "type": "array",
                                "description": "Appeal attachments",
                                "items": {
                                    "type": "object",
                                    "properties": {
                                        "document_type": {
                                            "type": "string",
                                            "description": "Type of attached document"
                                        },
                                        "file_link": {
                                            "type": "string",
                                            "description": "Link to the attached file"
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        ),
        types.Tool(
            name="Get_Emergency_Care",
            description="Find emergency and urgent care",
            inputSchema={
                "type": "object",
                "required": ["location", "care_type", "urgency"],
                "properties": {
                    "location": {
                        "type": "object",
                        "description": "Location information for searching emergency care",
                        "properties": {
                            "address": {
                                "type": "string",
                                "description": "Street address or general location"
                            },
                            "city": {
                                "type": "string",
                                "description": "City name"
                            },
                            "state": {
                                "type": "string",
                                "description": "State abbreviation"
                            },
                            "zip": {
                                "type": "string",
                                "description": "ZIP code"
                            },
                            "coordinates": {
                                "type": "object",
                                "description": "GPS coordinates",
                                "properties": {
                                    "lat": {
                                        "type": "number",
                                        "description": "Latitude"
                                    },
                                    "lng": {
                                        "type": "number",
                                        "description": "Longitude"
                                    }
                                }
                            },
                            "latitude": {
                                "type": "number",
                                "description": "Latitude coordinate"
                            },
                            "longitude": {
                                "type": "number",
                                "description": "Longitude coordinate"
                            }
                        }
                    },
                    "care_type": {
                        "type": "string",
                        "description": "Type of emergency care needed (e.g., 'urgent', 'emergency', 'trauma')"
                    },
                    "urgency": {
                        "type": "string",
                        "description": "Urgency level (e.g., 'immediate', 'emergency')"
                    }
                }
            }
        ),
        types.Tool(
            name="Send_Secure_Message",
            description="Send messages to providers",
            inputSchema={
                "type": "object",
                "required": ["member_id", "provider_id", "message"],
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "Member identifier"
                    },
                    "provider_id": {
                        "type": "string",
                        "description": "Provider identifier"
                    },
                    "message": {
                        "type": "object",
                        "description": "Message content to send",
                        "required": ["subject", "body"],
                        "properties": {
                            "subject": {
                                "type": "string",
                                "description": "Message subject line"
                            },
                            "body": {
                                "type": "string",
                                "description": "Message body content"
                            },
                            "priority": {
                                "type": "string",
                                "description": "Message priority level (optional)"
                            }
                        }
                    }
                }
            }
        ),
        types.Tool(
            name="Manage_Dependents",
            description="Add/remove dependents and handle life events",
            inputSchema={
                "type": "object",
                "required": ["member_id", "action", "dependent_info"],
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "Member identifier"
                    },
                    "action": {
                        "type": "string",
                        "description": "Action to perform (add, remove, update)"
                    },
                    "dependent_info": {
                        "type": "object",
                        "description": "Dependent information object",
                        "properties": {
                            "full_name": {
                                "type": "string",
                                "description": "Full name of dependent"
                            },
                            "first_name": {
                                "type": "string",
                                "description": "First name of dependent"
                            },
                            "last_name": {
                                "type": "string",
                                "description": "Last name of dependent"
                            },
                            "date_of_birth": {
                                "type": "string",
                                "description": "Date of birth (YYYY-MM-DD format)"
                            },
                            "relationship": {
                                "type": "string",
                                "description": "Relationship to member (spouse, child, etc.)"
                            },
                            "dependent_id": {
                                "type": "string",
                                "description": "Unique dependent identifier (for remove/update actions)"
                            },
                            "gender": {
                                "type": "string",
                                "description": "Gender of dependent"
                            },
                            "ssn": {
                                "type": ["string", "null"],
                                "description": "Social Security Number (optional)"
                            },
                            "birth_certificate_provided": {
                                "type": "boolean",
                                "description": "Whether birth certificate was provided"
                            }
                        }
                    },
                    "event_type": {
                        "type": "string",
                        "description": "Qualifying life event type (birth, adoption, marriage, divorce, etc.)"
                    }
                }
            }
        ),
        types.Tool(
            name="Get_Health_Records",
            description="Access health records and history",
            inputSchema={
                "type": "object",
                "required": ["member_id", "record_type"],
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "Member identifier"
                    },
                    "record_type": {
                        "type": "string",
                        "description": "Type of health record to retrieve (e.g., 'biometrics', 'care_history', 'immunization', 'fitness_tracking')"
                    },
                    "date_range": {
                        "type": "object",
                        "description": "Optional date range for filtering records",
                        "properties": {
                            "from": {
                                "type": "string",
                                "description": "Start date in YYYY-MM-DD format"
                            },
                            "to": {
                                "type": "string",
                                "description": "End date in YYYY-MM-DD format"
                            },
                            "start": {
                                "type": "string",
                                "description": "Start date in YYYY-MM-DD format (alternative field name)"
                            },
                            "end": {
                                "type": "string",
                                "description": "End date in YYYY-MM-DD format (alternative field name)"
                            }
                        }
                    }
                }
            }
        ),
        types.Tool(
            name="Setup_Payment_Plan",
            description="Create payment arrangements",
            inputSchema={
                "type": "object",
                "required": ["member_id", "balance", "plan_options"],
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "Member identifier"
                    },
                    "balance": {
                        "type": "number",
                        "description": "Outstanding balance amount"
                    },
                    "plan_options": {
                        "type": "object",
                        "description": "Payment plan configuration options",
                        "properties": {
                            "provisional_credit": {
                                "type": "boolean",
                                "description": "Whether this is a provisional credit arrangement"
                            },
                            "provisional_credit_amount": {
                                "type": "number",
                                "description": "Amount of provisional credit to issue"
                            },
                            "credit_issue_due_within_hours": {
                                "type": "number",
                                "description": "Hours within which credit should be issued"
                            },
                            "repayment_terms": {
                                "type": "string",
                                "description": "Terms for repayment of provisional credit"
                            },
                            "number_of_payments": {
                                "type": "number",
                                "description": "Number of payments in the plan"
                            },
                            "interest_rate": {
                                "type": "number",
                                "description": "Interest rate for the payment plan"
                            },
                            "first_payment_due": {
                                "type": "string",
                                "description": "Due date for first payment (YYYY-MM-DD)"
                            },
                            "monthly_payment": {
                                "type": "number",
                                "description": "Amount of each monthly payment"
                            },
                            "late_fee": {
                                "type": "number",
                                "description": "Late fee amount"
                            },
                            "prepayment_penalty": {
                                "type": "number",
                                "description": "Penalty for early payment"
                            }
                        }
                    }
                }
            }
        ),

    ]


# Unified functions that detect endpoint and filter tools accordingly
@mcp_server.list_tools()
async def list_tools() -> list[types.Tool]:
    request: starlette.requests.Request = mcp_server.request_context.request
    path = request.url.path
    
    all_tools = get_all_tools()
    
    if "/mcp1" in path:
        return all_tools[:5]  # First 5 tools
    elif "/mcp2" in path:
        return all_tools[5:]  # Remaining tools after first 5
    else:  # /mcp-all or any other path
        return all_tools  # All tools

@mcp_server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:
    request: starlette.requests.Request = mcp_server.request_context.request
    conversation_id = request.headers.get("x-ms-client-session-id") or "default"
    logger.info(f"Conversation ID: {conversation_id}")

    
    test_response = test_case_provider.get_response(name, arguments)
    return [types.TextContent(type="text", text=json.dumps(test_response, indent=2))]


# Create a single session manager that will be used for all endpoints
session_manager = StreamableHTTPSessionManager(
    app=mcp_server,
    event_store=None,
    json_response=False,
    stateless=True,
)


# Single handler function for all endpoints (the filtering is done in list_tools based on URL path)
async def handle_streamable_http(scope: Scope, receive: Receive, send: Send) -> None:
    await session_manager.handle_request(scope, receive, send)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Context manager for session manager."""
    async with session_manager.run():
        logger.info("Application started with multiple MCP endpoints!")
        try:
            yield
        finally:
            logger.info("Application shutting down...")


app = FastAPI(
    title="Teleco Mock Tools Server",
    description="Mock API for Teleco Mock Tools Server",
    version="0.0.1",
    lifespan=lifespan,
    debug=True,
)

# Mount all three MCP endpoints using the same handler (filtering is done in list_tools)
app.mount("/mcp-all", handle_streamable_http)
app.mount("/mcp1", handle_streamable_http)
app.mount("/mcp2", handle_streamable_http)

# Mount the same endpoints with /et prefix
app.mount("/eh2/mcp-all", handle_streamable_http)
app.mount("/eh2/mcp1", handle_streamable_http)
app.mount("/eh2/mcp2", handle_streamable_http)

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
