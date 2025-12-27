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
  LOG_FILE="external_retail_prod_${TIMESTAMP}.log"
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
curl -s -X POST "$PROD_URL/external-retail-v3/sandbox/init?sandbox_session_id=retail-sandbox-001" \
  -H "Content-Type: application/json" \
  -d '{"conversation_id": "retail-conv-001"}'


# Sandbox API with data patch
curl -s -X POST "$PROD_URL/external-retail-v3/sandbox/init?sandbox_session_id=retail-sandbox-002" \
  -H "Content-Type: application/json" \
  -d '{
    "conversation_id": "retail-conv-002",
    "data_patch": {
      "zendesk_users": [
        {
          "id": "999",
          "name": "Test Support Agent",
          "email": "test.agent@retail.com",
          "role": "agent",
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
curl -s "$PROD_URL/external-retail-v3/get-database-by-conversation-id?conversation_id=retail-conv-001"


echo "=== Generate Data Patch (correct params) ==="
GENERATED_RESPONSE=$(curl -s -X POST "$PROD_URL/external-retail-v3/sandbox/generate_data_patch" \
  -H "Content-Type: application/json" \
  -d '{
    "domain": "external_retail_v3",
    "query": "Create a customer order with pending shipment and warranty registration"
  }')

echo "$GENERATED_RESPONSE"

DATA_PATCH=$(echo "$GENERATED_RESPONSE" | jq -c '.data_patch')


echo "=== Apply Generated Data Patch to Sandbox ==="
curl -s -X POST "$PROD_URL/external-retail-v3/sandbox/init?sandbox_session_id=retail-sandbox-with-patch" \
  -H "Content-Type: application/json" \
  -d "{
    \"conversation_id\": \"retail-conv-with-patch\",
    \"data_patch\": $DATA_PATCH
  }"


echo "=== Verify Sandbox with Applied Patch ==="
curl -s "$PROD_URL/external-retail-v3/sandbox/retail-sandbox-with-patch"


# MCP API initialize session
CONV_ID="mcp-retail-$(date +%s)" && echo "" && echo "=== Step 1: Initialize session ===" 
curl -s -X POST "$PROD_URL/external-retail-v3/mcp/messages" \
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
curl -s -X POST "$PROD_URL/external-retail-v3/mcp/messages" \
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
curl -s -X POST "$PROD_URL/external-retail-v3/mcp/messages" \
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
curl -s -X POST "$PROD_URL/external-retail-v3/mcp/messages" \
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
          "subject": "Order delivery inquiry",
          "description": "Customer asking about estimated delivery date for order",
          "status": "new",
          "priority": "normal",
          "type": "question",
          "requester_id": "1",
          "tags": ["order", "shipping", "inquiry"]
        }
      }
    }
  }'


# Get order details
echo "[5] Getting order details..."
curl -s -X POST "$PROD_URL/external-retail-v3/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 5,
    "method": "tools/call",
    "params": {
      "name": "get_order",
      "arguments": {
        "order_no": "RN-20001"
      }
    }
  }'


# Get shipment tracking
echo "[6] Getting shipment tracking..."
curl -s -X POST "$PROD_URL/external-retail-v3/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 6,
    "method": "tools/call",
    "params": {
      "name": "get_shipment_tracking",
      "arguments": {
        "order_no": "RN-20001"
      }
    }
  }'


# Update order address
echo "[7] Updating order address..."
curl -s -X POST "$PROD_URL/external-retail-v3/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 7,
    "method": "tools/call",
    "params": {
      "name": "update_order_address",
      "arguments": {
        "order_no": "RN-20001",
        "new_address": {
          "street": "456 Oak Avenue",
          "city": "Los Angeles",
          "state": "CA",
          "zip": "90001",
          "country": "US"
        }
      }
    }
  }'


# Update shipping speed
echo "[8] Updating shipping speed..."
curl -s -X POST "$PROD_URL/external-retail-v3/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 8,
    "method": "tools/call",
    "params": {
      "name": "update_shipping_speed",
      "arguments": {
        "order_no": "RN-20001",
        "new_shipping_method": "express"
      }
    }
  }'


# Get payment status
echo "[9] Getting payment status..."
curl -s -X POST "$PROD_URL/external-retail-v3/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 9,
    "method": "tools/call",
    "params": {
      "name": "get_payment_status",
      "arguments": {
        "order_no": "RN-20001"
      }
    }
  }'


# Create refund
echo "[10] Creating refund..."
curl -s -X POST "$PROD_URL/external-retail-v3/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 10,
    "method": "tools/call",
    "params": {
      "name": "create_refund",
      "arguments": {
        "order_no": "RN-20001",
        "refund_amount": 50.00,
        "reason": "Customer not satisfied with product quality"
      }
    }
  }'


# Get Salesforce customer profile
echo "[11] Getting Salesforce customer profile..."
curl -s -X POST "$PROD_URL/external-retail-v3/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 11,
    "method": "tools/call",
    "params": {
      "name": "get_customer_profile",
      "arguments": {
        "customer_id": "CUST-1001"
      }
    }
  }'


# Get membership details
echo "[12] Getting membership details..."
curl -s -X POST "$PROD_URL/external-retail-v3/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 12,
    "method": "tools/call",
    "params": {
      "name": "get_membership_details",
      "arguments": {
        "customer_id": "CUST-1001"
      }
    }
  }'


# Add points to balance
echo "[13] Adding points to balance..."
curl -s -X POST "$PROD_URL/external-retail-v3/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 13,
    "method": "tools/call",
    "params": {
      "name": "add_points_to_balance",
      "arguments": {
        "customer_id": "CUST-1001",
        "points": 500,
        "reason": "Compensation for delivery delay"
      }
    }
  }'


# Get product details
echo "[14] Getting product details..."
curl -s -X POST "$PROD_URL/external-retail-v3/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 14,
    "method": "tools/call",
    "params": {
      "name": "get_product_details",
      "arguments": {
        "product_id": "PROD-1001"
      }
    }
  }'


# Check inventory
echo "[15] Checking inventory..."
curl -s -X POST "$PROD_URL/external-retail-v3/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 15,
    "method": "tools/call",
    "params": {
      "name": "check_inventory",
      "arguments": {
        "product_id": "PROD-1001",
        "location": "warehouse-east"
      }
    }
  }'


# Get promotion details
echo "[16] Getting promotion details..."
curl -s -X POST "$PROD_URL/external-retail-v3/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 16,
    "method": "tools/call",
    "params": {
      "name": "get_promotion_details",
      "arguments": {
        "promo_code": "SUMMER2024"
      }
    }
  }'


# Get discount application
echo "[17] Getting discount application..."
curl -s -X POST "$PROD_URL/external-retail-v3/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 17,
    "method": "tools/call",
    "params": {
      "name": "get_discount_application",
      "arguments": {
        "order_no": "RN-20001"
      }
    }
  }'


# Check warranty coverage
echo "[18] Checking warranty coverage..."
curl -s -X POST "$PROD_URL/external-retail-v3/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 18,
    "method": "tools/call",
    "params": {
      "name": "check_warranty_coverage",
      "arguments": {
        "product_serial": "SN-ABC123456"
      }
    }
  }'


# File warranty claim
echo "[19] Filing warranty claim..."
curl -s -X POST "$PROD_URL/external-retail-v3/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 19,
    "method": "tools/call",
    "params": {
      "name": "file_warranty_claim",
      "arguments": {
        "product_serial": "SN-ABC123456",
        "issue_description": "Product stopped working after 3 months of use",
        "customer_email": "john.smith@email.com"
      }
    }
  }'


# Create RMA
echo "[20] Creating RMA..."
curl -s -X POST "$PROD_URL/external-retail-v3/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 20,
    "method": "tools/call",
    "params": {
      "name": "create_rma",
      "arguments": {
        "order_no": "RN-20001",
        "return_reason": "Product defective",
        "items": [
          {
            "product_id": "PROD-1001",
            "quantity": 1
          }
        ]
      }
    }
  }'


# Get RMA status
echo "[21] Getting RMA status..."
curl -s -X POST "$PROD_URL/external-retail-v3/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 21,
    "method": "tools/call",
    "params": {
      "name": "get_rma_status",
      "arguments": {
        "rma_id": "RMA-001"
      }
    }
  }'


# Get installation job
echo "[22] Getting installation job..."
curl -s -X POST "$PROD_URL/external-retail-v3/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 22,
    "method": "tools/call",
    "params": {
      "name": "get_installation_job",
      "arguments": {
        "job_id": "JOB-001"
      }
    }
  }'


# Reschedule installation
echo "[23] Rescheduling installation..."
curl -s -X POST "$PROD_URL/external-retail-v3/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 23,
    "method": "tools/call",
    "params": {
      "name": "reschedule_installation",
      "arguments": {
        "job_id": "JOB-001",
        "new_date": "2024-12-28",
        "new_time": "14:00"
      }
    }
  }'


# Create replacement order
echo "[24] Creating replacement order..."
curl -s -X POST "$PROD_URL/external-retail-v3/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 24,
    "method": "tools/call",
    "params": {
      "name": "create_replacement_order",
      "arguments": {
        "original_order_no": "RN-20001",
        "replacement_items": [
          {
            "product_id": "PROD-1001",
            "quantity": 1
          }
        ],
        "reason": "Original item arrived damaged"
      }
    }
  }'


# Reship order
echo "[25] Reshipping order..."
curl -s -X POST "$PROD_URL/external-retail-v3/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 25,
    "method": "tools/call",
    "params": {
      "name": "reship_order",
      "arguments": {
        "order_no": "RN-20001",
        "reason": "Package lost in transit"
      }
    }
  }'


# Search Knowledge Base
echo "[26] Searching Knowledge Base..."
curl -s -X POST "$PROD_URL/external-retail-v3/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 26,
    "method": "tools/call",
    "params": {
      "name": "search_policy",
      "arguments": {
        "query": "return policy for electronics"
      }
    }
  }'


echo "=== List all domains ==="
curl -s "$PROD_URL/v1/agentic-rlgym/domains"


echo "=== Get sandbox metadata ==="
curl -s "$PROD_URL/external-retail-v3/sandbox/metadata"


echo "=== Get sandbox state by session ID ==="
curl -s "$PROD_URL/external-retail-v3/sandbox/retail-sandbox-001"


if [ "$ENABLE_LOGGING" = true ]; then
  echo ""
  echo "============================================"
  echo "Test completed at: $(date)"
  echo "Results saved to: $LOG_FILE"
  echo "============================================"
fi
