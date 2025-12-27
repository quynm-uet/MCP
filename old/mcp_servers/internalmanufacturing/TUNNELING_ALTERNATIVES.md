# Alternative Tunneling Solutions for Copilot Studio

Since ngrok free tier shows a warning page that Copilot Studio can't bypass, here are alternatives:

## 1. Cloudflare Tunnel (Recommended - Free, No Warning Pages)

```bash
# Install cloudflared
brew install cloudflared  # macOS
# or download from https://github.com/cloudflare/cloudflared/releases

# Login to Cloudflare (one-time)
cloudflared tunnel login

# Create a tunnel
cloudflared tunnel create manufacturing-mcp

# Run the tunnel
cloudflared tunnel --url http://localhost:80 run manufacturing-mcp

# You'll get a URL like: https://manufacturing-mcp.yourname.cloudflare.com
```

## 2. localtunnel (Free, No Warning Pages)

```bash
# Install
npm install -g localtunnel

# Run (with custom subdomain)
lt --port 80 --subdomain manufacturing-mcp

# You'll get: https://manufacturing-mcp.loca.lt
# Password will be shown in terminal - needed for first access
```

## 3. serveo.net (Free, SSH-based)

```bash
# No installation needed, just SSH
ssh -R 80:localhost:80 serveo.net

# You'll get a random URL like: https://xxxxx.serveo.net
```

## 4. bore.pub (Free, Simple)

```bash
# Install
cargo install bore-cli

# Run
bore local 80 --to bore.pub

# You'll get: https://bore.pub:XXXXX
```

## 5. Deploy to Cloud (Production Ready)

### Azure Container Instances (Quick Deploy)
```bash
# Build and push to Azure Container Registry
az acr build --registry yourregistry --image manufacturing-mcp .

# Deploy to ACI
az container create \
  --resource-group yourgroup \
  --name manufacturing-mcp \
  --image yourregistry.azurecr.io/manufacturing-mcp \
  --dns-name-label manufacturing-mcp \
  --ports 80
```

### Azure App Service
- Deploy as a containerized web app
- Built-in HTTPS support
- No tunneling needed

## 6. ngrok Paid Tier

If you prefer ngrok, the paid tier ($8/month) removes the warning page:
```bash
# With paid account
ngrok http 80 --domain=your-static-domain.ngrok.io
```

## Updating Copilot Studio

After choosing a tunneling solution:

1. Update the `host` in both YAML files:
   - `openapi-mcp-part1.yaml`
   - `openapi-mcp-part2.yaml`

2. Re-import into Copilot Studio

3. No special headers needed with these alternatives!

## Recommendation

For testing: **Cloudflare Tunnel** - It's free, reliable, and doesn't show warning pages.

For production: **Deploy to Azure** - Native cloud solution with proper security and scalability.