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
  LOG_FILE="auto_insurance_prod_${TIMESTAMP}.log"
  exec > >(tee "$LOG_FILE") 2>&1
  
  echo "============================================"
  echo "Test started at: $(date)"
  echo "Logging to: $LOG_FILE"
  echo "============================================"
  echo ""
fi

PROD_URL="https://external-mock-mcp.toloka.cloud"

echo "Health check"
curl -s $PROD_URL/health


# Sandbox API without data patch
curl -s -X POST "$PROD_URL/sandbox-auto-insurance-v1/sandbox/init?sandbox_session_id=insurance-sandbox-001" \
  -H "Content-Type: application/json" \
  -d '{"conversation_id": "insurance-conv-001"}'


# Sandbox API with data patch
curl -s -X POST "$PROD_URL/sandbox-auto-insurance-v1/sandbox/init?sandbox_session_id=insurance-sandbox-002" \
  -H "Content-Type: application/json" \
  -d '{
    "conversation_id": "insurance-conv-002",
    "data_patch": {
      "zendesk_users": [
        {
          "id": "999",
          "name": "Test Insurance Agent",
          "email": "test.agent@insurance.com",
          "role": "agent",
          "phone": "+1-555-9999",
          "verified": true,
          "active": true,
          "created_at": "2024-01-01T00:00:00Z",
          "updated_at": "2024-01-01T00:00:00Z"
        }
      ]
    }
  }'


echo "=== Get Database by Conversation ID #1 ==="
curl -s "$PROD_URL/sandbox-auto-insurance-v1/get-database-by-conversation-id?conversation_id=insurance-conv-001"


echo "=== Generate Data Patch (correct params) ==="
GENERATED_RESPONSE=$(curl -s -X POST "$PROD_URL/sandbox-auto-insurance-v1/sandbox/generate_data_patch" \
  -H "Content-Type: application/json" \
  -d '{
    "domain": "sandbox_auto_insurance_v1",
    "query": "Create a customer with an active policy and a recent claim"
  }')

echo "$GENERATED_RESPONSE"

DATA_PATCH=$(echo "$GENERATED_RESPONSE" | jq -c '.data_patch')


echo "=== Apply Generated Data Patch to Sandbox ==="
curl -s -X POST "$PROD_URL/sandbox-auto-insurance-v1/sandbox/init?sandbox_session_id=insurance-sandbox-with-patch" \
  -H "Content-Type: application/json" \
  -d "{
    \"conversation_id\": \"insurance-conv-with-patch\",
    \"data_patch\": $DATA_PATCH
  }"


echo "=== Verify Sandbox with Applied Patch ==="
curl -s "$PROD_URL/sandbox-auto-insurance-v1/sandbox/insurance-sandbox-with-patch"


# MCP API initialize session
CONV_ID="mcp-insurance-$(date +%s)" && echo "" && echo "=== Step 1: Initialize session ===" 
curl -s -X POST "$PROD_URL/sandbox-auto-insurance-v1/mcp/messages" \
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
curl -s -X POST "$PROD_URL/sandbox-auto-insurance-v1/mcp/messages" \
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
curl -s -X POST "$PROD_URL/sandbox-auto-insurance-v1/mcp/messages" \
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
        "customer_id": "CUS-00012345"
      }
    }
  }'


# Get customer by email
echo "[4] Getting customer by email..."
curl -s -X POST "$PROD_URL/sandbox-auto-insurance-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 4,
    "method": "tools/call",
    "params": {
      "name": "crm_get_customer_by_email",
      "arguments": {
        "email": "john.smith@email.com"
      }
    }
  }'


# Get policy details
echo "[5] Getting policy details..."
curl -s -X POST "$PROD_URL/sandbox-auto-insurance-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 5,
    "method": "tools/call",
    "params": {
      "name": "policy_get_policy_details",
      "arguments": {
        "policy_id": "POL-0012345678"
      }
    }
  }'


# Get policy drivers
echo "[6] Getting policy drivers..."
curl -s -X POST "$PROD_URL/sandbox-auto-insurance-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 6,
    "method": "tools/call",
    "params": {
      "name": "policy_get_policy_drivers",
      "arguments": {
        "policy_id": "POL-0012345678"
      }
    }
  }'


# Get policy vehicles
echo "[7] Getting policy vehicles..."
curl -s -X POST "$PROD_URL/sandbox-auto-insurance-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 7,
    "method": "tools/call",
    "params": {
      "name": "policy_get_policy_vehicles",
      "arguments": {
        "policy_id": "POL-0012345678"
      }
    }
  }'


# Get vehicle details
echo "[8] Getting vehicle details..."
curl -s -X POST "$PROD_URL/sandbox-auto-insurance-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 8,
    "method": "tools/call",
    "params": {
      "name": "policy_get_vehicle_details",
      "arguments": {
        "policy_id": "POL-0012345678",
        "vehicle_id": "VEH-001"
      }
    }
  }'


# Get billing account details
echo "[9] Getting billing account details..."
curl -s -X POST "$PROD_URL/sandbox-auto-insurance-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 9,
    "method": "tools/call",
    "params": {
      "name": "billing_get_account_details",
      "arguments": {
        "policy_id": "POL-0012345678"
      }
    }
  }'


# Get arrangement history
echo "[10] Getting arrangement history..."
curl -s -X POST "$PROD_URL/sandbox-auto-insurance-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 10,
    "method": "tools/call",
    "params": {
      "name": "billing_get_arrangement_history",
      "arguments": {
        "policy_id": "POL-0012345678"
      }
    }
  }'


# Grant billing extension
echo "[11] Granting billing extension..."
curl -s -X POST "$PROD_URL/sandbox-auto-insurance-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 11,
    "method": "tools/call",
    "params": {
      "name": "billing_grant_extension",
      "arguments": {
        "policy_id": "POL-0012345678",
        "extension_days": 7,
        "reason": "Customer requested due to temporary financial hardship"
      }
    }
  }'


# Get policy claims
echo "[12] Getting policy claims..."
curl -s -X POST "$PROD_URL/sandbox-auto-insurance-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 12,
    "method": "tools/call",
    "params": {
      "name": "claims_get_policy_claims",
      "arguments": {
        "policy_id": "POL-0012345678"
      }
    }
  }'


# Get vehicle claims
echo "[13] Getting vehicle claims..."
curl -s -X POST "$PROD_URL/sandbox-auto-insurance-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 13,
    "method": "tools/call",
    "params": {
      "name": "claims_get_vehicle_claims",
      "arguments": {
        "policy_id": "POL-0012345678",
        "vehicle_id": "VEH-001"
      }
    }
  }'


# Check open major claims
echo "[14] Checking open major claims..."
curl -s -X POST "$PROD_URL/sandbox-auto-insurance-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 14,
    "method": "tools/call",
    "params": {
      "name": "claims_check_open_major_claims",
      "arguments": {
        "policy_id": "POL-0012345678"
      }
    }
  }'


# Create FNOL (First Notice of Loss)
echo "[15] Creating FNOL..."
curl -s -X POST "$PROD_URL/sandbox-auto-insurance-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 15,
    "method": "tools/call",
    "params": {
      "name": "claims_create_fnol",
      "arguments": {
        "policy_id": "POL-0012345678",
        "vehicle_id": "VEH-001",
        "driver_id": "DRV-001",
        "incident_date": "2024-12-20",
        "incident_description": "Rear-ended at stop light, minor damage to rear bumper",
        "incident_location": "Main St & 5th Ave, Springfield",
        "police_report_filed": true,
        "injuries_reported": false
      }
    }
  }'


# Get Zendesk tables
echo "[16] Getting Zendesk tables..."
curl -s -X POST "$PROD_URL/sandbox-auto-insurance-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 16,
    "method": "tools/list",
    "params": {}
  }'


# Get Zendesk users
echo "[17] Getting Zendesk users..."
curl -s -X POST "$PROD_URL/sandbox-auto-insurance-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 17,
    "method": "tools/call",
    "params": {
      "name": "zendesk_get_items",
      "arguments": {
        "item_type": "users",
        "table": "users"
      }
    }
  }'


# Create Zendesk ticket
echo "[18] Creating new Zendesk ticket..."
curl -s -X POST "$PROD_URL/sandbox-auto-insurance-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 18,
    "method": "tools/call",
    "params": {
      "name": "zendesk_create_item",
      "arguments": {
        "item_type": "ticket",
        "table": "tickets",
        "item": {
          "subject": "Policy renewal question",
          "description": "Customer inquiring about policy renewal rates and discounts",
          "status": "new",
          "priority": "normal",
          "type": "question",
          "requester_id": "1",
          "tags": ["policy", "renewal", "inquiry"]
        }
      }
    }
  }'


# Add driver to policy
echo "[19] Adding driver to policy..."
curl -s -X POST "$PROD_URL/sandbox-auto-insurance-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 19,
    "method": "tools/call",
    "params": {
      "name": "policy_add_driver",
      "arguments": {
        "policy_id": "POL-0012345678",
        "first_name": "Sarah",
        "last_name": "Smith",
        "date_of_birth": "1995-05-15",
        "drivers_license_number": "D98765432",
        "drivers_license_state": "CA",
        "relationship": "daughter"
      }
    }
  }'


# Add vehicle to policy
echo "[20] Adding vehicle to policy..."
curl -s -X POST "$PROD_URL/sandbox-auto-insurance-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 20,
    "method": "tools/call",
    "params": {
      "name": "policy_add_vehicle",
      "arguments": {
        "policy_id": "POL-0012345678",
        "vin": "5YJSA1E26HF000123",
        "year": 2023,
        "make": "Tesla",
        "model": "Model 3",
        "primary_use": "commute",
        "annual_mileage": 12000
      }
    }
  }'


# Validate VIN
echo "[21] Validating VIN..."
curl -s -X POST "$PROD_URL/sandbox-auto-insurance-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 21,
    "method": "tools/call",
    "params": {
      "name": "lookup_validate_vin",
      "arguments": {
        "vin": "1HGBH41JXMN109186"
      }
    }
  }'


# Generate policy document link
echo "[22] Generating policy document link..."
curl -s -X POST "$PROD_URL/sandbox-auto-insurance-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 22,
    "method": "tools/call",
    "params": {
      "name": "policy_generate_document_link",
      "arguments": {
        "policy_id": "POL-0012345678",
        "document_type": "policy_declarations"
      }
    }
  }'


# Update driver status
echo "[23] Updating driver status..."
curl -s -X POST "$PROD_URL/sandbox-auto-insurance-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 23,
    "method": "tools/call",
    "params": {
      "name": "policy_update_driver_status",
      "arguments": {
        "policy_id": "POL-0012345678",
        "driver_id": "DRV-001",
        "status": "excluded",
        "reason": "License suspended"
      }
    }
  }'


# Create installment plan
echo "[24] Creating installment plan..."
curl -s -X POST "$PROD_URL/sandbox-auto-insurance-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 24,
    "method": "tools/call",
    "params": {
      "name": "billing_create_installment_plan",
      "arguments": {
        "policy_id": "POL-0012345678",
        "total_amount": 1200.00,
        "down_payment": 300.00,
        "number_of_installments": 6,
        "payment_frequency": "monthly"
      }
    }
  }'


# Search Knowledge Base
echo "[25] Searching Knowledge Base..."
curl -s -X POST "$PROD_URL/sandbox-auto-insurance-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 25,
    "method": "tools/call",
    "params": {
      "name": "knowledge_base_search_policy",
      "arguments": {
        "query": "claim filing procedure"
      }
    }
  }'


echo "=== List all domains ==="
curl -s "$PROD_URL/v1/agentic-rlgym/domains"


echo "=== Get sandbox metadata ==="
curl -s "$PROD_URL/sandbox-auto-insurance-v1/sandbox/metadata"


echo "=== Get sandbox state by session ID ==="
curl -s "$PROD_URL/sandbox-auto-insurance-v1/sandbox/insurance-sandbox-001"


if [ "$ENABLE_LOGGING" = true ]; then
  echo ""
  echo "============================================"
  echo "Test completed at: $(date)"
  echo "Results saved to: $LOG_FILE"
  echo "============================================"
fi

