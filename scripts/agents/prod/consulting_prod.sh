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
  LOG_FILE="consulting_prod_${TIMESTAMP}.log"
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
curl -s -X POST "$PROD_URL/consulting-v1/sandbox/init?sandbox_session_id=consulting-sandbox-001" \
  -H "Content-Type: application/json" \
  -d '{"conversation_id": "consulting-conv-001"}'


# Sandbox API with data patch
curl -s -X POST "$PROD_URL/consulting-v1/sandbox/init?sandbox_session_id=consulting-sandbox-002" \
  -H "Content-Type: application/json" \
  -d '{
    "conversation_id": "consulting-conv-002",
    "data_patch": {
      "zendesk_users": [
        {
          "id": "999",
          "name": "Jane Consultant",
          "email": "jane.consultant@consulting.com",
          "role": "end-user",
          "phone": "+1-555-1234",
          "verified": true,
          "active": true,
          "created_at": "2024-01-01T00:00:00Z",
          "updated_at": "2024-01-01T00:00:00Z"
        }
      ]
    }
  }'


echo "=== Get Database by Conversation ID #1 ==="
curl -s "$PROD_URL/consulting-v1/get-database-by-conversation-id?conversation_id=consulting-conv-001"


echo "=== Generate Data Patch (correct params) ==="
GENERATED_RESPONSE=$(curl -s -X POST "$PROD_URL/consulting-v1/sandbox/generate_data_patch" \
  -H "Content-Type: application/json" \
  -d '{
    "domain": "consulting_v1",
    "query": "Create a new consultant onboarding request with background check pending"
  }')

echo "$GENERATED_RESPONSE"

DATA_PATCH=$(echo "$GENERATED_RESPONSE" | jq -c '.data_patch')


echo "=== Apply Generated Data Patch to Sandbox ==="
curl -s -X POST "$PROD_URL/consulting-v1/sandbox/init?sandbox_session_id=consulting-sandbox-with-patch" \
  -H "Content-Type: application/json" \
  -d "{
    \"conversation_id\": \"consulting-conv-with-patch\",
    \"data_patch\": $DATA_PATCH
  }"


echo "=== Verify Sandbox with Applied Patch ==="
curl -s "$PROD_URL/consulting-v1/sandbox/consulting-sandbox-with-patch"


# MCP API initialize session
CONV_ID="mcp-consulting-$(date +%s)" && echo "" && echo "=== Step 1: Initialize session ===" 
curl -s -X POST "$PROD_URL/consulting-v1/mcp/messages" \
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
curl -s -X POST "$PROD_URL/consulting-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 2,
    "method": "tools/list",
    "params": {}
  }'


# Get Zendesk users
echo "[3] Getting Zendesk users..."
curl -s -X POST "$PROD_URL/consulting-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 3,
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
echo "[4] Creating new Zendesk ticket..."
curl -s -X POST "$PROD_URL/consulting-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 4,
    "method": "tools/call",
    "params": {
      "name": "zendesk_create_item",
      "arguments": {
        "item_type": "ticket",
        "table": "tickets",
        "item": {
          "subject": "New consultant laptop request",
          "description": "Need MacBook Pro for new consultant starting next week",
          "status": "new",
          "priority": "normal",
          "type": "task",
          "requester_id": "1",
          "tags": ["hardware", "onboarding", "laptop"]
        }
      }
    }
  }'


# Get Workday employees
echo "[5] Getting Workday employees..."
curl -s -X POST "$PROD_URL/consulting-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 5,
    "method": "tools/call",
    "params": {
      "name": "workday_api",
      "arguments": {
        "action": "get_employee",
        "employee_email": "john.smith@msg.com"
      }
    }
  }'


# Get Salesforce engagement
echo "[6] Getting Salesforce CRM engagement..."
curl -s -X POST "$PROD_URL/consulting-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 6,
    "method": "tools/call",
    "params": {
      "name": "salesforce_crm_get_engagement",
      "arguments": {
        "engagement_code": "ENG-0012345"
      }
    }
  }'


# Get Mavenlink assignment
echo "[7] Getting Mavenlink employee assignments..."
curl -s -X POST "$PROD_URL/consulting-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 7,
    "method": "tools/call",
    "params": {
      "name": "mavenlink_api",
      "arguments": {
        "action": "get_employee_assignments",
        "employee_email": "john.smith@msg.com"
      }
    }
  }'


# Provision Okta access
echo "[8] Provisioning Okta access..."
curl -s -X POST "$PROD_URL/consulting-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 8,
    "method": "tools/call",
    "params": {
      "name": "okta_provision_access",
      "arguments": {
        "employee_email": "jane.doe@msg.com",
        "app_name": "Salesforce",
        "access_type": "full_access"
      }
    }
  }'


# Get Asset Management device
echo "[9] Getting Asset Management device..."
curl -s -X POST "$PROD_URL/consulting-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 9,
    "method": "tools/call",
    "params": {
      "name": "asset_management_api",
      "arguments": {
        "action": "get_device",
        "asset_id": "MSG00001001"
      }
    }
  }'


# Search Software Catalog
echo "[10] Searching Software Catalog..."
curl -s -X POST "$PROD_URL/consulting-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 10,
    "method": "tools/call",
    "params": {
      "name": "software_catalog_search",
      "arguments": {
        "query": "Notion"
      }
    }
  }'


# Search Knowledge Base
echo "[11] Searching Knowledge Base..."
curl -s -X POST "$PROD_URL/consulting-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 11,
    "method": "tools/call",
    "params": {
      "name": "knowledge_base_search_articles",
      "arguments": {
        "query": "onboarding process"
      }
    }
  }'


echo "=== List all domains ==="
curl -s "$PROD_URL/v1/agentic-rlgym/domains"


echo "=== Get sandbox metadata ==="
curl -s "$PROD_URL/consulting-v1/sandbox/metadata"


echo "=== Get sandbox state by session ID ==="
curl -s "$PROD_URL/consulting-v1/sandbox/consulting-sandbox-001"


if [ "$ENABLE_LOGGING" = true ]; then
  echo ""
  echo "============================================"
  echo "Test completed at: $(date)"
  echo "Results saved to: $LOG_FILE"
  echo "============================================"
fi

