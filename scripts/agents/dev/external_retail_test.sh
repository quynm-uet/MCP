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
  LOG_FILE="external_retail_test_${TIMESTAMP}.log"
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

echo "=== Sandbox API without data patch ==="
curl -s -X POST "$DEV_URL/external-retail-v3/sandbox/init?sandbox_session_id=test-sandbox-001" \
  -H "Content-Type: application/json" \
  -d '{"conversation_id": "conv-retail-001"}' 

echo "=== Sandbox API with data patch ==="
curl -s -X POST "$DEV_URL/external-retail-v3/sandbox/init?sandbox_session_id=test-sandbox-002" \
  -H "Content-Type: application/json" \
  -d '{
    "conversation_id": "conv-retail-002",
    "data_patch": {
      "zendesk_users": [
        {
          "id": "999",
          "name": "Test User",
          "email": "test@example.com",
          "role": "end-user",
          "organization_id": "1",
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
curl -s "$DEV_URL/external-retail-v3/get-database-by-conversation-id?conversation_id=conv-retail-001"


echo "=== Generate Data Patch (correct params) ==="
GENERATED_RESPONSE=$(curl -s -X POST "$DEV_URL/external-retail-v3/sandbox/generate_data_patch" \
  -H "Content-Type: application/json" \
  -d '{
    "domain": "external_retail_v3",
    "query": "Create 1 zendesk ticket about password reset"
  }')
echo "$GENERATED_RESPONSE"

DATA_PATCH=$(echo "$GENERATED_RESPONSE" | jq -c '.data_patch')


echo "=== Apply Generated Data Patch to Sandbox ==="
curl -s -X POST "$DEV_URL/external-retail-v3/sandbox/init?sandbox_session_id=test-sandbox-with-patch" \
  -H "Content-Type: application/json" \
  -d "{
    \"conversation_id\": \"conv-retail-with-patch\",
    \"data_patch\": $DATA_PATCH
  }"


echo "=== Verify Sandbox with Applied Patch ==="
curl -s "$DEV_URL/external-retail-v3/sandbox/test-sandbox-with-patch"

# Testing tools
"Example prompt for testing tools:
First, initialize the session. Only then call the MCP endpoint with the tools/call method
First, get the list of tickets (zendesk_get_items)
Create a new ticket (zendesk_create_item)
Get the list of tickets again and verify that the new ticket appeared
All of this should happen within a single conversation (using x-ms-client-session-id)"

echo "=== Step 1: Initialize session ==="
CONV_ID="mcp-test-$(date +%s)" && echo "" && echo "=== Step 1: Initialize session ===" 
&& curl -v -X POST "$DEV_URL/external-retail-v3/mcp/messages" \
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

echo "=== Step 2: Get tickets before creation ==="
CONV_ID="mcp-test-$(date +%s)" && curl -s -X POST "$DEV_URL/external-retail-v3/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"test","version":"1.0.0"}}}' > /dev/null && sleep 1 && curl -s -X POST "$DEV_URL/external-retail-v3/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"zendesk_get_items","arguments":{"item_type":"tickets","table":"tickets"}}}'


echo "=== Step 3: Creating new ticket ==="
CONV_ID="mcp-workflow-1764143923" && echo "[3/4] Creating new ticket..." && curl -s -X POST "$DEV_URL/external-retail-v3/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 3,
    "method": "tools/call",
    "params": {
      "name": "zendesk_create_item",
      "arguments": {
        "item_type": "ticket",
        "table": "tickets",
        "item": {
          "subject": "Test Ticket Created via MCP",
          "description": "This ticket was created to test MCP API persistence",
          "status": "new",
          "priority": "normal",
          "type": "question",
          "requester_id": "1",
          "assignee_id": "2",
          "organization_id": "1",
          "tags": ["test", "mcp", "api-test"]
        }
      }
    }
  }'


echo "=== Step 4: Getting tickets list after creation ==="
CONV_ID="mcp-workflow-1764143923" && echo "[4/4] Getting tickets list after creation..." 
&& curl -s -X POST "$DEV_URL/external-retail-v3/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"zendesk_get_items","arguments":{"item_type":"tickets","table":"tickets"}}}'


echo "=== List all domains ==="
curl -s "$DEV_URL/v1/agentic-rlgym/domains"


echo "=== Get sandbox metadata ==="
curl -s "$DEV_URL/external-retail-v3/sandbox/metadata"


echo "=== Get sandbox state by session ID ==="
curl -s "$DEV_URL/external-retail-v3/sandbox/test-sandbox-001"


# Get connection string from pod environment
echo "=== Getting PostgreSQL connection string from pod environment ==="
POD_NAME=$(kubectl get pods -n dev-external-retail-v3-mock-tool -l app=external-retail-v3-test-mock-tool -o jsonpath='{.items[0].metadata.name}')
echo "Pod: $POD_NAME"
kubectl exec -n dev-external-retail-v3-mock-tool $POD_NAME -c ms -- printenv POSTGRES_CONNECTION_STRING
echo -e "\n"

# Check state persistence in PostgreSQL
echo "=== Comparing ALL state hashes in PostgreSQL ==="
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

# Query conversation_states with state field
with engine.connect() as conn:
    result = conn.execute(text('SELECT conversation_id, state FROM conversation_states ORDER BY created_at'))
    rows = result.fetchall()
    
    print(f'Total records: {len(rows)}')
    print('=' * 120)
    print()
    
    # Calculate hash for each state
    state_hashes = {}
    for row in rows:
        conv_id = row[0]
        state = row[1]
        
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
        
        state_hashes[conv_id] = (state_hash, state_len)
    
    # Print comparison table
    header = '{:<40} | {:<15} | {:<32}'.format('Conversation ID', 'State Length', 'MD5 Hash')
    print(header)
    print('-' * 120)
    
    for conv_id, (state_hash, state_len) in state_hashes.items():
        row = '{:<40} | {:<15} | {}'.format(conv_id, state_len, state_hash)
        print(row)
    
    print()
    print('=' * 120)
    
    # Count unique hashes
    unique_hashes = set(h for h, _ in state_hashes.values() if h != 'NULL')
    print(f'Total unique state values: {len(unique_hashes)}')
    print()
    
    # Group by hash
    from collections import defaultdict
    hash_groups = defaultdict(list)
    for conv_id, (state_hash, state_len) in state_hashes.items():
        if state_hash != 'NULL':
            hash_groups[state_hash].append((conv_id, state_len))
    
    # Print groups
    for idx, (state_hash, convs) in enumerate(sorted(hash_groups.items(), key=lambda x: -len(x[1])), 1):
        print(f'Group {idx} (hash={state_hash}): {len(convs)} records')
        for conv_id, state_len in convs:
            print(f'  - {conv_id:<40} (length={state_len})')
        print()
"

if [ "$ENABLE_LOGGING" = true ]; then
  echo ""
  echo "============================================"
  echo "Test completed at: $(date)"
  echo "Results saved to: $LOG_FILE"
  echo "============================================"
fi
