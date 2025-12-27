#!/usr/bin/env python3
"""
Simple JWT Generator

Quick script to generate a JWT token for testing the Go JWT validator.
Minimal dependencies and straightforward usage.
"""

import os
import sys
import time
import json
import base64
import hmac
import hashlib


def base64url_encode(data):
    """Base64 URL encoding without padding."""
    if isinstance(data, str):
        data = data.encode('utf-8')
    return base64.urlsafe_b64encode(data).rstrip(b'=').decode('utf-8')


def generate_jwt_manual(secret_key, scope=None, expires_in=3600):
    """
    Generate JWT token manually without external dependencies.
    
    Args:
        secret_key (str): Secret key for signing
        scope (str): Optional scope claim
        expires_in (int): Expiration time in seconds
    
    Returns:
        str: JWT token
    """
    # Header
    header = {
        "alg": "HS256",
        "typ": "JWT"
    }
    
    # Payload
    payload = {
        "exp": int(time.time()) + expires_in,
        "iat": int(time.time()),
        "sub": "test-user"
    }
    
    if scope:
        payload["scope"] = scope
    
    # Encode header and payload
    header_encoded = base64url_encode(json.dumps(header, separators=(',', ':')))
    payload_encoded = base64url_encode(json.dumps(payload, separators=(',', ':')))
    
    # Create signature
    message = f"{header_encoded}.{payload_encoded}"
    signature = hmac.new(
        secret_key.encode('utf-8'),
        message.encode('utf-8'),
        hashlib.sha256
    ).digest()
    signature_encoded = base64url_encode(signature)
    
    # Combine parts
    token = f"{header_encoded}.{payload_encoded}.{signature_encoded}"
    return token


def main():
    # Get secret key from command line argument or environment
    secret_key = None
    
    # Check for command line argument
    if len(sys.argv) > 1:
        secret_key = sys.argv[1]
    else:
        # Fall back to environment variable
        secret_key = os.getenv("MS_LLM_PROXY_JWT_SECRET_KEY")
    
    if not secret_key:
        print("Error: Secret key required either as argument or MS_LLM_PROXY_JWT_SECRET_KEY environment variable")
        print("Usage: python simple_jwt_gen.py [secret_key]")
        exit(1)
    
    # Generate token
    token = generate_jwt_manual(secret_key)
    print(token)


if __name__ == "__main__":
    main()
