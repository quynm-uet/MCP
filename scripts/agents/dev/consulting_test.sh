#!/bin/bash

# IMPORTANT: When making requests to the test server via curl:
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

kubectl config use-context dev-tlk-cluster

echo "Port-forward setup"
kubectl port-forward -n dev-external-retail-v3-mock-tool deployment/external-retail-v3-test-mock-tool-deployment 8080:8080 > /dev/null 2>&1 &
sleep 3
echo "Port-forward setup completed"


# Setup logging if enabled
if [ "$ENABLE_LOGGING" = true ]; then
  TIMESTAMP=$(date +%Y-%m-%d_%H-%M-%S)
  LOG_FILE="consulting_test_${TIMESTAMP}.log"
  exec > >(tee "$LOG_FILE") 2>&1
  
  echo "============================================"
  echo "Test started at: $(date)"
  echo "Logging to: $LOG_FILE"
  echo "============================================"
  echo ""
fi

# Development URL
DEV_URL="http://localhost:8080"

echo "Health check"
curl -s $DEV_URL/health


# Sandbox API without data patch
curl -s -X POST "$DEV_URL/consulting-v1/sandbox/init?sandbox_session_id=consulting-sandbox-001" \
  -H "Content-Type: application/json" \
  -d '{"conversation_id": "consulting-conv-001"}'


# Sandbox API with data patch
curl -s -X POST "$DEV_URL/consulting-v1/sandbox/init?sandbox_session_id=consulting-sandbox-002" \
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
curl -s "$DEV_URL/consulting-v1/get-database-by-conversation-id?conversation_id=consulting-conv-001"


echo "=== Generate Data Patch (correct params) ==="
GENERATED_RESPONSE=$(curl -s -X POST "$DEV_URL/consulting-v1/sandbox/generate_data_patch" \
  -H "Content-Type: application/json" \
  -d '{
    "domain": "consulting_v1",
    "query": "Create a new consultant onboarding request with background check pending"
  }')

echo "$GENERATED_RESPONSE"

DATA_PATCH=$(echo "$GENERATED_RESPONSE" | jq -c '.data_patch')


echo "=== Apply Generated Data Patch to Sandbox ==="
curl -s -X POST "$DEV_URL/consulting-v1/sandbox/init?sandbox_session_id=consulting-sandbox-with-patch" \
  -H "Content-Type: application/json" \
  -d "{
    \"conversation_id\": \"consulting-conv-with-patch\",
    \"data_patch\": $DATA_PATCH
  }"


echo "=== Verify Sandbox with Applied Patch ==="
curl -s "$DEV_URL/consulting-v1/sandbox/consulting-sandbox-with-patch"


# MCP API initialize session
CONV_ID="mcp-consulting-$(date +%s)" && echo "" && echo "=== Step 1: Initialize session ===" 
curl -s -X POST "$DEV_URL/consulting-v1/mcp/messages" \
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
curl -s -X POST "$DEV_URL/consulting-v1/mcp/messages" \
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
curl -s -X POST "$DEV_URL/consulting-v1/mcp/messages" \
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
curl -s -X POST "$DEV_URL/consulting-v1/mcp/messages" \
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
curl -s -X POST "$DEV_URL/consulting-v1/mcp/messages" \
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
curl -s -X POST "$DEV_URL/consulting-v1/mcp/messages" \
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
curl -s -X POST "$DEV_URL/consulting-v1/mcp/messages" \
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
curl -s -X POST "$DEV_URL/consulting-v1/mcp/messages" \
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
curl -s -X POST "$DEV_URL/consulting-v1/mcp/messages" \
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
curl -s -X POST "$DEV_URL/consulting-v1/mcp/messages" \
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
curl -s -X POST "$DEV_URL/consulting-v1/mcp/messages" \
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
curl -s "$DEV_URL/v1/agentic-rlgym/domains"


echo "=== Get sandbox metadata ==="
curl -s "$DEV_URL/consulting-v1/sandbox/metadata"


echo "=== Get sandbox state by session ID ==="
curl -s "$DEV_URL/consulting-v1/sandbox/consulting-sandbox-001"


# PostgreSQL connection string check
echo "=== Getting PostgreSQL connection string from pod environment ==="
POD_NAME=$(kubectl get pods -n dev-external-retail-v3-mock-tool -l app=external-retail-v3-test-mock-tool -o jsonpath='{.items[0].metadata.name}')
echo "Pod: $POD_NAME"
kubectl exec -n dev-external-retail-v3-mock-tool $POD_NAME -c ms -- printenv POSTGRES_CONNECTION_STRING
echo -e "\n"


# PostgreSQL state comparison for consulting conversations
echo "=== Comparing consulting conversation states in PostgreSQL ==="
POD_NAME=$(kubectl get pods -n dev-external-retail-v3-mock-tool -l app=external-retail-v3-test-mock-tool -o jsonpath='{.items[0].metadata.name}')

kubectl exec -n dev-external-retail-v3-mock-tool $POD_NAME -c ms -- /app/.venv/bin/python -c "
import os
import json
import hashlib
from sqlalchemy import create_engine, text

# Get connection string and convert to sync psycopg2
conn_str = os.environ['POSTGRES_CONNECTION_STRING']
conn_str = conn_str.replace('postgresql://', 'postgresql+psycopg2://')
conn_str = conn_str.replace('&statement_cache_size=0', '')

# Create engine
engine = create_engine(conn_str)

# Query conversation_states for consulting conversations
with engine.connect() as conn:
    result = conn.execute(text(
        \"SELECT conversation_id, state, created_at, updated_at FROM conversation_states \"
        \"WHERE conversation_id LIKE 'consulting-%' OR conversation_id LIKE 'mcp-consulting-%' \"
        \"ORDER BY created_at DESC LIMIT 20\"
    ))
    rows = result.fetchall()
    
    print(f'Consulting conversations found: {len(rows)}')
    print('=' * 120)
    print()
    
    if len(rows) > 0:
        # Calculate hash for each state
        state_hashes = {}
        for row in rows:
            conv_id = row[0]
            state = row[1]
            updated_at = row[3]
            
            # Convert state to string for hashing
            if state:
                if isinstance(state, str):
                    state_str = state
                else:
                    state_str = json.dumps(state, sort_keys=True)
                
                # Calculate MD5 hash
                state_hash = hashlib.md5(state_str.encode()).hexdigest()
                state_len = len(state_str)
            else:
                state_hash = 'NULL'
                state_len = 0
            
            state_hashes[conv_id] = (state_hash, state_len, str(updated_at)[:19])
        
        # Print comparison table
        header = '{:<40} | {:<15} | {:<32} | {:<20}'.format(
            'Conversation ID', 'State Length', 'MD5 Hash', 'Updated At'
        )
        print(header)
        print('-' * 120)
        
        for conv_id, (state_hash, state_len, updated_at) in state_hashes.items():
            row = '{:<40} | {:<15} | {} | {}'.format(
                conv_id, state_len, state_hash, updated_at
            )
            print(row)
        
        print()
        print('=' * 120)
        
        # Count unique hashes
        unique_hashes = set(h for h, _, _ in state_hashes.values() if h != 'NULL')
        print(f'Total unique state values: {len(unique_hashes)}')
        print()
        
        # Group by hash
        from collections import defaultdict
        hash_groups = defaultdict(list)
        for conv_id, (state_hash, state_len, updated_at) in state_hashes.items():
            if state_hash != 'NULL':
                hash_groups[state_hash].append((conv_id, state_len))
        
        # Print groups
        for idx, (state_hash, convs) in enumerate(sorted(hash_groups.items(), key=lambda x: -len(x[1])), 1):
            print(f'Group {idx} (hash={state_hash}): {len(convs)} records')
            for conv_id, state_len in convs:
                print(f'  - {conv_id:<40} (length={state_len})')
            print()
    else:
        print('No consulting conversations found in database.')
    
    print('=' * 120)
"

if [ "$ENABLE_LOGGING" = true ]; then
  echo ""
  echo "============================================"
  echo "Test completed at: $(date)"
  echo "Results saved to: $LOG_FILE"
  echo "============================================"
fi
