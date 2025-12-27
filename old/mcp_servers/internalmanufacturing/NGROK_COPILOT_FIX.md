# Fixing ngrok Warning Page in Copilot Studio

## The Problem
When using ngrok free tier, it shows a warning page for some requests, returning HTML instead of your API response. This causes the "GetInvokeServerPart1" error with HTML content.

## Quick Fix: Add Custom Header

### In Copilot Studio Connector Configuration:

1. Go to your Manufacturing MCP Server connector
2. In the **Definition** tab, find your action
3. Add a custom header:
   - **Header Name**: `ngrok-skip-browser-warning`
   - **Header Value**: `true`

### How to Add the Header:

1. In the action definition, go to **Request** section
2. Click **+ Import from sample** or **Edit**
3. Add headers section:
   ```json
   {
     "headers": {
       "Content-Type": "application/json",
       "ngrok-skip-browser-warning": "true"
     },
     "body": {
       "jsonrpc": "2.0",
       "method": "tools/call",
       "params": {
         "name": "",
         "arguments": {}
       },
       "id": 1
     }
   }
   ```

## Alternative Solutions

### 1. Use Cloudflare Tunnel (Free, No Warning Pages)

```bash
# Install cloudflared
brew install cloudflared

# Create tunnel (one-time setup)
cloudflared tunnel create manufacturing-mcp

# Run tunnel
cloudflared tunnel --url http://localhost:8002 run manufacturing-mcp
```

### 2. Use localtunnel

```bash
# Install
npm install -g localtunnel

# Run
lt --port 8002 --subdomain manufacturing-mcp
```

### 3. Use ngrok with Authentication (Bypasses Warning)

Add basic auth to ngrok:
```bash
ngrok http 8002 --basic-auth="user:password"
```

Then add Authorization header in Copilot Studio.

### 4. Upgrade to ngrok Paid Tier

Paid tiers don't show the warning page.

## Testing the Fix

After adding the header, test with Part 1:
```bash
curl -X POST https://your-ngrok-url.ngrok-free.app/{connectionId}/part1/ \
  -H "Content-Type: application/json" \
  -H "ngrok-skip-browser-warning: true" \
  -d '{"jsonrpc":"2.0","method":"tools/list","params":{},"id":1}'
```

Or Part 2:
```bash
curl -X POST https://your-ngrok-url.ngrok-free.app/{connectionId}/part2/ \
  -H "Content-Type: application/json" \
  -H "ngrok-skip-browser-warning: true" \
  -d '{"jsonrpc":"2.0","method":"tools/list","params":{},"id":1}'
```

Should return JSON, not HTML.

## Important Notes

1. **Port Configuration**: 
   - The copilot_wrapper runs on port 8002
   - ngrok should forward to port 8002:
   ```bash
   ngrok http 8002
   ```

2. **Empty Body Handling**: The server now properly handles:
   - Empty string body (`''`)
   - Empty JSON object (`{}`)
   - Missing method in JSON-RPC

3. **Production Recommendation**: For production use, consider:
   - ngrok paid tier
   - Cloudflare Tunnel (free and reliable)
   - Deploying to a cloud service with a public URL