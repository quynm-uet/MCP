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
  LOG_FILE="external_booking_prod_${TIMESTAMP}.log"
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
curl -s -X POST "$PROD_URL/external-booking-v1/sandbox/init?sandbox_session_id=booking-sandbox-001" \
  -H "Content-Type: application/json" \
  -d '{"conversation_id": "booking-conv-001"}'


# Sandbox API with data patch
curl -s -X POST "$PROD_URL/external-booking-v1/sandbox/init?sandbox_session_id=booking-sandbox-002" \
  -H "Content-Type: application/json" \
  -d '{
    "conversation_id": "booking-conv-002",
    "data_patch": {
      "zendesk_users": [
        {
          "id": "999",
          "name": "Test Support Agent",
          "email": "test.agent@booking.com",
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
curl -s "$PROD_URL/external-booking-v1/get-database-by-conversation-id?conversation_id=booking-conv-001"


echo "=== Generate Data Patch (correct params) ==="
GENERATED_RESPONSE=$(curl -s -X POST "$PROD_URL/external-booking-v1/sandbox/generate_data_patch" \
  -H "Content-Type: application/json" \
  -d '{
    "domain": "external_booking_v1",
    "query": "Create a VIP customer with a hotel booking and pending payment dispute"
  }')

echo "$GENERATED_RESPONSE"

DATA_PATCH=$(echo "$GENERATED_RESPONSE" | jq -c '.data_patch')


echo "=== Apply Generated Data Patch to Sandbox ==="
curl -s -X POST "$PROD_URL/external-booking-v1/sandbox/init?sandbox_session_id=booking-sandbox-with-patch" \
  -H "Content-Type: application/json" \
  -d "{
    \"conversation_id\": \"booking-conv-with-patch\",
    \"data_patch\": $DATA_PATCH
  }"


echo "=== Verify Sandbox with Applied Patch ==="
curl -s "$PROD_URL/external-booking-v1/sandbox/booking-sandbox-with-patch"


# MCP API initialize session
CONV_ID="mcp-booking-$(date +%s)" && echo "" && echo "=== Step 1: Initialize session ===" 
curl -s -X POST "$PROD_URL/external-booking-v1/mcp/messages" \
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
curl -s -X POST "$PROD_URL/external-booking-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 2,
    "method": "tools/list",
    "params": {}
  }'


# Get Zendesk tables
echo "[3] Getting Zendesk tables..."
curl -s -X POST "$PROD_URL/external-booking-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 3,
    "method": "tools/call",
    "params": {
      "name": "zendesk_get_tables",
      "arguments": {}
    }
  }'


# Get Zendesk users
echo "[4] Getting Zendesk users..."
curl -s -X POST "$PROD_URL/external-booking-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 4,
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
echo "[5] Creating new Zendesk ticket..."
curl -s -X POST "$PROD_URL/external-booking-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 5,
    "method": "tools/call",
    "params": {
      "name": "zendesk_create_item",
      "arguments": {
        "item_type": "ticket",
        "table": "tickets",
        "item": {
          "subject": "Hotel booking modification request",
          "description": "Customer wants to extend stay by 2 additional nights",
          "status": "new",
          "priority": "normal",
          "type": "question",
          "requester_id": "1",
          "tags": ["booking", "modification", "hotel"]
        }
      }
    }
  }'


# Search hotels by location
echo "[6] Searching hotels by location..."
curl -s -X POST "$PROD_URL/external-booking-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 6,
    "method": "tools/call",
    "params": {
      "name": "booking_api_search_hotels_by_location",
      "arguments": {
        "city": "New York",
        "check_in_date": "2024-12-25",
        "check_out_date": "2024-12-28",
        "number_of_guests": 2
      }
    }
  }'


# Check hotel availability
echo "[7] Checking hotel availability..."
curl -s -X POST "$PROD_URL/external-booking-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 7,
    "method": "tools/call",
    "params": {
      "name": "booking_api_check_hotel_availability",
      "arguments": {
        "hotel_id": "HOTEL-001",
        "check_in_date": "2024-12-25",
        "check_out_date": "2024-12-28",
        "room_type": "deluxe"
      }
    }
  }'


# Get booking
echo "[8] Getting booking details..."
curl -s -X POST "$PROD_URL/external-booking-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 8,
    "method": "tools/call",
    "params": {
      "name": "booking_api_get_booking",
      "arguments": {
        "booking_id": "BK-20001"
      }
    }
  }'


# Get booking history
echo "[9] Getting booking history..."
curl -s -X POST "$PROD_URL/external-booking-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 9,
    "method": "tools/call",
    "params": {
      "name": "booking_api_get_booking_history",
      "arguments": {
        "customer_email": "john.smith@email.com"
      }
    }
  }'


# Modify booking
echo "[10] Modifying booking..."
curl -s -X POST "$PROD_URL/external-booking-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 10,
    "method": "tools/call",
    "params": {
      "name": "booking_api_modify_booking",
      "arguments": {
        "booking_id": "BK-20001",
        "modification_type": "extend_stay",
        "new_check_out_date": "2024-12-30"
      }
    }
  }'


# Get CRM customer profile
echo "[11] Getting CRM customer profile..."
curl -s -X POST "$PROD_URL/external-booking-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 11,
    "method": "tools/call",
    "params": {
      "name": "crm_api_get_customer_profile",
      "arguments": {
        "customer_email": "john.smith@email.com"
      }
    }
  }'


# Check VIP status
echo "[12] Checking VIP status..."
curl -s -X POST "$PROD_URL/external-booking-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 12,
    "method": "tools/call",
    "params": {
      "name": "crm_api_check_vip_status",
      "arguments": {
        "customer_email": "john.smith@email.com"
      }
    }
  }'


# Get customer preferences
echo "[13] Getting customer preferences..."
curl -s -X POST "$PROD_URL/external-booking-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 13,
    "method": "tools/call",
    "params": {
      "name": "crm_api_get_customer_preferences",
      "arguments": {
        "customer_email": "john.smith@email.com"
      }
    }
  }'


# Get hotel info
echo "[14] Getting hotel information..."
curl -s -X POST "$PROD_URL/external-booking-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 14,
    "method": "tools/call",
    "params": {
      "name": "hotel_partner_api_get_hotel_info",
      "arguments": {
        "hotel_id": "HOTEL-001"
      }
    }
  }'


# Get hotel contact
echo "[15] Getting hotel contact information..."
curl -s -X POST "$PROD_URL/external-booking-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 15,
    "method": "tools/call",
    "params": {
      "name": "hotel_partner_api_get_hotel_contact",
      "arguments": {
        "hotel_id": "HOTEL-001"
      }
    }
  }'


# Verify hotel availability
echo "[16] Verifying hotel availability..."
curl -s -X POST "$PROD_URL/external-booking-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 16,
    "method": "tools/call",
    "params": {
      "name": "hotel_partner_api_verify_availability",
      "arguments": {
        "hotel_id": "HOTEL-001",
        "booking_id": "BK-20001"
      }
    }
  }'


# Check payment status
echo "[17] Checking payment status..."
curl -s -X POST "$PROD_URL/external-booking-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 17,
    "method": "tools/call",
    "params": {
      "name": "payment_api_check_payment_status",
      "arguments": {
        "booking_id": "BK-20001"
      }
    }
  }'


# Get transaction history
echo "[18] Getting transaction history..."
curl -s -X POST "$PROD_URL/external-booking-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 18,
    "method": "tools/call",
    "params": {
      "name": "payment_api_get_transaction_history",
      "arguments": {
        "customer_email": "john.smith@email.com"
      }
    }
  }'


# Process refund
echo "[19] Processing refund..."
curl -s -X POST "$PROD_URL/external-booking-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 19,
    "method": "tools/call",
    "params": {
      "name": "payment_api_process_refund",
      "arguments": {
        "booking_id": "BK-20001",
        "refund_amount": 150.00,
        "reason": "Hotel overbooked, customer canceled"
      }
    }
  }'


# Generate invoice
echo "[20] Generating invoice..."
curl -s -X POST "$PROD_URL/external-booking-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 20,
    "method": "tools/call",
    "params": {
      "name": "payment_api_generate_invoice",
      "arguments": {
        "booking_id": "BK-20001"
      }
    }
  }'


# Get corporate account details
echo "[21] Getting corporate account details..."
curl -s -X POST "$PROD_URL/external-booking-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 21,
    "method": "tools/call",
    "params": {
      "name": "corporate_api_get_account_details",
      "arguments": {
        "corporate_account_id": "CORP-001"
      }
    }
  }'


# Verify corporate account status
echo "[22] Verifying corporate account status..."
curl -s -X POST "$PROD_URL/external-booking-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 22,
    "method": "tools/call",
    "params": {
      "name": "corporate_api_verify_account_status",
      "arguments": {
        "corporate_account_id": "CORP-001"
      }
    }
  }'


# Get corporate booking history
echo "[23] Getting corporate booking history..."
curl -s -X POST "$PROD_URL/external-booking-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 23,
    "method": "tools/call",
    "params": {
      "name": "corporate_api_get_corporate_booking_history",
      "arguments": {
        "corporate_account_id": "CORP-001",
        "start_date": "2024-01-01",
        "end_date": "2024-12-31"
      }
    }
  }'


# Validate booking reference
echo "[24] Validating booking reference..."
curl -s -X POST "$PROD_URL/external-booking-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 24,
    "method": "tools/call",
    "params": {
      "name": "lookup_validate_booking_reference",
      "arguments": {
        "booking_reference": "BK-20001"
      }
    }
  }'


# Lookup hotel ID
echo "[25] Looking up hotel ID..."
curl -s -X POST "$PROD_URL/external-booking-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 25,
    "method": "tools/call",
    "params": {
      "name": "lookup_lookup_hotel_id",
      "arguments": {
        "hotel_name": "Grand Plaza Hotel"
      }
    }
  }'


# Search Knowledge Base
echo "[26] Searching Knowledge Base..."
curl -s -X POST "$PROD_URL/external-booking-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 26,
    "method": "tools/call",
    "params": {
      "name": "knowledge_base_search_policy",
      "arguments": {
        "query": "cancellation policy hotel bookings"
      }
    }
  }'


# Search Zendesk articles
echo "[27] Searching Zendesk articles..."
curl -s -X POST "$PROD_URL/external-booking-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 27,
    "method": "tools/call",
    "params": {
      "name": "zendesk_search_articles",
      "arguments": {
        "query": "how to modify booking"
      }
    }
  }'


# Get group booking
echo "[28] Getting group booking..."
curl -s -X POST "$PROD_URL/external-booking-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 28,
    "method": "tools/call",
    "params": {
      "name": "booking_api_get_group_booking",
      "arguments": {
        "group_booking_id": "GB-001"
      }
    }
  }'


# Process charge dispute
echo "[29] Processing charge dispute..."
curl -s -X POST "$PROD_URL/external-booking-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 29,
    "method": "tools/call",
    "params": {
      "name": "payment_api_process_charge_dispute",
      "arguments": {
        "booking_id": "BK-20001",
        "dispute_reason": "Charged for services not received",
        "disputed_amount": 75.00
      }
    }
  }'


# Escalate to hotel
echo "[30] Escalating issue to hotel..."
curl -s -X POST "$PROD_URL/external-booking-v1/mcp/messages" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json,text/event-stream" \
  -H "x-ms-client-session-id: $CONV_ID" \
  -d '{
    "jsonrpc": "2.0",
    "id": 30,
    "method": "tools/call",
    "params": {
      "name": "hotel_partner_api_escalate_to_hotel",
      "arguments": {
        "hotel_id": "HOTEL-001",
        "booking_id": "BK-20001",
        "issue_description": "Customer reporting room cleanliness issues",
        "priority": "high"
      }
    }
  }'


echo "=== List all domains ==="
curl -s "$PROD_URL/v1/agentic-rlgym/domains"


echo "=== Get sandbox metadata ==="
curl -s "$PROD_URL/external-booking-v1/sandbox/metadata"


echo "=== Get sandbox state by session ID ==="
curl -s "$PROD_URL/external-booking-v1/sandbox/booking-sandbox-001"


if [ "$ENABLE_LOGGING" = true ]; then
  echo ""
  echo "============================================"
  echo "Test completed at: $(date)"
  echo "Results saved to: $LOG_FILE"
  echo "============================================"
fi

