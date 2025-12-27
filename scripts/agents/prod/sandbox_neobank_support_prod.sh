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
  LOG_FILE="sandbox_neobank_support_prod_${TIMESTAMP}.log"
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
curl -s -X POST "$PROD_URL/sandbox-neobank-support-v1/sandbox/init?sandbox_session_id=neobank-sandbox-001" \
  -H "Content-Type: application/json" \
  -d '{"conversation_id": "neobank-conv-001"}'


# Sandbox API with data patch
curl -s -X POST "$PROD_URL/sandbox-neobank-support-v1/sandbox/init?sandbox_session_id=neobank-sandbox-002" \
  -H "Content-Type: application/json" \
  -d '{
    "conversation_id": "neobank-conv-002",
    "data_patch": {
      "zendesk_users": [
        {
          "id": "999",
          "name": "Test Support Agent",
          "email": "test.agent@neobank.com",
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
curl -s "$PROD_URL/sandbox-neobank-support-v1/get-database-by-conversation-id?conversation_id=neobank-conv-001"


echo "=== Generate Data Patch (correct params) ==="
GENERATED_RESPONSE=$(curl -s -X POST "$PROD_URL/sandbox-neobank-support-v1/sandbox/generate_data_patch" \
  -H "Content-Type: application/json" \
  -d '{
    "domain": "sandbox_neobank_support_v1",
    "query": "Create a new support agent onboarding scenario with access provisioning requests"
  }')

echo "$GENERATED_RESPONSE"

DATA_PATCH=$(echo "$GENERATED_RESPONSE" | jq -c '.data_patch')


echo "=== Apply Generated Data Patch to Sandbox ==="
curl -s -X POST "$PROD_URL/sandbox-neobank-support-v1/sandbox/init?sandbox_session_id=neobank-sandbox-with-patch" \
  -H "Content-Type: application/json" \
  -d "{
    \"conversation_id\": \"neobank-conv-with-patch\",
    \"data_patch\": $DATA_PATCH
  }"


echo "=== Verify Sandbox with Applied Patch ==="
curl -s "$PROD_URL/sandbox-neobank-support-v1/sandbox/neobank-sandbox-with-patch"


# MCP API initialize session
CONV_ID="mcp-neobank-$(date +%s)" && echo "" && echo "=== Step 1: Initialize session ===" 
curl -s -X POST "$PROD_URL/sandbox-neobank-support-v1/mcp/messages" \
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
curl -s -X POST "$PROD_URL/sandbox-neobank-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 2,
    "method": "tools/list",
    "params": {}
  }'


# Get Workday employee information
echo "[3] Getting Workday employee information..."
curl -s -X POST "$PROD_URL/sandbox-neobank-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 3,
    "method": "tools/call",
    "params": {
      "name": "workday_api_get_employee",
      "arguments": {
        "employee_email": "john.smith@neobank.com"
      }
    }
  }'


# Get manager chain
echo "[4] Getting manager chain..."
curl -s -X POST "$PROD_URL/sandbox-neobank-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 4,
    "method": "tools/call",
    "params": {
      "name": "workday_api_get_manager_chain",
      "arguments": {
        "employee_email": "john.smith@neobank.com"
      }
    }
  }'


# Get Zendesk tables
echo "[5] Getting Zendesk tables..."
curl -s -X POST "$PROD_URL/sandbox-neobank-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 5,
    "method": "tools/call",
    "params": {
      "name": "zendesk_get_tables",
      "arguments": {}
    }
  }'


# Get Zendesk users
echo "[6] Getting Zendesk users..."
curl -s -X POST "$PROD_URL/sandbox-neobank-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 6,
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
echo "[7] Creating new Zendesk ticket..."
curl -s -X POST "$PROD_URL/sandbox-neobank-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 7,
    "method": "tools/call",
    "params": {
      "name": "zendesk_create_item",
      "arguments": {
        "item_type": "ticket",
        "table": "tickets",
        "item": {
          "subject": "New employee access provisioning",
          "description": "Need to provision access for new support agent starting Monday",
          "status": "new",
          "priority": "high",
          "type": "task",
          "requester_id": "1",
          "tags": ["onboarding", "access", "new-hire"]
        }
      }
    }
  }'


# Check Okta access
echo "[8] Checking Okta access..."
curl -s -X POST "$PROD_URL/sandbox-neobank-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 8,
    "method": "tools/call",
    "params": {
      "name": "okta_api_check_access",
      "arguments": {
        "employee_email": "john.smith@neobank.com",
        "app_name": "Zendesk"
      }
    }
  }'


# Provision Okta access
echo "[9] Provisioning Okta access..."
curl -s -X POST "$PROD_URL/sandbox-neobank-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 9,
    "method": "tools/call",
    "params": {
      "name": "okta_api_provision_access",
      "arguments": {
        "employee_email": "jane.doe@neobank.com",
        "app_name": "Zendesk",
        "access_type": "agent"
      }
    }
  }'


# Check AWS access
echo "[10] Checking AWS console access..."
curl -s -X POST "$PROD_URL/sandbox-neobank-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 10,
    "method": "tools/call",
    "params": {
      "name": "aws_access_api_check_access",
      "arguments": {
        "employee_email": "john.smith@neobank.com"
      }
    }
  }'


# Check Core Banking access
echo "[11] Checking Core Banking access..."
curl -s -X POST "$PROD_URL/sandbox-neobank-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 11,
    "method": "tools/call",
    "params": {
      "name": "core_banking_api_check_access",
      "arguments": {
        "employee_email": "john.smith@neobank.com"
      }
    }
  }'


# Get customer account from Core Banking
echo "[12] Getting customer account..."
curl -s -X POST "$PROD_URL/sandbox-neobank-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 12,
    "method": "tools/call",
    "params": {
      "name": "core_banking_api_get_customer_account",
      "arguments": {
        "employee_email": "john.smith@neobank.com",
        "customer_id": "CUST-1001"
      }
    }
  }'


# Check VPN access
echo "[13] Checking VPN access..."
curl -s -X POST "$PROD_URL/sandbox-neobank-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 13,
    "method": "tools/call",
    "params": {
      "name": "vpn_api_check_vpn_access",
      "arguments": {
        "employee_email": "john.smith@neobank.com"
      }
    }
  }'


# Provision VPN access
echo "[14] Provisioning VPN access..."
curl -s -X POST "$PROD_URL/sandbox-neobank-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 14,
    "method": "tools/call",
    "params": {
      "name": "vpn_api_provision_vpn",
      "arguments": {
        "employee_email": "jane.doe@neobank.com",
        "vpn_profile": "support_agent"
      }
    }
  }'


# Get employee devices
echo "[15] Getting employee devices..."
curl -s -X POST "$PROD_URL/sandbox-neobank-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 15,
    "method": "tools/call",
    "params": {
      "name": "asset_management_api_get_employee_devices",
      "arguments": {
        "employee_email": "john.smith@neobank.com"
      }
    }
  }'


# Check device inventory
echo "[16] Checking device inventory..."
curl -s -X POST "$PROD_URL/sandbox-neobank-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 16,
    "method": "tools/call",
    "params": {
      "name": "asset_management_api_check_inventory",
      "arguments": {
        "device_type": "laptop"
      }
    }
  }'


# Create approval request
echo "[17] Creating approval request..."
curl -s -X POST "$PROD_URL/sandbox-neobank-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 17,
    "method": "tools/call",
    "params": {
      "name": "approval_api_create_request",
      "arguments": {
        "request_type": "system_access",
        "requestor_email": "jane.doe@neobank.com",
        "system_name": "Core Banking",
        "access_level": "read_only",
        "business_justification": "New support agent needs read access to customer accounts"
      }
    }
  }'


# Check GitHub repository access
echo "[18] Checking GitHub repository access..."
curl -s -X POST "$PROD_URL/sandbox-neobank-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 18,
    "method": "tools/call",
    "params": {
      "name": "github_api_check_repository_access",
      "arguments": {
        "employee_email": "john.smith@neobank.com",
        "repository_name": "support-tools"
      }
    }
  }'


# Check license availability
echo "[19] Checking license availability..."
curl -s -X POST "$PROD_URL/sandbox-neobank-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 19,
    "method": "tools/call",
    "params": {
      "name": "license_management_api_check_availability",
      "arguments": {
        "software_name": "Zendesk"
      }
    }
  }'


# Check Snowflake access
echo "[20] Checking Snowflake access..."
curl -s -X POST "$PROD_URL/sandbox-neobank-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 20,
    "method": "tools/call",
    "params": {
      "name": "snowflake_api_check_access",
      "arguments": {
        "employee_email": "john.smith@neobank.com"
      }
    }
  }'


# Search Knowledge Base
echo "[21] Searching Knowledge Base..."
curl -s -X POST "$PROD_URL/sandbox-neobank-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 21,
    "method": "tools/call",
    "params": {
      "name": "knowledge_base_search_policy",
      "arguments": {
        "query": "new employee onboarding access provisioning"
      }
    }
  }'


# Search Zendesk articles
echo "[22] Searching Zendesk articles..."
curl -s -X POST "$PROD_URL/sandbox-neobank-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 22,
    "method": "tools/call",
    "params": {
      "name": "zendesk_search_articles",
      "arguments": {
        "query": "password reset"
      }
    }
  }'


# Get manager contact details
echo "[23] Getting manager contact details..."
curl -s -X POST "$PROD_URL/sandbox-neobank-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 23,
    "method": "tools/call",
    "params": {
      "name": "approver_lookup_api_get_manager",
      "arguments": {
        "employee_email": "john.smith@neobank.com"
      }
    }
  }'


# Check BI Platform access
echo "[24] Checking BI Platform access..."
curl -s -X POST "$PROD_URL/sandbox-neobank-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 24,
    "method": "tools/call",
    "params": {
      "name": "bi_platform_api_check_access",
      "arguments": {
        "employee_email": "john.smith@neobank.com"
      }
    }
  }'


# Create hardware procurement order
echo "[25] Creating hardware procurement order..."
curl -s -X POST "$PROD_URL/sandbox-neobank-support-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 25,
    "method": "tools/call",
    "params": {
      "name": "hardware_procurement_api_create_order",
      "arguments": {
        "employee_email": "jane.doe@neobank.com",
        "device_type": "laptop",
        "specifications": "MacBook Pro 16 inch, 32GB RAM, 1TB SSD",
        "justification": "New hire equipment"
      }
    }
  }'


echo "=== List all domains ==="
curl -s "$PROD_URL/v1/agentic-rlgym/domains"


echo "=== Get sandbox metadata ==="
curl -s "$PROD_URL/sandbox-neobank-support-v1/sandbox/metadata"


echo "=== Get sandbox state by session ID ==="
curl -s "$PROD_URL/sandbox-neobank-support-v1/sandbox/neobank-sandbox-001"


if [ "$ENABLE_LOGGING" = true ]; then
  echo ""
  echo "============================================"
  echo "Test completed at: $(date)"
  echo "Results saved to: $LOG_FILE"
  echo "============================================"
fi

