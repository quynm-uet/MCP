#!/bin/bash

# IMPORTANT: When making requests to the prod server via curl:
# - Use ONLY valid curl commands
# - No extra characters - no echo, &&, ;, grep, wc, formatting, hints or explanations
# - Just curl commands
# - Do not create test files

# Parse command line arguments
ENABLE_LOGGING=false
for arg in "$@"; do
  if [ "$arg" == "--log" ]; then
    ENABLE_LOGGING=true
  fi
done

# Setup logging if enabled
if [ "$ENABLE_LOGGING" = true ]; then
  TIMESTAMP=$(date +%Y-%m-%d_%H-%M-%S)
  LOG_FILE="sandbox_food_store_prod_${TIMESTAMP}.log"
  exec > >(tee "$LOG_FILE") 2>&1
  
  echo "============================================"
  echo "Test started at: $(date)"
  echo "Logging to: $LOG_FILE"
  echo "============================================"
  echo ""
fi

# Production URL
PROD_URL="https://external-mock-mcp.toloka.cloud"

echo "Health check"
curl -s $PROD_URL/health


# Sandbox API without data patch
curl -s -X POST "$PROD_URL/sandbox-food-store-v1/sandbox/init?sandbox_session_id=food-store-sandbox-001" \
  -H "Content-Type: application/json" \
  -d '{"conversation_id": "food-store-conv-001"}'


# Sandbox API with data patch
curl -s -X POST "$PROD_URL/sandbox-food-store-v1/sandbox/init?sandbox_session_id=food-store-sandbox-002" \
  -H "Content-Type: application/json" \
  -d '{
    "conversation_id": "food-store-conv-002",
    "data_patch": {
      "employees": [
        {
          "employee_id": "999",
          "first_name": "Test",
          "last_name": "Employee",
          "email": "test.employee@foodstore.com",
          "store_id": "ST-1001",
          "department": "Produce",
          "position": "Department Manager",
          "employment_status": "Active",
          "hire_date": "2024-01-01",
          "phone": "+1-555-1234"
        }
      ]
    }
  }'


echo "=== Get Database by Conversation ID #1 ==="
curl -s "$PROD_URL/sandbox-food-store-v1/get-database-by-conversation-id?conversation_id=food-store-conv-001"


echo "=== Generate Data Patch (correct params) ==="
GENERATED_RESPONSE=$(curl -s -X POST "$PROD_URL/sandbox-food-store-v1/sandbox/generate_data_patch" \
  -H "Content-Type: application/json" \
  -d '{
    "domain": "sandbox_food_store_v1",
    "query": "Create a refrigeration failure case with temperature deviation and work order"
  }')

echo "$GENERATED_RESPONSE"

DATA_PATCH=$(echo "$GENERATED_RESPONSE" | jq -c '.data_patch')


echo "=== Apply Generated Data Patch to Sandbox ==="
curl -s -X POST "$PROD_URL/sandbox-food-store-v1/sandbox/init?sandbox_session_id=food-store-sandbox-with-patch" \
  -H "Content-Type: application/json" \
  -d "{
    \"conversation_id\": \"food-store-conv-with-patch\",
    \"data_patch\": $DATA_PATCH
  }"


echo "=== Verify Sandbox with Applied Patch ==="
curl -s "$PROD_URL/sandbox-food-store-v1/sandbox/food-store-sandbox-with-patch"


# MCP API initialize session
CONV_ID="mcp-food-store-$(date +%s)" && echo "" && echo "=== Step 1: Initialize session ===" 
curl -s -X POST "$PROD_URL/sandbox-food-store-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {
      "protocolVersion": "2024-11-05",
      "capabilities": {},
      "clientInfo": {
        "name": "test-client",
        "version": "1.0.0"
      }
    }
  }'


# List available tools
echo "[2] Listing available tools..." 
curl -s -X POST "$PROD_URL/sandbox-food-store-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 2,
    "method": "tools/list",
    "params": {}
  }'


# Get store details
echo "[3] Getting store details..."
curl -s -X POST "$PROD_URL/sandbox-food-store-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 3,
    "method": "tools/call",
    "params": {
      "name": "store_lookup",
      "arguments": {
        "store_id": "ST-1001"
      }
    }
  }'


# Get employee information
echo "[4] Getting employee information..."
curl -s -X POST "$PROD_URL/sandbox-food-store-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 4,
    "method": "tools/call",
    "params": {
      "name": "employee_lookup",
      "arguments": {
        "employee_id": "EMP-20001"
      }
    }
  }'


# Check Kronos employee schedule
echo "[5] Checking employee schedule..."
curl -s -X POST "$PROD_URL/sandbox-food-store-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 5,
    "method": "tools/call",
    "params": {
      "name": "kronos_api_get_employee_schedule",
      "arguments": {
        "employee_id": "EMP-20001",
        "date": "2024-12-19"
      }
    }
  }'


# Get SAP inventory
echo "[6] Getting store inventory..."
curl -s -X POST "$PROD_URL/sandbox-food-store-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 6,
    "method": "tools/call",
    "params": {
      "name": "sap_api_get_store_inventory",
      "arguments": {
        "store_id": "ST-1001",
        "department": "Produce"
      }
    }
  }'


# Check temperature log
echo "[7] Getting temperature log..."
curl -s -X POST "$PROD_URL/sandbox-food-store-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 7,
    "method": "tools/call",
    "params": {
      "name": "food_safety_api_get_temperature_log",
      "arguments": {
        "store_id": "ST-1001",
        "unit_id": "COOLER-001"
      }
    }
  }'


# Create ServiceChannel work order
echo "[8] Creating ServiceChannel work order..."
curl -s -X POST "$PROD_URL/sandbox-food-store-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 8,
    "method": "tools/call",
    "params": {
      "name": "servicechannel_api_create_work_order",
      "arguments": {
        "store_id": "ST-1001",
        "category": "HVAC",
        "priority": "HIGH",
        "description": "Walk-in cooler temperature rising above 40°F",
        "caller_name": "Mike Johnson",
        "caller_phone": "+1-555-0101"
      }
    }
  }'


# Get asset details
echo "[9] Getting asset details..."
curl -s -X POST "$PROD_URL/sandbox-food-store-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 9,
    "method": "tools/call",
    "params": {
      "name": "asset_api_get_asset_details",
      "arguments": {
        "asset_id": "COOLER-001"
      }
    }
  }'


# Check NCR terminal status
echo "[10] Checking NCR terminal status..."
curl -s -X POST "$PROD_URL/sandbox-food-store-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 10,
    "method": "tools/call",
    "params": {
      "name": "ncr_api_get_terminal_status",
      "arguments": {
        "store_id": "ST-1001",
        "terminal_id": "POS-001"
      }
    }
  }'


# Create approval request
echo "[11] Creating approval request..."
curl -s -X POST "$PROD_URL/sandbox-food-store-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 11,
    "method": "tools/call",
    "params": {
      "name": "approval_api_create_approval_request",
      "arguments": {
        "request_type": "EMERGENCY_REPAIR",
        "store_id": "ST-1001",
        "requestor_id": "EMP-20001",
        "amount": 2500.00,
        "description": "Emergency cooler compressor replacement",
        "urgency": "HIGH"
      }
    }
  }'


# Check Salesforce cases
echo "[12] Checking open cases..."
curl -s -X POST "$PROD_URL/sandbox-food-store-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 12,
    "method": "tools/call",
    "params": {
      "name": "check_open_cases",
      "arguments": {
        "store_id": "ST-1001"
      }
    }
  }'


# Get Meraki network status
echo "[13] Getting Meraki network status..."
curl -s -X POST "$PROD_URL/sandbox-food-store-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 13,
    "method": "tools/call",
    "params": {
      "name": "meraki_api_get_network_status",
      "arguments": {
        "store_id": "ST-1001"
      }
    }
  }'


# Get Workday employee information
echo "[14] Getting Workday employee information..."
curl -s -X POST "$PROD_URL/sandbox-food-store-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 14,
    "method": "tools/call",
    "params": {
      "name": "workday_api_get_employee",
      "arguments": {
        "employee_email": "mike.johnson@foodstore.com"
      }
    }
  }'


# Search Knowledge Base
echo "[15] Searching Knowledge Base..."
curl -s -X POST "$PROD_URL/sandbox-food-store-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 15,
    "method": "tools/call",
    "params": {
      "name": "knowledge_base_search_policy",
      "arguments": {
        "query": "refrigeration failure procedure"
      }
    }
  }'


# Get vendor for HVAC service
echo "[16] Getting vendors for HVAC service..."
curl -s -X POST "$PROD_URL/sandbox-food-store-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 16,
    "method": "tools/call",
    "params": {
      "name": "servicechannel_api_get_vendors_for_service",
      "arguments": {
        "store_id": "ST-1001",
        "service_category": "HVAC"
      }
    }
  }'


# Create emergency SAP order
echo "[17] Creating emergency SAP order..."
curl -s -X POST "$PROD_URL/sandbox-food-store-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 17,
    "method": "tools/call",
    "params": {
      "name": "sap_api_create_emergency_order",
      "arguments": {
        "store_id": "ST-1001",
        "product_id": "PROD-1001",
        "quantity": 50,
        "reason": "Stock depletion due to cooler failure"
      }
    }
  }'


# Submit time correction in Kronos
echo "[18] Submitting time correction..."
curl -s -X POST "$PROD_URL/sandbox-food-store-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 18,
    "method": "tools/call",
    "params": {
      "name": "kronos_api_submit_time_correction",
      "arguments": {
        "employee_id": "EMP-20001",
        "correction_date": "2024-12-18",
        "correction_type": "MISSED_PUNCH",
        "original_time": "17:00",
        "corrected_time": "17:30",
        "reason": "Forgot to clock out while helping customer"
      }
    }
  }'


# Create safety incident report
echo "[19] Creating safety incident report..."
curl -s -X POST "$PROD_URL/sandbox-food-store-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 19,
    "method": "tools/call",
    "params": {
      "name": "safety_api_create_incident_report",
      "arguments": {
        "store_id": "ST-1001",
        "employee_id": "EMP-20001",
        "incident_type": "SLIP_AND_FALL",
        "severity": "MINOR",
        "description": "Slipped on wet floor in produce section",
        "location": "Produce Department",
        "witness_ids": ["EMP-20002"]
      }
    }
  }'


# Get repair cost estimate
echo "[20] Getting repair cost estimate..."
curl -s -X POST "$PROD_URL/sandbox-food-store-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 20,
    "method": "tools/call",
    "params": {
      "name": "cost_api_get_repair_estimate",
      "arguments": {
        "asset_id": "COOLER-001",
        "issue_description": "Compressor failure"
      }
    }
  }'


echo "=== List all domains ==="
curl -s "$PROD_URL/v1/agentic-rlgym/domains"


echo "=== Get sandbox metadata ==="
curl -s "$PROD_URL/sandbox-food-store-v1/sandbox/metadata"


echo "=== Get sandbox state by session ID ==="
curl -s "$PROD_URL/sandbox-food-store-v1/sandbox/food-store-sandbox-001"


if [ "$ENABLE_LOGGING" = true ]; then
  echo ""
  echo "============================================"
  echo "Test completed at: $(date)"
  echo "Results saved to: $LOG_FILE"
  echo "============================================"
fi

