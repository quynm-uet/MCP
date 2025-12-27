# JWT Validation Service

A lightweight Go service that validates JWT tokens with HMAC signing (HS256/HS512) and enforces specific claims validation.

## Features

- JWT token validation using HMAC signing methods (HS256/HS512)
- Token expiration (TTL) validation
- Scope validation (requires "mscopilot" scope)
- RESTful API endpoints
- Health check endpoint
- Containerized deployment with Docker

## API Endpoints

### POST /validate-jwt
Validates a JWT token provided in the Authorization header.

**Request:**
```bash
curl -X POST http://localhost:8080/validate-jwt \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

**Response:**
- `200 OK`: Token is valid
  ```json
  <empty body>
  ```
- `401 Unauthorized`: Token is invalid
  ```json
  {"status": "invalid", "error": "error description"}
  ```

### GET /health
Health check endpoint.

**Response:**
```json
{"status": "healthy"}
```

## JWT Requirements

The service validates tokens with the following requirements:

1. **Signing Method**: Must use HMAC (HS256 or HS512)
2. **Expiration**: Token must not be expired (`exp` claim)
3. **Scope**: Token scope must be in the allowed scopes list (if configured)

## Environment Variables

- `JWT_SECRET_KEY` (required): The shared secret key for HMAC signing
- `PORT` (optional): Port to run the service on (default: 8080)
- `ALLOWED_SCOPES` (optional): Comma-separated list of allowed scopes (e.g., "mscopilot,admin,user"). If empty or not set, scope validation is disabled.

## Setup and Build

### Prerequisites

- Go 1.21 or later
- Docker (for containerized deployment)

### Local Development

1. **Clone and navigate to the service directory:**
   ```bash
   cd ms-llm-proxy/auth-jwt-validator
   ```

2. **Install dependencies:**
   ```bash
   go mod tidy
   ```

3. **Set environment variables:**
   ```bash
   export JWT_SECRET_KEY="your-secret-key-here"
   export PORT=8080  # optional
   export ALLOWED_SCOPES="mscopilot,admin"  # optional, comma-separated
   ```

4. **Run the service:**
   ```bash
   go run main.go
   ```

5. **Test the service:**
   ```bash
   # Health check
   curl http://localhost:8080/health
   
   # Validate token (replace with actual JWT)
   curl -X POST http://localhost:8080/validate-jwt \
     -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
   ```

### Building Binary

```bash
# Build for current platform
go build -o auth-jwt-validator main.go

# Build for Linux (useful for deployment)
CGO_ENABLED=0 GOOS=linux go build -a -installsuffix cgo -o auth-jwt-validator main.go
```

### Docker Deployment

1. **Build Docker image:**
   ```bash
   docker build -t auth-jwt-validator .
   ```

2. **Run container:**
   ```bash
   docker run -d \
     --name jwt-validator \
     -p 8080:8080 \
     -e JWT_SECRET_KEY="your-secret-key-here" \
     -e ALLOWED_SCOPES="mscopilot,admin" \
     auth-jwt-validator
   ```

3. **Test the containerized service:**
   ```bash
   curl http://localhost:8080/health
   ```

Create a `docker-compose.yml` file:

```yaml
version: '3.8'
services:
  jwt-validator:
    build: .
    ports:
      - "8080:8080"
    environment:
      - JWT_SECRET=your-secret-key-here
      - PORT=8080
      - ALLOWED_SCOPES=mscopilot,admin
    restart: unless-stopped
```

Run with:
```bash
docker-compose up -d
```

## Testing JWT Tokens

You can generate test JWT tokens using online tools like [jwt.io](https://jwt.io) or programmatically (use {root}/scripts/simple_jwt_gen.py):

**Example payload:**
```json
{
  "scope": "mscopilot",
  "exp": 1735689600,
  "iat": 1703980800,
  "sub": "test-user"
}
```

**Scope Configuration Examples:**

1. **Single scope:**
   ```bash
   export ALLOWED_SCOPES="mscopilot"
   ```

2. **Multiple scopes:**
   ```bash
   export ALLOWED_SCOPES="mscopilot,admin,user"
   ```

3. **No scope validation:**
   ```bash
   # Don't set ALLOWED_SCOPES or set it to empty
   export ALLOWED_SCOPES=""
   ```

Make sure to:
1. Use HMAC signing (HS256/HS512)
2. Include the `scope` claim that matches one of the allowed scopes (if scope validation is enabled)
3. Set appropriate expiration time (`exp` claim)
4. Use the same secret as the `JWT_SECRET` environment variable

## Production Considerations

1. **Security:**
   - Use a strong, randomly generated JWT secret
   - Keep the JWT secret secure and rotate it regularly
   - Consider using environment-specific secrets

2. **Monitoring:**
   - Monitor the `/health` endpoint
   - Log validation failures for security monitoring
   - Set up alerts for service availability

3. **Performance:**
   - The service is stateless and can be scaled horizontally
   - Consider adding rate limiting for production use
   - Monitor response times and error rates

## Troubleshooting

### Common Issues

1. **"JWT_SECRET environment variable is required"**
   - Ensure the `JWT_SECRET` environment variable is set

2. **"invalid token signature"**
   - Verify the JWT was signed with the same secret
   - Ensure you're using HMAC signing method (HS256/HS512)

3. **"invalid token" with valid signature**
   - Check if the token has expired (`exp` claim)
   - Verify the `scope` claim matches one of the allowed scopes (if scope validation is enabled)
   - Check service logs to see which scopes are configured

### Debugging

Enable verbose logging by modifying the service to log validation details (for development only).

### Deploy

Generate ca.crt (not used but needed for correct proxy config)
```
echo "Fetching CA certificate from Azure API Management..."
echo | openssl s_client -connect apim-bicrlorchestration.azure-api.net:443 -servername apim-bicrlorchestration.azure-api.net -showcerts 2>/dev/null | \
  sed -ne '/-BEGIN CERTIFICATE-/,/-END CERTIFICATE-/p' > full-chain.pem

# Extract intermediate and root CAs (skip the first certificate which is the server cert)
awk 'BEGIN {cert=0} /BEGIN CERTIFICATE/ {cert++} cert>1' full-chain.pem > ca.crt

# If ca.crt is empty, try getting Microsoft's root CAs
if [ ! -s ca.crt ]; then
    echo "   Downloading Microsoft Azure root CAs..."
    # DigiCert Global Root G2 (commonly used by Azure)
    curl -s https://www.digicert.com/CACerts/DigiCertGlobalRootG2.crt.pem -o ca.crt
```

Certs from client https://start.1password.com/open/i?a=NO5VF3BODRAPVMAIFNYA26XNWY&v=mlfb6wr26te46gkwpvsmqvhnay&i=srkkwnkbkksggf7ymb2fj6budq&h=toloka-ai.1password.com

Setting secrets
```
az keyvault secret set --vault-name "prod-tlk-csi-vlt" --name "prod-tlk-ms-llm-proxy-client-cert" --file client.crt

az keyvault secret set --vault-name "prod-tlk-csi-vlt" --name "prod-tlk-ms-llm-proxy-client-key" --file client.key

az keyvault secret set --vault-name "prod-tlk-csi-vlt" --name "prod-tlk-ms-llm-proxy-ca-cert" --file ca.crt
```

Proxy config can be found here [Git](https://github.com/toloka-dev/gitops/tree/main/prod-tlk-cluster/ms-llm-proxy) ([UI](https://argocd.toloka.network/applications/argocd/prod-tlk-cluster-ms-llm-proxy?view=tree&resource=)). Ask @acolar how to work with it. Or @shumeev can help.

Use {root}/scripts/release-image-auth-jwt-validator.sh to deploy new image of this validator.

### Testing full proxy

1. Place to .env MS_LLM_PROXY_JWT_SECRET_KEY from [Azure portal](https://portal.azure.com/#view/Microsoft_Azure_KeyVault/ListObjectVersionsRBACBlade/~/overview/objectType/secrets/objectId/https%3A%2F%2Fprod-tlk-csi-vlt.vault.azure.net%2Fsecrets%2Fprod-tlk-ms-llm-proxy-auth-jwt-secret/vaultResourceUri/%2Fsubscriptions%2F45aa53cd-dba5-4818-aa9b-5482a432164c%2FresourceGroups%2Fprod-tlk-aks-rg%2Fproviders%2FMicrosoft.KeyVault%2Fvaults%2Fprod-tlk-csi-vlt/vaultId/%2Fsubscriptions%2F45aa53cd-dba5-4818-aa9b-5482a432164c%2FresourceGroups%2Fprod-tlk-aks-rg%2Fproviders%2FMicrosoft.KeyVault%2Fvaults%2Fprod-tlk-csi-vlt/lifecycleState~/null)

2. Generate API key using command from repo root `python ./scripts/simple_jwt_gen.py {MS_LLM_PROXY_JWT_SECRET_KEY Value}`

3. Make curl request with following command:
```
curl -X POST "https://external-mock-mcp.toloka.cloud/llm-proxy/completions" \
  -H "Authorization: Bearer <JWT_FROM_PREVIOUS_STEP>" \
  -H "Content-Type: application/json" \
  -d "@ms-llm-proxy/auth-jwt-validator/test-input.json"
```

The response should look like:
```
{"choices": [{"content_filter_result": {"error": {"code": "content_filter_error", "message": "The contents are not filtered"}}, "content_filter_results": {}, "finish_reason": "stop", "index": 0, "logprobs": null, "message": {"annotations": [], "content": "Please provide the name or path of the file you want to delete from your cloud drive.", "refusal": null, "role": "assistant"}}], "created": 1761147758, "id": "chatcmpl-CTVGwtOak25TaCd6ovbwIe41FSe1E", "model": "gpt-41-global-nofilters", "object": "chat.completion", "prompt_filter_results": [{"prompt_index": 0, "content_filter_results": {}}], "system_fingerprint": "fp_f99638a8d7", "usage": {"completion_tokens": 20, "completion_tokens_details": {"accepted_prediction_tokens": 0, "audio_tokens": 0, "reasoning_tokens": 0, "rejected_prediction_tokens": 0}, "prompt_tokens": 883, "prompt_tokens_details": {"audio_tokens": 0, "cached_tokens": 0}, "total_tokens": 903}
```

### Testing MS endpoint without proxy

1. Download client.pem from [1password](https://start.1password.com/open/i?a=NO5VF3BODRAPVMAIFNYA26XNWY&v=mlfb6wr26te46gkwpvsmqvhnay&i=srkkwnkbkksggf7ymb2fj6budq&h=toloka-ai.1password.com)

2. Call
```
curl https://apim-bicrlorchestration.azure-api.net/BicRLOrchestration/completions --cert client.pem -d @ms-llm-proxy/auth-jwt-validator/test-input.json
```

If that doesn't work ask @shumeev if he has updates from the client or contact the client team