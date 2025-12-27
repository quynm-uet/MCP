# Troubleshooting Copilot Studio Connection

## "RequestFailureConnector request failed" Error

This error typically occurs when Copilot Studio cannot reach your MCP server. Here's how to diagnose and fix it:

## 1. Verify Local Server is Running

```bash
# Check if dual server is running
ps aux | grep dual_server.py

# Start the servers if not running
./start-dual-server.sh  # Starts dual_server on port 8001
python3 copilot_wrapper.py  # Starts wrapper on port 8002

# Test Part 1 endpoint
curl -X POST http://localhost:8002/part1/ \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"tools/list","params":{},"id":1}'

# Test Part 2 endpoint
curl -X POST http://localhost:8002/part2/ \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"tools/list","params":{},"id":1}'

# Health check
curl http://localhost:8002/health
```

## 2. Check ngrok Configuration

### Start ngrok:
```bash
ngrok http 8002  # Point to copilot_wrapper port
```

### Verify ngrok is working:
```bash
# Get current ngrok URL
curl -s http://localhost:4040/api/tunnels | jq -r '.tunnels[0].public_url'

# Test Part 1 through ngrok (replace with your URL)
curl -X POST https://your-ngrok-url.ngrok-free.app/test123/part1/ \
  -H "Content-Type: application/json" \
  -H "ngrok-skip-browser-warning: true" \
  -d '{}'
```

## 3. Copilot Studio Connector Configuration

### Correct Configuration:

1. **Host Format**
   - ✅ Correct: `your-ngrok-url.ngrok-free.app` (no https://)

2. **URL Pattern**
   - Part 1: `https://your-ngrok-url.ngrok-free.app/{connectionId}/part1/`
   - Part 2: `https://your-ngrok-url.ngrok-free.app/{connectionId}/part2/`

3. **Scheme**
   - ✅ HTTPS (always for ngrok)

4. **Authentication**
   - Must be set to "No authentication"

5. **Required Headers**
   - Add custom header: `ngrok-skip-browser-warning: true`

## 4. Common Issues and Solutions

### A. ERR_NGROK_3200 Error
- **Cause**: ngrok tunnel is offline
- **Fix**: Restart ngrok with `ngrok http 8002`
- **Verify**: Check `http://localhost:4040/api/tunnels`

### B. Empty JSON Body Error
- **Cause**: Copilot Studio sends `{}` instead of proper JSON-RPC
- **Fix**: The copilot_wrapper.py handles this automatically
- **Verify**: Check wrapper logs show "Empty body detected, converting to tools/list"

### C. "Not Acceptable" Error
- **Cause**: Missing Accept headers
- **Fix**: copilot_wrapper.py adds required headers automatically
- **Required**: `Accept: application/json, text/event-stream`

### D. Connection ID Issues
- **Pattern**: `/connectionId/part1/` where connectionId is replaced by Copilot
- **Example**: `/abc123/part1/` → forwards to `/part1/`

## 5. Monitor Server Logs

```bash
# Watch dual server logs
tail -f dual_server.log

# Watch wrapper logs
tail -f copilot_wrapper.log

# Check for connection attempts
grep "Connection ID:" copilot_wrapper.log
```

## 6. Testing the Complete Flow

### Step 1: Test Local Wrapper
```bash
curl -X POST http://localhost:8002/test/part1/ \
  -H "Content-Type: application/json" \
  -d '{}' | jq '.result.tools | length'
# Should return: 13
```

### Step 2: Test Through ngrok
```bash
curl -X POST https://your-ngrok-url.ngrok-free.app/test/part1/ \
  -H "Content-Type: application/json" \
  -H "ngrok-skip-browser-warning: true" \
  -d '{}' | jq '.result.tools | length'
# Should return: 13
```

### Step 3: Update OpenAPI Specs
1. Update host in `openapi-mcp-part1.yaml` and `openapi-mcp-part2.yaml`
2. Re-upload to Copilot Studio

## 7. Architecture Overview

```
Copilot Studio → ngrok (port 8002) → copilot_wrapper.py → dual_server.py (port 8001)
                                            ↓
                                    - Adds Accept headers
                                    - Converts {} to tools/list
                                    - Handles connection IDs
```

## 8. Quick Diagnostics

```bash
# Check all services
ps aux | grep -E "(dual_server|copilot_wrapper|ngrok)"

# Test complete chain
./test_copilot_chain.sh  # Create this script with all tests

# Restart everything
pkill -f dual_server.py
pkill -f copilot_wrapper.py
pkill -f ngrok
./start-dual-server.sh &
python3 copilot_wrapper.py &
ngrok http 8002 &
```

## 9. If Nothing Works

1. **Check ngrok status page**: https://dashboard.ngrok.com
2. **Try alternative tunneling**: See TUNNELING_ALTERNATIVES.md
3. **Enable debug logging**:
   ```python
   # In copilot_wrapper.py
   logging.basicConfig(level=logging.DEBUG)
   ```
4. **Verify JSON-RPC format** in actual Copilot requests

## Need More Help?

Share these details:
- Error message from Copilot Studio
- Contents of `copilot_wrapper.log`
- Output of `curl http://localhost:4040/api/tunnels`
- Your OpenAPI YAML configuration