#!/usr/bin/env python3
"""
Copilot Studio wrapper for dual MCP server
Handles missing or incorrect Accept headers from Copilot Studio
"""

import logging
from fastapi import FastAPI, Request, Response
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
import httpx
import json

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Copilot Studio MCP Wrapper",
    description="Wrapper to handle Copilot Studio requests",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Backend server URL
BACKEND_URL = "http://localhost:8001"

async def forward_request(path: str, request: Request):
    """Forward request to backend with proper headers."""
    try:
        # Read the request body
        body = await request.body()
        
        # Log incoming request
        logger.info(f"Incoming request to {path}")
        logger.info(f"Headers: {dict(request.headers)}")
        logger.info(f"Body: {body.decode() if body else 'empty'}")
        
        # Handle empty body or empty JSON object
        if not body or body == b'{}':
            logger.info("Empty body detected, converting to tools/list request")
            body = json.dumps({
                "jsonrpc": "2.0",
                "method": "tools/list",
                "id": 1
            }).encode()
        
        # Prepare headers for backend
        headers = dict(request.headers)
        # Always add the required Accept headers for MCP
        headers["accept"] = "application/json, text/event-stream"
        # Remove host header to avoid conflicts
        headers.pop("host", None)
        # Update content-length if we modified the body
        headers["content-length"] = str(len(body))
        
        # Forward to backend
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{BACKEND_URL}{path}",
                content=body,
                headers=headers,
                timeout=30.0
            )
            
            logger.info(f"Backend response status: {response.status_code}")
            logger.info(f"Backend response headers: {dict(response.headers)}")
            
            # Check if response is SSE
            content_type = response.headers.get("content-type", "")
            if "text/event-stream" in content_type:
                # Parse SSE and return as JSON
                content = response.text
                logger.info(f"SSE Response: {content[:500]}...")
                
                # Extract JSON from SSE format
                for line in content.split('\n'):
                    if line.startswith('data: '):
                        json_data = line[6:]  # Remove 'data: ' prefix
                        return Response(
                            content=json_data,
                            media_type="application/json",
                            headers={"ngrok-skip-browser-warning": "true"}
                        )
            else:
                # Return as-is
                response_headers = dict(response.headers)
                response_headers["ngrok-skip-browser-warning"] = "true"
                return Response(
                    content=response.content,
                    status_code=response.status_code,
                    headers=response_headers,
                    media_type=response.headers.get("content-type", "application/json")
                )
                
    except Exception as e:
        logger.error(f"Error forwarding request: {e}", exc_info=True)
        return Response(
            content=json.dumps({"error": str(e)}),
            status_code=500,
            media_type="application/json"
        )

@app.api_route("/{connection_id}/part1/", methods=["GET", "POST", "OPTIONS"])
async def part1_endpoint_with_id(connection_id: str, request: Request):
    """Handle Part 1 requests with connection ID."""
    logger.info(f"Connection ID: {connection_id}, Method: {request.method}")
    
    if request.method == "OPTIONS":
        return Response(
            status_code=200,
            headers={
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
                "Access-Control-Allow-Headers": "*",
                "ngrok-skip-browser-warning": "true"
            }
        )
    elif request.method == "GET":
        return Response(
            content='{"status": "ok", "endpoint": "part1"}',
            media_type="application/json",
            headers={"ngrok-skip-browser-warning": "true"}
        )
    
    return await forward_request("/part1/", request)

@app.api_route("/part1/", methods=["GET", "POST", "OPTIONS"])
async def part1_endpoint(request: Request):
    """Handle Part 1 requests without connection ID."""
    if request.method == "OPTIONS":
        return Response(
            status_code=200,
            headers={
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
                "Access-Control-Allow-Headers": "*",
                "ngrok-skip-browser-warning": "true"
            }
        )
    elif request.method == "GET":
        return Response(
            content='{"status": "ok", "endpoint": "part1"}',
            media_type="application/json",
            headers={"ngrok-skip-browser-warning": "true"}
        )
    
    return await forward_request("/part1/", request)

@app.api_route("/{connection_id}/part2/", methods=["GET", "POST", "OPTIONS"])
async def part2_endpoint_with_id(connection_id: str, request: Request):
    """Handle Part 2 requests with connection ID."""
    logger.info(f"Connection ID: {connection_id}, Method: {request.method}")
    
    if request.method == "OPTIONS":
        return Response(
            status_code=200,
            headers={
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
                "Access-Control-Allow-Headers": "*",
                "ngrok-skip-browser-warning": "true"
            }
        )
    elif request.method == "GET":
        return Response(
            content='{"status": "ok", "endpoint": "part2"}',
            media_type="application/json",
            headers={"ngrok-skip-browser-warning": "true"}
        )
    
    return await forward_request("/part2/", request)

@app.api_route("/part2/", methods=["GET", "POST", "OPTIONS"])
async def part2_endpoint(request: Request):
    """Handle Part 2 requests without connection ID."""
    if request.method == "OPTIONS":
        return Response(
            status_code=200,
            headers={
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
                "Access-Control-Allow-Headers": "*",
                "ngrok-skip-browser-warning": "true"
            }
        )
    elif request.method == "GET":
        return Response(
            content='{"status": "ok", "endpoint": "part2"}',
            media_type="application/json",
            headers={"ngrok-skip-browser-warning": "true"}
        )
    
    return await forward_request("/part2/", request)

@app.get("/health")
async def health():
    """Health check."""
    return {"status": "ok", "service": "copilot-wrapper"}

@app.api_route("/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "HEAD", "PATCH"])
async def catch_all(path: str, request: Request):
    """Catch all other requests for debugging."""
    logger.warning(f"Unhandled request: {request.method} /{path}")
    logger.warning(f"Headers: {dict(request.headers)}")
    return Response(
        content=f'{{"error": "Path not found: /{path}", "method": "{request.method}"}}',
        status_code=404,
        media_type="application/json",
        headers={"ngrok-skip-browser-warning": "true"}
    )

if __name__ == "__main__":
    import uvicorn
    logger.info("Starting Copilot Studio wrapper on port 8002")
    uvicorn.run(app, host="0.0.0.0", port=8002)