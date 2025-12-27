MCP Core Library
================

Shared core for MCP mock tool servers.

Provides:
- In-memory DB with JSON seeding
- DB cache with TTL and sandbox helpers
- Auth and per-conversation DB middleware
- Base Tool class and registry discovery
- Test case loader/response provider utilities
- Server factory to build standardized FastAPI + MCP app

Usage:
- Add dependency to server package and import factory to build app.

