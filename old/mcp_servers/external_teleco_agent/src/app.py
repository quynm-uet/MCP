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

# Custom response provider for Query_Usage_DataMetrics with synonym support
def query_usage_datametrics_response_provider(parameters: dict, tool_responses: list) -> dict | None:
    """
    Custom response provider for Query_Usage_DataMetrics that handles synonyms for period parameter.
    Supports period parameter synonyms: MTD/current_month, YTD/current_year
    """
    # Define parameter synonyms for flexible matching
    parameter_synonyms = {
        'period': {
            'MTD': ['MTD', 'current_month'],
            'YTD': ['YTD', 'current_year'],
            'current_month': ['MTD', 'current_month'],
            'current_year': ['YTD', 'current_year']
        }
    }
    
    def parameters_match(actual_params: dict, test_params: dict) -> bool:
        for key, test_value in test_params.items():
            actual_value = actual_params.get(key)

            # Handle None values in test cases
            if test_value is None and actual_value is None:
                continue
            elif test_value is None and actual_value is not None:
                continue
            elif test_value is not None and actual_value is None:
                return False
            elif actual_value != test_value:
                # Check for parameter synonyms before rejecting
                if key in parameter_synonyms and test_value in parameter_synonyms[key]:
                    accepted_values = parameter_synonyms[key][test_value]
                    if actual_value not in accepted_values:
                        return False
                else:
                    return False
        return True
    
    # Find matching response using custom parameter matching
    for response_data in tool_responses:
        if parameters_match(parameters, response_data.parameters):
            logger.info(f"Found parameter match in test case {response_data.test_case_id}")
            return response_data.response
    
    return None


# Custom response provider for Get_Catalog_AddOns with optional filtering
def get_catalog_addons_response_provider(parameters: dict, tool_responses: list) -> dict | None:
    """
    Custom response provider for Get_Catalog_AddOns that handles optional name and category parameters.
    If name and/or category are omitted, returns all matching service_type entries.
    """
    service_type = parameters.get("service_type")
    name = parameters.get("name")
    category = parameters.get("category")
    
    # Collect all services from matching responses
    all_services = []
    
    for response_data in tool_responses:
        test_params = response_data.parameters
        
        # Must match service_type exactly
        if test_params.get("service_type") != service_type:
            continue
            
        # If name is provided, check if it matches
        if name is not None:
            test_name = test_params.get("name")
            if test_name != name:
                continue
        
        # If category is provided, check if it matches 
        if category is not None:
            test_category = test_params.get("category")
            if test_category != category:
                continue
        
        # If we get here, this response matches our criteria
        services = response_data.response.get("services", [])
        all_services.extend(services)
        
        logger.info(f"Found matching services in test case {response_data.test_case_id}")
    
    if all_services:
        return {"services": all_services}
    
    return None


# Custom response provider for Update_Account_Services with optional effective_date
def update_account_services_response_provider(parameters: dict, tool_responses: list) -> dict | None:
    """
    Custom response provider for Update_Account_Services that handles optional effective_date parameter.
    If effective_date is not provided, returns the first matching response based on other required fields.
    """
    account_id = parameters.get("account_id")
    action = parameters.get("action")
    service_id = parameters.get("service_id")
    effective_date = parameters.get("effective_date")
    
    for response_data in tool_responses:
        test_params = response_data.parameters
        
        # Must match required fields exactly
        if (test_params.get("account_id") != account_id or
            test_params.get("action") != action or
            test_params.get("service_id") != service_id):
            continue
    
        
        # If we get here, this response matches our criteria
        logger.info(f"Found parameter match in test case {response_data.test_case_id}")
        return response_data.response
    
    return None


# Custom response provider for Query_Network_Coverage with optional coordinates and network_type
def query_network_coverage_response_provider(parameters: dict, tool_responses: list) -> dict | None:
    """
    Custom response provider for Query_Network_Coverage that handles optional lat, lng, and network_type parameters.
    Address is required and must match using fuzzy matching. Optional parameters are matched if provided.
    Selects the best match based on highest address quality score.
    """
    address = parameters.get("address")
    lat = parameters.get("lat")
    lng = parameters.get("lng")
    network_type = parameters.get("network_type")
    
    # Collect all matching responses with their match quality
    matching_responses = []
    
    for response_data in tool_responses:
        test_params = response_data.parameters
        test_case_id = response_data.test_case_id
        
        # Must match required address field using fuzzy matching
        test_address = test_params.get("address")
        if not address or not test_address:
            continue
            
        # Get address match quality
        address_quality = fuzzy_address_match(address, test_address)
        
        # Skip if no address match (quality 0)
        if address_quality == 0.0:
            continue
        
        # If lat is provided in request, it must match test case
        if lat is not None:
            test_lat = test_params.get("lat")
            if test_lat != lat:
                continue
        
        # If lng is provided in request, it must match test case
        if lng is not None:
            test_lng = test_params.get("lng")
            if test_lng != lng:
                continue
        
        # If network_type is provided in request, it must match test case
        if network_type is not None:
            test_network_type = test_params.get("network_type")
            if test_network_type != network_type:
                continue
        
        # If we get here, this response matches our criteria
        matching_responses.append({
            'response_data': response_data,
            'address_quality': address_quality,
            'test_case_id': test_case_id
        })
    
    # Sort matches by quality (descending), then by test case ID
    if matching_responses:
        matching_responses.sort(key=lambda x: (-x['address_quality'], x['test_case_id']))
        
        # Log top 3 matches for debugging
        top_matches = matching_responses[:3]
        logger.info(f"Query_Network_Coverage found {len(matching_responses)} matches for address '{address}'. Top 3:")
        for i, match in enumerate(top_matches, 1):
            logger.info(f"  {i}. {match['test_case_id']} (quality: {match['address_quality']:.2f})")
        
        best_match = matching_responses[0]
        return best_match['response_data'].response
    
    return None


# Custom response provider for Query_Store_Locations with optional parameters and fuzzy area matching
def query_store_locations_response_provider(parameters: dict, tool_responses: list) -> dict | None:
    """
    Custom response provider for Query_Store_Locations that handles optional radius_miles and services parameters.
    Uses fuzzy matching for area parameter and case-insensitive matching for city parameter.
    Selects the best match based on highest area match quality score.
    """
    area = parameters.get("area")
    city = parameters.get("city")
    radius_miles = parameters.get("radius_miles")
    services = parameters.get("services")
    
    # Collect all matching responses with their match quality
    matching_responses = []
    
    for response_data in tool_responses:
        test_params = response_data.parameters
        test_case_id = response_data.test_case_id
        
        # Must match required fields
        test_area = test_params.get("area")
        test_city = test_params.get("city")
        
        # Default area quality (perfect match if no area specified)
        area_quality = 1.0
        
        # Fuzzy matching for area
        if area is not None and test_area is not None:
            area_quality = fuzzy_address_match(area, test_area)
            # Skip if no area match (quality 0)
            if area_quality == 0.0:
                continue
        elif area != test_area:  # Handle None cases - both must be None
            continue
            
        # Case-insensitive comparison for city
        if city is not None and test_city is not None:
            if city.lower() != test_city.lower():
                continue
        elif city != test_city:  # Handle None cases
            continue
        
        # # Handle optional radius_miles parameter
        # test_radius = test_params.get("radius_miles")
        # if radius_miles is not None:
        #     # If radius_miles is provided in request, it must match test case
        #     if test_radius != radius_miles:
        #         continue
        # # If radius_miles is not provided in request, any test case value (including null) is acceptable
        
        # # Handle optional services parameter
        # test_services = test_params.get("services")
        # if services is not None:
        #     # If services is provided in request, it must match test case
        #     if test_services != services:
        #         continue
        # # If services is not provided in request, any test case value (including []) is acceptable
        
        # If we get here, this response matches our criteria
        matching_responses.append({
            'response_data': response_data,
            'area_quality': area_quality,
            'test_case_id': test_case_id
        })
    
    # Sort matches by quality (descending), then by test case ID
    if matching_responses:
        matching_responses.sort(key=lambda x: (-x['area_quality'], x['test_case_id']))
        
        # Log top 3 matches for debugging
        top_matches = matching_responses[:3]
        logger.info(f"Query_Store_Locations found {len(matching_responses)} matches for area '{area}'. Top 3:")
        for i, match in enumerate(top_matches, 1):
            logger.info(f"  {i}. {match['test_case_id']} (quality: {match['area_quality']:.2f})")
        
        best_match = matching_responses[0]
        return best_match['response_data'].response
    
    return None


# Custom response provider for Create_Appointment_Booking with flexible date matching
def create_appointment_booking_response_provider(parameters: dict, tool_responses: list) -> dict | None:
    """
    Custom response provider for Create_Appointment_Booking that allows flexible date matching.
    The date parameter can be dynamic (e.g., "tomorrow" could be any date).
    """
    store_id = parameters.get("store_id")
    time_preference = parameters.get("time_preference")
    service_type = parameters.get("service_type")
    customer_id = parameters.get("customer_id")
    
    for response_data in tool_responses:
        test_params = response_data.parameters
        
        # Handle special 'current_user' case for customer_id
        if customer_id == "current_user":
            # If the agent uses "current_user", we accept any customer_id from the test case
            pass
        elif test_params.get("customer_id") != customer_id:
            continue

        # Must match other required fields exactly
        if (test_params.get("store_id") != store_id or
            test_params.get("service_type") != service_type):
            continue
        
        # Date can be flexible - we don't require exact match
        # This allows "tomorrow" to work regardless of the actual date
        
        # If we get here, this response matches our criteria
        logger.info(f"Found parameter match in test case {response_data.test_case_id} (flexible date matching)")
        return response_data.response
    
    return None


# Custom response provider for Schedule_Service_Change with flexible date matching
def schedule_service_change_response_provider(parameters: dict, tool_responses: list) -> dict | None:
    """
    Custom response provider for Schedule_Service_Change that ignores effective_date for matching.
    Matches on account_id, change_type, and services only, allowing flexible date handling.
    """
    account_id = parameters.get("account_id")
    change_type = parameters.get("change_type")
    services = parameters.get("services")
    
    for response_data in tool_responses:
        test_params = response_data.parameters
        
        # Must match required fields exactly (except effective_date)
        if (test_params.get("account_id") != account_id or
            test_params.get("change_type") != change_type or
            test_params.get("services") != services):
            continue
        
        # If we get here, this response matches our criteria (ignoring effective_date)
        logger.info(f"Found parameter match in test case {response_data.test_case_id} (flexible date matching)")
        return response_data.response
    
    return None


# Custom response provider for Generate_eSIM_Profile with proper null handling for failure cases
def generate_esim_profile_response_provider(parameters: dict, tool_responses: list) -> dict | None:
    """
    Custom response provider for Generate_eSIM_Profile that handles null values in failure scenarios.
    For failure cases (like TC-036), null values in output fields are valid and indicate service unavailability.
    """
    account_id = parameters.get("account_id")
    device_eid = parameters.get("device_eid")
    plan_id = parameters.get("plan_id")
    iccid = parameters.get("iccid")
    
    for response_data in tool_responses:
        test_params = response_data.parameters
        
        # Must match required fields exactly
        if (test_params.get("account_id") != account_id or
            test_params.get("device_eid") != device_eid or
            test_params.get("plan_id") != plan_id):
            continue
        
        # Handle optional ICCID parameter - match if both are None or both have same value
        test_iccid = test_params.get("iccid")
        if iccid != test_iccid:
            continue
        
        # If we get here, this response matches our criteria
        # Note: response may contain null values in failure cases (e.g., TC-036)
        logger.info(f"Found parameter match in test case {response_data.test_case_id}")
        return response_data.response
    
    return None


# Custom response provider for Execute_Network_Diagnostics with fallback to available tests
def execute_network_diagnostics_response_provider(parameters: dict, tool_responses: list) -> dict | None:
    """
    Custom response provider for Execute_Network_Diagnostics that returns available test types
    when the specific test type is not found for a device ID.
    Uses quality-based matching for location addresses when provided.
    """
    device_id = parameters.get("device_id")
    test_type = parameters.get("test_type")
    location = parameters.get("location")
    
    # Collect matching responses with their quality scores
    matching_responses = []
    
    for response_data in tool_responses:
        test_params = response_data.parameters
        test_case_id = response_data.test_case_id
        
        # Must match device_id and test_type exactly
        if (test_params.get("device_id") != device_id or
            test_params.get("test_type") != test_type):
            continue
        
        # Default location quality (perfect match if no location specified)
        location_quality = 1.0
        
        # Check location match if provided using fuzzy matching for address
        if location is not None:
            test_location = test_params.get("location")
            if test_location != location:
                # Try fuzzy matching if both locations have address fields
                if (isinstance(location, dict) and isinstance(test_location, dict) and
                    "address" in location and "address" in test_location):
                    location_quality = fuzzy_address_match(location["address"], test_location["address"])
                    if location_quality == 0.0:
                        continue
                else:
                    continue
        
        # If we get here, this response matches our criteria
        matching_responses.append({
            'response_data': response_data,
            'location_quality': location_quality,
            'test_case_id': test_case_id
        })
    
    # Sort matches by location quality (descending), then by test case ID
    if matching_responses:
        matching_responses.sort(key=lambda x: (-x['location_quality'], x['test_case_id']))
        
        best_match = matching_responses[0]
        logger.info(f"Execute_Network_Diagnostics found match in test case {best_match['test_case_id']} (location quality: {best_match['location_quality']:.2f})")
        return best_match['response_data'].response
    
    # If no exact match found, collect available test types for this device_id
    available_tests = set()
    device_found = False
    
    for response_data in tool_responses:
        test_params = response_data.parameters
        
        # Look for responses with matching device_id
        if test_params.get("device_id") == device_id:
            device_found = True
            available_test_type = test_params.get("test_type")
            if available_test_type:
                available_tests.add(available_test_type)
    
    # If device was found but test_type wasn't available, return available tests
    if device_found and available_tests:
        logger.info(f"Test type '{test_type}' not found for device '{device_id}'. Returning available tests: {list(available_tests)}")
        return {
            "error": f"Test type '{test_type}' not available for device '{device_id}'",
            "available_tests": sorted(list(available_tests)),
            "device_id": device_id
        }
    
    return None


# Custom response provider for Get_Device_Status that ignores optional device_id
def get_device_status_response_provider(parameters: dict, tool_responses: list) -> dict | None:
    """
    Custom response provider for Get_Device_Status that ignores the optional device_id parameter.
    Matches only on required fields: imei and check_type.
    """
    imei = parameters.get("imei")
    check_type = parameters.get("check_type")
    
    for response_data in tool_responses:
        test_params = response_data.parameters
        
        # Must match required fields exactly
        if (test_params.get("imei") != imei or
            test_params.get("check_type") != check_type):
            continue
        
        # Ignore device_id - don't check it at all
        # This allows any value (or no value) for device_id to match
        
        # If we get here, this response matches our criteria
        logger.info(f"Found parameter match in test case {response_data.test_case_id} (ignoring device_id)")
        return response_data.response
    
    return None


# Custom response provider for Check_Device_Protection that ignores the claim_check parameter
def check_device_protection_response_provider(parameters: dict, tool_responses: list) -> dict | None:
    """
    Custom response provider for Check_Device_Protection that ignores the claim_check parameter.
    Matches only on required fields: device_id and damage_type.
    """
    device_id = parameters.get("device_id")
    damage_type = parameters.get("damage_type")
    
    for response_data in tool_responses:
        test_params = response_data.parameters
        
        # Must match required fields exactly
        if (test_params.get("device_id") != device_id or
            test_params.get("damage_type") != damage_type):
            continue
        
        # Ignore claim_check - don't check it at all
        
        # If we get here, this response matches our criteria
        logger.info(f"Found parameter match in test case {response_data.test_case_id} (ignoring claim_check)")
        return response_data.response
    
    return None


# Custom response provider for Process_Charge_Reversal that ignores reason, amount, and charge_type
def process_charge_reversal_response_provider(parameters: dict, tool_responses: list) -> dict | None:
    """
    Custom response provider for Process_Charge_Reversal that ignores reason, amount, and charge_type parameters.
    Matches only on required field: transaction_id.
    """
    transaction_id = parameters.get("transaction_id")
    
    for response_data in tool_responses:
        test_params = response_data.parameters
        
        # Must match transaction_id exactly
        if test_params.get("transaction_id") != transaction_id:
            continue
        
        # Ignore reason, amount, and charge_type - don't check them at all
        
        # If we get here, this response matches our criteria
        logger.info(f"Found parameter match in test case {response_data.test_case_id} (ignoring reason, amount, charge_type)")
        return response_data.response
    
    return None


# Custom response provider for Initiate_Callback_Request that ignores optional reason parameter
def initiate_callback_request_response_provider(parameters: dict, tool_responses: list) -> dict | None:
    """
    Custom response provider for Initiate_Callback_Request that ignores the optional reason parameter.
    Matches only on required fields: customer_id, channel, and time_preference.
    """
    customer_id = parameters.get("customer_id")
    channel = parameters.get("channel")
    time_preference = parameters.get("time_preference")
    
    for response_data in tool_responses:
        test_params = response_data.parameters
        
        # Must match required fields exactly
        if (test_params.get("customer_id") != customer_id or
            test_params.get("channel") != channel or
            test_params.get("time_preference") != time_preference):
            continue
        
        # Ignore reason - don't check it at all since it's optional
        
        # If we get here, this response matches our criteria
        logger.info(f"Found parameter match in test case {response_data.test_case_id} (ignoring optional reason)")
        return response_data.response
    
    return None


# Custom response provider for Query_Support_History that only checks account_id
def query_support_history_response_provider(parameters: dict, tool_responses: list) -> dict | None:
    """
    Custom response provider for Query_Support_History that only checks account_id parameter.
    Ignores channel and date_range parameters for flexible matching.
    """
    account_id = parameters.get("account_id")
    
    for response_data in tool_responses:
        test_params = response_data.parameters
        
        # Must match account_id exactly
        if test_params.get("account_id") != account_id:
            continue
        
        # Ignore channel and date_range parameters for flexible matching
        
        # If we get here, this response matches our criteria
        logger.info(f"Found parameter match in test case {response_data.test_case_id} (account_id only)")
        return response_data.response
    
    return None


# Initialize test case data providers
test_cases_dir = os.path.join(os.path.dirname(__file__), "..", "test_cases")
test_case_loader = TestCaseLoader(test_cases_dir)

# Create response provider map
response_provider_map = {
    "Query_Usage_DataMetrics": query_usage_datametrics_response_provider,
    "Get_Catalog_AddOns": get_catalog_addons_response_provider,
    "Update_Account_Services": update_account_services_response_provider,
    "Query_Network_Coverage": query_network_coverage_response_provider,
    "Query_Store_Locations": query_store_locations_response_provider,
    "Create_Appointment_Booking": create_appointment_booking_response_provider,
    "Execute_Network_Diagnostics": execute_network_diagnostics_response_provider,
    "Generate_eSIM_Profile": generate_esim_profile_response_provider,
    "Schedule_Service_Change": schedule_service_change_response_provider,
    "Get_Device_Status": get_device_status_response_provider,
    "Check_Device_Protection": check_device_protection_response_provider,
    "Process_Charge_Reversal": process_charge_reversal_response_provider,
    "Initiate_Callback_Request": initiate_callback_request_response_provider,
    "Query_Support_History": query_support_history_response_provider,
}

test_case_provider = TestCaseResponseProvider(test_case_loader, response_provider_map)

# Create a single MCP server instance that will handle all endpoints with filtering
mcp_server = Server(name="teleco-mock-tools-server")


def validate_check_port_eligibility_input(arguments: dict) -> None:
    """Validate input parameters for Check_Port_Eligibility tool"""
    phone_number = arguments.get("phone_number", "")
    current_carrier = arguments.get("current_carrier", "")
    account_number = arguments.get("account_number", "")
    
    # Validate phone number format (E.164)
    if not re.match(r'^\+1[0-9]{10}$', phone_number):
        raise ValueError(f"Phone number must be in E.164 format (+1XXXXXXXXXX), got: {phone_number}")
    
    # Validate carrier code
    if not current_carrier or len(current_carrier) < 2 or len(current_carrier) > 20:
        raise ValueError(f"Current carrier must be 2-20 characters, got: {current_carrier}")
    
    # Validate account number
    if not account_number or len(account_number) < 1 or len(account_number) > 50:
        raise ValueError(f"Account number must be 1-50 characters, got: {account_number}")


def validate_generate_esim_profile_input(arguments: dict) -> None:
    """Validate input parameters for Generate_eSIM_Profile tool"""
    account_id = arguments.get("account_id", "")
    device_eid = arguments.get("device_eid", "")
    plan_id = arguments.get("plan_id", "")
    iccid = arguments.get("iccid")
    
    # Validate account_id
    if not account_id or len(account_id) < 1 or len(account_id) > 100:
        raise ValueError(f"Account ID must be 1-100 characters, got: {account_id}")
    
    # Validate device_eid format (should be numeric and 20 or 32 digits for eSIM EID)
    if not device_eid or not re.match(r'^[0-9]{20}$|^[0-9]{32}$', device_eid):
        raise ValueError(f"Device EID must be 20 or 32 digits, got: {device_eid}")
    
    # Validate plan_id
    if not plan_id or len(plan_id) < 1 or len(plan_id) > 100:
        raise ValueError(f"Plan ID must be 1-100 characters, got: {plan_id}")
    
    # Validate optional ICCID format (should be numeric and 19-20 digits if provided)
    if iccid is not None and not re.match(r'^[0-9]{19,20}$', iccid):
        raise ValueError(f"ICCID must be 19-20 digits when provided, got: {iccid}")


def validate_execute_network_diagnostics_input(arguments: dict) -> None:
    """Validate input parameters for Execute_Network_Diagnostics tool"""
    device_id = arguments.get("device_id", "")
    test_type = arguments.get("test_type", "")
    
    # Validate device_id
    if not device_id or not device_id.strip():
        raise ValueError("Device ID is required and cannot be empty")
    
    if len(device_id) < 1 or len(device_id) > 100:
        raise ValueError(f"Device ID must be 1-100 characters, got: {device_id}")
    
    # Validate test_type
    valid_test_types = ["apn_settings", "signal", "speed"]
    if not test_type or test_type not in valid_test_types:
        raise ValueError(f"Test type must be one of {valid_test_types}, got: {test_type}")





# Master function that returns all available tools
def get_all_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="Check_Port_Eligibility",
            description="Checks if a phone number is eligible to be ported from the current carrier",
            inputSchema={
                "type": "object",
                "required": ["phone_number", "current_carrier", "account_number"],
                "properties": {
                    "phone_number": {
                        "type": "string",
                        "description": "Phone number in E.164 format (+1XXXXXXXXXX)",
                        "pattern": r"^\+1[0-9]{10}$"
                    },
                    "current_carrier": {
                        "type": "string",
                        "description": "Current carrier code (e.g., VZW, VERIZON, ACME)",
                        "minLength": 2,
                        "maxLength": 20
                    },
                    "account_number": {
                        "type": "string",
                        "description": "Account number with current carrier (numeric or alphanumeric)",
                        "minLength": 1,
                        "maxLength": 50
                    }
                }
            }
        ),
        types.Tool(
            name="Get_Billing_CurrentInvoice",
            description="Retrieves the current billing invoice for a customer account. Returns invoice details including itemized charges array with flexible structure supporting various charge types (simple charges, cost center tracking, service periods, transaction metadata, etc.)",
            inputSchema={
                "type": "object",
                "required": ["account_id", "billing_cycle"],
                "properties": {
                    "account_id": {
                        "type": "string",
                        "description": "Customer account identifier"
                    },
                    "billing_cycle": {
                        "type": "string",
                        "description": "Billing cycle to retrieve (e.g., 'current', 'previous')"
                    }
                }
            }
        ),
        types.Tool(
            name="Query_Usage_DataMetrics",
            description="Queries data usage metrics for a customer account",
            inputSchema={
                "type": "object",
                "required": ["account_id", "metric_type", "period"],
                "properties": {
                    "account_id": {
                        "type": "string",
                        "description": "Customer account identifier"
                    },
                    "metric_type": {
                        "type": "string",
                        "description": "Type of usage metric (e.g., 'mobile_data', 'voice', 'sms')"
                    },
                    "period": {
                        "type": "string",
                        "description": "Time period for metrics. Accepted values: 'MTD' (Month to Date) or 'current_month' (synonym for MTD), 'YTD' (Year to Date) or 'current_year' (synonym for YTD), 'cycle', 'daily'"
                    }
                }
            }
        ),
        types.Tool(
            name="Initiate_Callback_Request",
            description="Queue and schedule a callback for the customer via a chosen support channel",
            inputSchema={
                "type": "object",
                "required": ["customer_id", "channel", "time_preference"],
                "properties": {
                    "customer_id": {
                        "type": "string",
                        "description": "Customer identifier"
                    },
                    "channel": {
                        "type": "string",
                        "description": "Support channel (phone|video|virtual_assist)"
                    },
                    "time_preference": {
                        "type": "string",
                        "description": "Time preference (ASAP|scheduled_time)"
                    },
                    "reason": {
                        "type": "string",
                        "description": "Reason for callback (optional)"
                    }
                }
            }
        ),
        types.Tool(
            name="Check_Account_Eligibility",
            description="Verify if a customer account qualifies for plan suspension",
            inputSchema={
                "type": "object",
                "required": ["account_id", "eligibility_type"],
                "properties": {
                    "account_id": {
                        "type": "string",
                        "description": "Customer account identifier"
                    },
                    "eligibility_type": {
                        "type": "string",
                        "description": "Type of eligibility check (military|senior|travel|seasonal|tradein|other)"
                    }
                }
            }
        ),
        types.Tool(
            name="Check_Device_Protection",
            description="Checks device protection coverage and claim eligibility.",
            inputSchema={
                "type": "object",
                "required": ["device_id", "claim_check"],
                "properties": {
                    "device_id": {
                        "type": "string",
                        "description": "The identifier for the device."
                    },
                    "damage_type": {
                        "type": ["string", "null"],
                        "enum": ["liquid", "screen_crack", "lost", "cracked_screen", "water_damage", None],
                        "description": "Optional type of damage reported. Can be null if not applicable."
                    },
                    "claim_check": {
                        "type": "boolean",
                        "description": "Flag to check for claim eligibility."
                    }
                }
            }
        ),
        types.Tool(
            name="Get_Catalog_AddOns",
            description="Retrieve available add-on services, bundles, and plans",
            inputSchema={
                "type": "object",
                "required": ["service_type"],
                "properties": {
                    "service_type": {
                        "type": "string",
                        "enum": ["streaming", "international", "data"],
                        "description": "Type of service (streaming|international|data)"
                    },
                    "name": {
                        "type": "string",
                        "description": "Optional service name filter"
                    },
                    "category": {
                        "type": "string",
                        "description": "Optional service category filter"
                    }
                }
            }
        ),
        types.Tool(
            name="Update_Account_Services",
            description="Add/remove services from customer account",
            inputSchema={
                "type": "object",
                "required": ["account_id", "action", "service_id"],
                "properties": {
                    "account_id": {
                        "type": "string",
                        "description": "Customer account identifier"
                    },
                    "action": {
                        "type": "string",
                        "enum": ["add", "remove", "modify"],
                        "description": "Action to perform (add|remove|modify)"
                    },
                    "service_id": {
                        "type": "string",
                        "description": "Service identifier to be added, removed, or modified."
                    },
                    "effective_date": {
                        "type": "string",
                        "format": "date",
                        "description": "Effective date for the service change (optional)"
                    }
                }
            }
        ),
        types.Tool(
            name="Get_Device_Status",
            description="Retrieves the current status and configuration of a device",
            inputSchema={
                "type": "object",
                "required": ["imei", "check_type"],
                "properties": {
                    "imei": {
                        "type": "string",
                        "description": "Device IMEI number (15 digits)",
                        "pattern": r"^[0-9]{15}$"
                    },
                    "check_type": {
                        "type": "string",
                        "enum": ["data_connection", "settings", "health"],
                        "description": "Type of device check to perform"
                    },
                    "device_id": {
                        "type": "string",
                        "description": "Optional device identifier for additional context"
                    }
                }
            }
        ),
        types.Tool(
            name="Query_Network_Coverage",
            description="Check network coverage for specific location",
            inputSchema={
                "type": "object",
                "required": ["address"],
                "properties": {
                    "address": {
                        "type": "string",
                        "description": "Address description for location"
                    },
                    "lat": {
                        "type": "number",
                        "description": "Optional latitude coordinate"
                    },
                    "lng": {
                        "type": "number",
                        "description": "Optional longitude coordinate"
                    },
                    "network_type": {
                        "type": "string",
                        "enum": ["4G", "5G", "5G_UW"],
                        "description": "Optional network type to check (4G|5G|5G_UW)"
                    }
                }
            }
        ),
        types.Tool(
            name="Execute_Network_Diagnostics",
            description="Run network diagnostic tests on device",
            inputSchema={
                "type": "object",
                "required": ["device_id", "test_type"],
                "properties": {
                    "device_id": {
                        "type": "string",
                        "description": "Device identifier to run diagnostics on"
                    },
                    "test_type": {
                        "type": "string",
                        "enum": ["apn_settings", "signal", "speed"],
                        "description": "Type of diagnostic test to run (apn_settings|signal|speed)"
                    },
                    "location": {
                        "type": "object",
                        "description": "Optional location context for diagnostics",
                        "properties": {
                            "lat": {
                                "type": "number",
                                "description": "Latitude coordinate"
                            },
                            "lng": {
                                "type": "number", 
                                "description": "Longitude coordinate"
                            },
                            "address": {
                                "type": "string",
                                "description": "Address description"
                            }
                        }
                    }
                }
            }
        ),
        types.Tool(
            name="Query_Store_Locations",
            description="Find store locations and details",
            inputSchema={
                "type": "object",
                "required": ["area", "city"],
                "properties": {
                    "area": {
                        "type": "string",
                        "description": "Area or neighborhood to search in"
                    },
                    "city": {
                        "type": "string",
                        "description": "City to search in"
                    },
                    "radius_miles": {
                        "type": "number",
                        "description": "Optional search radius in miles"
                    },
                    "services": {
                        "type": "array",
                        "items": {
                            "type": "string"
                        },
                        "description": "Optional array of services to filter by"
                    }
                }
            }
        ),
        types.Tool(
            name="Create_Appointment_Booking",
            description="Create store appointment reservation",
            inputSchema={
                "type": "object",
                "required": ["store_id", "date", "time_preference", "service_type", "customer_id"],
                "properties": {
                    "store_id": {
                        "type": "string",
                        "description": "Store identifier where the appointment will be booked"
                    },
                    "date": {
                        "type": "string",
                        "description": "Preferred date for the appointment (YYYY-MM-DD format)"
                    },
                    "time_preference": {
                        "type": "string",
                        "description": "Preferred time or time period (e.g., 'morning', '14:30', 'next_available')"
                    },
                    "service_type": {
                        "type": "string",
                        "description": "Type of service needed (e.g., 'Device Service Appointments', 'Device Repairs', 'support', 'technical_assistance', 'language_support_hausa')"
                    },
                    "customer_id": {
                        "type": "string",
                        "description": "Customer identifier (can be 'current_user' for the authenticated user)"
                    }
                }
            }
        ),
        types.Tool(
            name="Generate_eSIM_Profile",
            description="Generate eSIM activation profile for a device. Returns activation code, QR code URL, profile ID, and expiry date. In failure scenarios (e.g., server unavailability), output fields may be null.",
            inputSchema={
                "type": "object",
                "required": ["account_id", "device_eid", "plan_id"],
                "properties": {
                    "account_id": {
                        "type": "string",
                        "description": "Customer account identifier",
                        "minLength": 1,
                        "maxLength": 100
                    },
                    "device_eid": {
                        "type": "string",
                        "description": "Device EID (Embedded Identity Document) - 20 or 32 digit numeric identifier",
                        "pattern": r"^[0-9]{20}$|^[0-9]{32}$"
                    },
                    "plan_id": {
                        "type": "string",
                        "description": "eSIM plan identifier",
                        "minLength": 1,
                        "maxLength": 100
                    },
                    "iccid": {
                        "type": "string",
                        "description": "Optional ICCID (Integrated Circuit Card Identifier) - 19-20 digit numeric identifier",
                        "pattern": r"^[0-9]{19,20}$"
                    }
                }
            }
        ),
        types.Tool(
            name="Query_Order_Status",
            description="Track device/accessory order status and shipment information",
            inputSchema={
                "type": "object",
                "required": ["order_id", "include_tracking"],
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "Order identifier to track"
                    },
                    "customer_id": {
                        "type": "string",
                        "description": "Optional customer identifier for additional context"
                    },
                    "include_tracking": {
                        "type": "boolean",
                        "description": "Whether to include detailed tracking information"
                    }
                }
            }
        ),
        types.Tool(
            name="Schedule_Service_Change",
            description="Schedule future service modifications",
            inputSchema={
                "type": "object",
                "required": ["account_id", "change_type", "effective_date", "services"],
                "properties": {
                    "account_id": {
                        "type": "string",
                        "description": "Customer account identifier"
                    },
                    "change_type": {
                        "type": "string",
                        "description": "Type of service change to schedule (e.g., suspend, reactivate, remove_insurance, cancellation, etc.)"
                    },
                    "effective_date": {
                        "type": "string",
                        "format": "date",
                        "description": "Date when the service change should take effect (YYYY-MM-DD format)"
                    },
                    "services": {
                        "type": "array",
                        "items": {
                            "type": "string"
                        },
                        "description": "Array of services to be modified (can be empty for certain change types)"
                    }
                }
            }
        ),
        types.Tool(
            name="Check_System_Status",
            description="Query operational status of system components or support channels (e.g., chat, voice, network).",
            inputSchema={
                "type": "object",
                "required": ["component"],
                "properties": {
                    "component": {
                        "type": "string",
                        "description": "System component or support channel to check (e.g., chat, voice, network, store, order, billing).",
                        "enum": ["chat", "voice", "network", "store", "order", "billing"]
                    }
                }
            }
        ),
        types.Tool(
            name="Process_Charge_Reversal",
            description="Process billing dispute and reversal for customer charges",
            inputSchema={
                "type": "object",
                "required": ["transaction_id", "amount", "reason", "charge_type"],
                "properties": {
                    "transaction_id": {
                        "type": "string",
                        "description": "Transaction identifier to reverse"
                    },
                    "amount": {
                        "type": "number",
                        "description": "Amount to reverse"
                    },
                    "reason": {
                        "type": "string",
                        "description": "Reason for the charge reversal"
                    },
                    "charge_type": {
                        "type": "string",
                        "description": "Type of charge being reversed (e.g., purchase, service_subscription, premium_sms, deductible)"
                    }
                }
            }
        ),
        types.Tool(
            name="Query_Support_History",
            description="Fetch recent user support interactions (chat, phone, email) for compliance, review, or troubleshooting",
            inputSchema={
                "type": "object",
                "required": ["account_id", "channel", "date_range"],
                "properties": {
                    "account_id": {
                        "type": "string",
                        "description": "Customer account identifier"
                    },
                    "channel": {
                        "type": "string",
                        "enum": ["chat", "phone", "email", "all"],
                        "description": "Support channel to query (chat|phone|email|all)"
                    },
                    "date_range": {
                        "type": "object",
                        "required": ["start", "end"],
                        "properties": {
                            "start": {
                                "type": "string",
                                "format": "date",
                                "description": "Start date for the query range (YYYY-MM-DD)"
                            },
                            "end": {
                                "type": "string",
                                "format": "date",
                                "description": "End date for the query range (YYYY-MM-DD)"
                            }
                        },
                        "description": "Date range for querying support history"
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
        return all_tools[:12]  # First 12 tools
    elif "/mcp2" in path:
        return all_tools[12:]  # Remaining tools after first 12
    else:  # /mcp-all or any other path
        return all_tools  # All tools

@mcp_server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:
    request: starlette.requests.Request = mcp_server.request_context.request
    conversation_id = request.headers.get("x-ms-client-session-id") or "default"
    logger.info(f"Conversation ID: {conversation_id}")
    
    # Add input validation for Check_Port_Eligibility
    if name == "Check_Port_Eligibility":
        try:
            validate_check_port_eligibility_input(arguments)
        except ValueError as e:
            logger.error(f"Input validation failed for {name}: {e}")
            return [types.TextContent(type="text", text=json.dumps({"error": str(e)}, indent=2))]
    
    # Add input validation for Generate_eSIM_Profile
    if name == "Generate_eSIM_Profile":
        try:
            validate_generate_esim_profile_input(arguments)
        except ValueError as e:
            logger.error(f"Input validation failed for {name}: {e}")
            return [types.TextContent(type="text", text=json.dumps({"error": str(e)}, indent=2))]
    
    # Add input validation for Execute_Network_Diagnostics
    if name == "Execute_Network_Diagnostics":
        try:
            validate_execute_network_diagnostics_input(arguments)
        except ValueError as e:
            logger.error(f"Input validation failed for {name}: {e}")
            return [types.TextContent(type="text", text=json.dumps({"error": str(e)}, indent=2))]
    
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
app.mount("/et/mcp-all", handle_streamable_http)
app.mount("/et/mcp1", handle_streamable_http)
app.mount("/et/mcp2", handle_streamable_http)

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
