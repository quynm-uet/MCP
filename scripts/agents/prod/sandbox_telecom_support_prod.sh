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
  LOG_FILE="sandbox_telecom_support_prod_${TIMESTAMP}.log"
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
curl -s -X POST "$PROD_URL/sandbox-telecom-support-v1/sandbox/init?sandbox_session_id=telecom-sandbox-001" \
  -H "Content-Type: application/json" \
  -d '{"conversation_id": "telecom-conv-001"}'


# Sandbox API with data patch
curl -s -X POST "$PROD_URL/sandbox-telecom-support-v1/sandbox/init?sandbox_session_id=telecom-sandbox-002" \
  -H "Content-Type: application/json" \
  -d '{
    "conversation_id": "telecom-conv-002",
    "data_patch": {
      "customer_profiles": [
        {
          "customer_id": "TEST-999",
          "first_name": "Test",
          "last_name": "Customer",
          "email": "test.customer@email.com",
          "phone": "+1-555-9999",
          "account_status": "active",
          "created_date": "2024-01-01T00:00:00Z"
        }
      ]
    }
  }'


echo "=== Get Database by Conversation ID #1 ==="
curl -s "$PROD_URL/sandbox-telecom-support-v1/get-database-by-conversation-id?conversation_id=telecom-conv-001"


echo "=== Generate Data Patch (correct params) ==="
GENERATED_RESPONSE=$(curl -s -X POST "$PROD_URL/sandbox-telecom-support-v1/sandbox/generate_data_patch" \
  -H "Content-Type: application/json" \
  -d '{
    "domain": "sandbox_telecom_support_v1",
    "query": "Create a customer with a billing dispute and network coverage issue"
  }')

echo "$GENERATED_RESPONSE"

DATA_PATCH=$(echo "$GENERATED_RESPONSE" | jq -c '.data_patch')


echo "=== Apply Generated Data Patch to Sandbox ==="
curl -s -X POST "$PROD_URL/sandbox-telecom-support-v1/sandbox/init?sandbox_session_id=telecom-sandbox-with-patch" \
  -H "Content-Type: application/json" \
  -d "{
    \"conversation_id\": \"telecom-conv-with-patch\",
    \"data_patch\": $DATA_PATCH
  }"


echo "=== Verify Sandbox with Applied Patch ==="
curl -s "$PROD_URL/sandbox-telecom-support-v1/sandbox/telecom-sandbox-with-patch"


# MCP API initialize session
CONV_ID="mcp-telecom-$(date +%s)" && echo "" && echo "=== Step 1: Initialize session ===" 
curl -s -X POST "$PROD_URL/sandbox-telecom-support-v1/mcp/messages" \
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
curl -s -X POST "$PROD_URL/sandbox-telecom-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 2,
    "method": "tools/list",
    "params": {}
  }'


# Get customer profile
echo "[3] Getting customer profile..."
curl -s -X POST "$PROD_URL/sandbox-telecom-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 3,
    "method": "tools/call",
    "params": {
      "name": "crm_get_customer_profile",
      "arguments": {
        "customer_id": "CUST-1001"
      }
    }
  }'


# Get billing account
echo "[4] Getting billing account..."
curl -s -X POST "$PROD_URL/sandbox-telecom-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 4,
    "method": "tools/call",
    "params": {
      "name": "billing_get_billing_account",
      "arguments": {
        "account_number": "BA-20001"
      }
    }
  }'


# Get service lines
echo "[5] Getting account service lines..."
curl -s -X POST "$PROD_URL/sandbox-telecom-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 5,
    "method": "tools/call",
    "params": {
      "name": "account_get_service_lines",
      "arguments": {
        "account_number": "BA-20001"
      }
    }
  }'


# Get billing charges
echo "[6] Getting billing charges..."
curl -s -X POST "$PROD_URL/sandbox-telecom-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 6,
    "method": "tools/call",
    "params": {
      "name": "billing_get_billing_charges",
      "arguments": {
        "account_number": "BA-20001",
        "billing_cycle": "2024-12"
      }
    }
  }'


# Get payment methods
echo "[7] Getting payment methods..."
curl -s -X POST "$PROD_URL/sandbox-telecom-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 7,
    "method": "tools/call",
    "params": {
      "name": "payment_get_payment_methods",
      "arguments": {
        "account_number": "BA-20001"
      }
    }
  }'


# Process payment
echo "[8] Processing payment..."
curl -s -X POST "$PROD_URL/sandbox-telecom-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 8,
    "method": "tools/call",
    "params": {
      "name": "payment_process_payment",
      "arguments": {
        "account_number": "BA-20001",
        "payment_method_id": "PM-001",
        "amount": 125.50
      }
    }
  }'


# Get network coverage info
echo "[9] Getting network coverage info..."
curl -s -X POST "$PROD_URL/sandbox-telecom-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 9,
    "method": "tools/call",
    "params": {
      "name": "network_get_coverage_info",
      "arguments": {
        "zip_code": "10001",
        "service_type": "5G"
      }
    }
  }'


# Get network incidents
echo "[10] Getting network incidents..."
curl -s -X POST "$PROD_URL/sandbox-telecom-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 10,
    "method": "tools/call",
    "params": {
      "name": "network_get_network_incidents",
      "arguments": {
        "zip_code": "10001"
      }
    }
  }'


# Get device info
echo "[11] Getting device information..."
curl -s -X POST "$PROD_URL/sandbox-telecom-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 11,
    "method": "tools/call",
    "params": {
      "name": "device_get_device_info",
      "arguments": {
        "phone_number": "+1-555-0101"
      }
    }
  }'


# Get available plans
echo "[12] Getting available plans..."
curl -s -X POST "$PROD_URL/sandbox-telecom-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 12,
    "method": "tools/call",
    "params": {
      "name": "account_get_available_plans",
      "arguments": {
        "service_type": "postpaid",
        "line_type": "phone"
      }
    }
  }'


# Apply billing credit
echo "[13] Applying billing credit..."
curl -s -X POST "$PROD_URL/sandbox-telecom-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 13,
    "method": "tools/call",
    "params": {
      "name": "billing_apply_billing_credit",
      "arguments": {
        "account_number": "BA-20001",
        "credit_amount": 50.00,
        "reason": "Service outage compensation",
        "applied_by": "agent@telecom.com"
      }
    }
  }'


# Find ServiceNow user
echo "[14] Finding ServiceNow user..."
curl -s -X POST "$PROD_URL/sandbox-telecom-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 14,
    "method": "tools/call",
    "params": {
      "name": "servicenow_csm_find_user",
      "arguments": {
        "email": "john.smith@email.com"
      }
    }
  }'


# Create ServiceNow case
echo "[15] Creating ServiceNow case..."
curl -s -X POST "$PROD_URL/sandbox-telecom-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 15,
    "method": "tools/call",
    "params": {
      "name": "servicenow_csm_create_case",
      "arguments": {
        "contact_id": "contact_001",
        "subject": "Network connectivity issue",
        "description": "Customer experiencing intermittent 5G connectivity in downtown area",
        "priority": "2",
        "category": "network"
      }
    }
  }'


# Get ServiceNow cases
echo "[16] Getting ServiceNow cases..."
curl -s -X POST "$PROD_URL/sandbox-telecom-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 16,
    "method": "tools/call",
    "params": {
      "name": "servicenow_csm_get_cases",
      "arguments": {
        "contact_id": "contact_001"
      }
    }
  }'


# Search ServiceNow knowledge base
echo "[17] Searching ServiceNow KB..."
curl -s -X POST "$PROD_URL/sandbox-telecom-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 17,
    "method": "tools/call",
    "params": {
      "name": "servicenow_csm_search_kb",
      "arguments": {
        "query": "5G connectivity troubleshooting"
      }
    }
  }'


# Search Knowledge Base policy
echo "[18] Searching Knowledge Base policy..."
curl -s -X POST "$PROD_URL/sandbox-telecom-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 18,
    "method": "tools/call",
    "params": {
      "name": "knowledge_base_search_policy",
      "arguments": {
        "query": "billing dispute resolution policy"
      }
    }
  }'


# Calculate trade-in value
echo "[19] Calculating device trade-in value..."
curl -s -X POST "$PROD_URL/sandbox-telecom-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 19,
    "method": "tools/call",
    "params": {
      "name": "device_calculate_trade_in_value",
      "arguments": {
        "device_model": "iPhone 13 Pro",
        "storage_capacity": "256GB",
        "condition": "good"
      }
    }
  }'


# Get device inventory
echo "[20] Getting device inventory..."
curl -s -X POST "$PROD_URL/sandbox-telecom-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 20,
    "method": "tools/call",
    "params": {
      "name": "device_get_device_inventory",
      "arguments": {
        "device_model": "iPhone 15 Pro",
        "storage_capacity": "256GB"
      }
    }
  }'


# Add service line
echo "[21] Adding service line..."
curl -s -X POST "$PROD_URL/sandbox-telecom-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 21,
    "method": "tools/call",
    "params": {
      "name": "account_add_service_line",
      "arguments": {
        "account_number": "BA-20001",
        "line_type": "phone",
        "plan_id": "PLAN-UNLIMITED-5G",
        "device_id": "DEV-12345"
      }
    }
  }'


# Calculate early termination fee
echo "[22] Calculating early termination fee..."
curl -s -X POST "$PROD_URL/sandbox-telecom-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 22,
    "method": "tools/call",
    "params": {
      "name": "account_calculate_early_termination_fee",
      "arguments": {
        "phone_number": "+1-555-0101"
      }
    }
  }'


# Initiate device replacement
echo "[23] Initiating device replacement..."
curl -s -X POST "$PROD_URL/sandbox-telecom-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 23,
    "method": "tools/call",
    "params": {
      "name": "device_initiate_device_replacement",
      "arguments": {
        "phone_number": "+1-555-0101",
        "reason": "Device defective - screen not responding",
        "replacement_type": "warranty"
      }
    }
  }'


# Get payment history
echo "[24] Getting payment history..."
curl -s -X POST "$PROD_URL/sandbox-telecom-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 24,
    "method": "tools/call",
    "params": {
      "name": "payment_get_payment_history",
      "arguments": {
        "account_number": "BA-20001",
        "start_date": "2024-01-01",
        "end_date": "2024-12-31"
      }
    }
  }'


# Initiate service activation
echo "[25] Initiating service activation..."
curl -s -X POST "$PROD_URL/sandbox-telecom-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 25,
    "method": "tools/call",
    "params": {
      "name": "activation_initiate_service_activation",
      "arguments": {
        "phone_number": "+1-555-0199",
        "sim_number": "89012345678901234567",
        "device_imei": "123456789012345"
      }
    }
  }'


echo "=== List all domains ==="
curl -s "$PROD_URL/v1/agentic-rlgym/domains"


echo "=== Get sandbox metadata ==="
curl -s "$PROD_URL/sandbox-telecom-support-v1/sandbox/metadata"


echo "=== Get sandbox state by session ID ==="
curl -s "$PROD_URL/sandbox-telecom-support-v1/sandbox/telecom-sandbox-001"


if [ "$ENABLE_LOGGING" = true ]; then
  echo ""
  echo "============================================"
  echo "Test completed at: $(date)"
  echo "Results saved to: $LOG_FILE"
  echo "============================================"
fi

