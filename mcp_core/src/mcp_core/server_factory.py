import importlib
import json
import logging
import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Dict, List, Optional

import mcp.types as types
from fastapi import FastAPI, HTTPException, Request, APIRouter
from fastapi.middleware.cors import CORSMiddleware
from mcp.server.lowlevel import Server
from mcp.server.streamable_http_manager import StreamableHTTPSessionManager
from pydantic import BaseModel, Field
from starlette.types import Receive, Scope, Send

from .db.cache import DatabaseCache
from .db.database import InMemoryDatabase
from .domain_config import DomainConfig
from .domain_registry import DomainConfigRegistry
from .middleware.auth import AuthMiddleware
from .middleware.conversation_db import DatabaseLoaderMiddleware
from .models.validation_models import (
    DatabaseResponse,
    DataPatchRequest,
    DomainItem,
    DomainsListResponse,
    GenerateDataPatchRequest,
    GenerateDataPatchResponse,
    GetRunResultsRequest,
    GetRunResultsResponse,
    GetSandboxStateResponse,
    InitSandboxMcpRequest,
    InitSandboxMcpResponse,
    SandboxInitRequest,
    SandboxMetadataResponse,
    SandboxResponse,
)
from .tool_registry import SANDBOX_TOOLS, get_mcp_tool_definitions, init_tool_registry, register_tool_set
from .toolset import ToolSet
from .utils.validation import (
    apply_golden_set_to_database,
    calculate_database_hash,
)
from .utils.diff import calculate_deep_diff
from .data_generator.generator import (
    run_data_generation_with_fallback,
    run_data_generation_agent_old,
    build_model_tools,
    build_empty_database_like,
)
from .search.typesense_registry import initialize_typesense_for_domain
import yaml

logger = logging.getLogger(__name__)
data_generator_config: Optional[Dict] = None


class ToolsSetConfig(BaseModel):
    """Configuration for a tool set namespace."""
    
    tools_path: str = Field(..., description="Path to the tools package directory")
    tools_import: str = Field(..., description="Python import path for the tools package")
    data_dir: str = Field(..., description="Path to the initial data directory")
    models_module: str = Field(..., description="Python import path for the models module")


def _generate_source_key_from_path(module_path: str) -> str:
    """
    Generate a stable source key from module path.
    
    Examples:
        mcp_tools_library.zendesk -> zendesk
        mcp_tools_library.external_retail_toolset.stripe -> external_retail_toolset_stripe
    """
    # Remove common prefixes
    path = module_path
    if path.startswith("mcp_tools_library."):
        path = path[len("mcp_tools_library."):]
    
    # Replace dots with underscores
    return path.replace(".", "_")


def _resolve_tool_set_config(namespace: str, module_path: str) -> ToolsSetConfig:
    """
    Resolve tool set configuration from module path.
    """
    try:
        module = importlib.import_module(module_path)
        if not hasattr(module, "__file__") or module.__file__ is None:
            raise ValueError(f"Module '{module_path}' has no __file__ attribute")

        module_dir = os.path.dirname(os.path.abspath(module.__file__))

        return ToolsSetConfig(
            tools_path=os.path.join(module_dir, "tools"),
            tools_import=f"{module_path}.tools",
            data_dir=os.path.join(module_dir, "initial_data"),
            models_module=f"{module_path}.models"
        )

    except ImportError as e:
        raise ValueError(
            f"Tool set '{namespace}': cannot import module '{module_path}'. "
            f"Make sure the module is installed and accessible. Error: {e}"
        )
    except Exception as e:
        raise ValueError(
            f"Tool set '{namespace}': error resolving configuration from '{module_path}': {e}"
        )


def _validate_and_apply_patch(db: InMemoryDatabase, patch: Dict) -> List[str]:
    """
    Validate and apply a data patch to a database.

    Args:
        db: Database instance to apply patch to
        patch: Dictionary mapping table names to lists of items

    Returns:
        List of validation error messages (empty if successful)
    """
    validation_errors = []
    for table_name, items in patch.items():
        if table_name == '_additional_sources':
            continue
        if not isinstance(items, list):
            validation_errors.append(
                f"Table '{table_name}' must contain a list of items"
            )
            continue
        
        model_cls = None
        
        # First try direct lookup in _stem_to_model_cls (more efficient)
        if table_name in db._stem_to_model_cls:
            model_cls = db._stem_to_model_cls[table_name]
        else:
            # Fallback to iteration
            for cls, stem in db._model_cls_to_stem.items():
                if stem == table_name:
                    model_cls = cls
                    break
        
        if model_cls is None:
            validation_errors.append(f"Unknown table '{table_name}'")
            continue
        
        try:
            if items:
                validated_objects = []
                for item in items:
                    validated_obj = model_cls.model_validate(item)
                    validated_objects.append(validated_obj)
                db.bulk_create(validated_objects)
        except (ValueError, Exception) as e:
            validation_errors.append(
                f"Validation error for table '{table_name}': {str(e)}"
            )
    return validation_errors


def _register_domain_endpoints(
    router: APIRouter,
    domain_config: DomainConfig,
    db_cache: DatabaseCache,
    data_generator_config: Optional[Dict],
    additional_sources: Dict[str, tuple[str, str]],
) -> None:
    """
    Register all HTTP endpoints for a specific domain on the provided router.
    
    Args:
        router: FastAPI APIRouter to register endpoints on
        domain_config: Configuration for this domain
        db_cache: Database cache instance
        data_generator_config: Optional data generator configuration
        additional_sources: Additional data sources for this domain
    """
    from fastapi.openapi.docs import get_swagger_ui_html, get_redoc_html
    from fastapi.responses import JSONResponse

    domain_name = domain_config.domain
    data_generation_rules = domain_config.data_generation_rules
    policy = domain_config.policy
    full_policy = domain_config.full_policy
    server_name = domain_config.server_name
    title = domain_config.title

    def _build_metadata_response() -> SandboxMetadataResponse:
        extracted_server_key = server_name
        for suffix in ["-mock-tools-server", "_mock_tools_server", "-server", "_server"]:
            if extracted_server_key.endswith(suffix):
                extracted_server_key = extracted_server_key[:-len(suffix)]
                break

        return SandboxMetadataResponse(
            **{
                "server_key": extracted_server_key,
                "server_title": title,
                "policy": full_policy or policy,
                "data_generation_rules": data_generation_rules,
                "document_store_url": (
                    "https://drive.google.com/drive/folders/"
                    "1XBlAAit6R1wRHV3DaUuvmZOChTe-zaAm?usp=drive_link"
                ),
                "agent_link": domain_config.agent_link,
            }
        )

    @router.get("/get-database-by-conversation-id", response_model=DatabaseResponse)
    async def get_database_by_conversation_id(
        conversation_id: str, request: Request
    ) -> DatabaseResponse:
        current_db = db_cache.get_or_create(conversation_id)
        current_hash = calculate_database_hash(current_db)
        current_state = current_db.to_state_dict()
        return DatabaseResponse(database_hash=current_hash, database_state=current_state)

    @router.get("/sandbox/init_database", response_model=SandboxResponse, deprecated=True)
    async def init_database(sandbox_session_id: str, request: Request) -> SandboxResponse:
        try:
            db_cache.clear_by_id(sandbox_session_id)
        except ValueError as e:
            raise HTTPException(status_code=409, detail=f"Cannot initialize sandbox: {str(e)}")
        sandbox_db = db_cache.get_or_create(sandbox_session_id, deletable=True)
        database_state = sandbox_db.to_state_dict()
        database_hash = calculate_database_hash(sandbox_db)
        return SandboxResponse(
            sandbox_session_id=sandbox_session_id,
            db=database_state,
            database_hash=database_hash
        )

    @router.post("/sandbox/apply_data_patch", response_model=SandboxResponse, deprecated=True)
    async def apply_data_patch(
        sandbox_session_id: str, data_patch: DataPatchRequest, request: Request
    ) -> SandboxResponse:
        temp_db = db_cache.get_fresh_initialized_database()
        validation_errors = _validate_and_apply_patch(temp_db, data_patch.db)
        if validation_errors:
            raise HTTPException(
                status_code=422,
                detail={"message": "Validation errors occurred", "errors": validation_errors},
            )
        try:
            db_cache.replace(sandbox_session_id, temp_db)
        except ValueError as e:
            raise HTTPException(status_code=409, detail=f"Cannot initialize sandbox: {str(e)}")
        database_state = temp_db.to_state_dict()
        database_hash = calculate_database_hash(temp_db)
        return SandboxResponse(
            sandbox_session_id=sandbox_session_id,
            db=database_state,
            database_hash=database_hash
        )


    @router.post("/sandbox/patch_existing", response_model=SandboxResponse)
    async def patch_existing_sandbox(
        sandbox_session_id: str, data: SandboxInitRequest
    ) -> SandboxResponse:
        try:
            existing_db = db_cache.get_existing(sandbox_session_id)
        except ValueError:
            raise HTTPException(status_code=404, detail=f"Sandbox session (conversation_id) not found")
        
        if data and data.data_patch:
            validation_errors = _validate_and_apply_patch(existing_db, data.data_patch)
            if validation_errors:
                raise HTTPException(
                    status_code=422,
                    detail={"message": "Validation errors occurred", "errors": validation_errors},
                )
        
        database_state = existing_db.to_state_dict()
        database_hash = calculate_database_hash(existing_db)
        return SandboxResponse(
            sandbox_session_id=sandbox_session_id,
            db=database_state,
            database_hash=database_hash
        )


    @router.post(
        "/sandbox/generate_data_patch",
        response_model=GenerateDataPatchResponse,
    )
    async def generate_data_patch(
        data: GenerateDataPatchRequest, request: Request
    ) -> GenerateDataPatchResponse:
        # Check if we should use the new MLHub data generator
        use_mlhub = os.environ.get("USE_MLHUB_DATA_PATCH_GENERATOR") == "1"
        
        if use_mlhub:
            # New implementation with MLHub
            if data_generator_config is None:
                raise HTTPException(
                    status_code=503,
                    detail=(
                        "Data generator is not configured. "
                        "Please provide data_generator_config_path when creating the server."
                    )
                )
            result_db = await run_data_generation_with_fallback(
                query=data.query,
                additional_sources=additional_sources,
                data_generation_rules=(data_generation_rules or ""),
                domain=domain_name or "",
                config=data_generator_config,
                monday_subitem_id=data.monday_subitem_id,
                project_id=data.project_id,
                source=data.source,
                policy=full_policy or policy or "",
            )
            new_state = result_db.to_state_dict()
            return GenerateDataPatchResponse(data_patch=new_state)
        else:
            # Legacy implementation (default)
            # Create a temp working copy of the current DB (for compatibility validation)
            current_db = db_cache.get_fresh_initialized_database()
            current_state = current_db.to_state_dict()

            # Create an empty DB (same models, no data) to accumulate new items
            empty_new_db = build_empty_database_like(db_cache.data_dir, db_cache.additional_sources)

            # Build dynamic model tools bound to both DBs
            model_tools = build_model_tools(current_db, empty_new_db)

            # Run the agent to generate data according to the user query
            await run_data_generation_agent_old(
                query=data.query,
                model_tools=model_tools,
                example_db_state=current_state,
                data_generation_rules=(data_generation_rules or ""),
                domain=domain_name or "",
                policy=full_policy or policy or "",
            )

            # Return accumulated data in the empty_new_db as a data patch
            new_state = empty_new_db.to_state_dict()
            return GenerateDataPatchResponse(data_patch=new_state)

    @router.post("/sandbox/init", response_model=SandboxResponse)
    async def sandbox_init(
        sandbox_session_id: str, data: SandboxInitRequest | None = None
    ) -> SandboxResponse:
        temp_db = db_cache.get_fresh_initialized_database()
        
        if data and data.data_patch:
            validation_errors = _validate_and_apply_patch(temp_db, data.data_patch)
            if validation_errors:
                raise HTTPException(
                    status_code=422,
                    detail={"message": "Validation errors occurred", "errors": validation_errors},
                )
        try:
            db_cache.replace(sandbox_session_id, temp_db)
        except ValueError as e:
            raise HTTPException(status_code=409, detail=f"Cannot initialize sandbox: {str(e)}")
        database_state = temp_db.to_state_dict()
        database_hash = calculate_database_hash(temp_db)
        return SandboxResponse(
            sandbox_session_id=sandbox_session_id,
            db=database_state,
            database_hash=database_hash
        )

    @router.get("/sandbox/metadata", response_model=SandboxMetadataResponse)
    async def get_sandbox_metadata(request: Request) -> SandboxMetadataResponse:
        return _build_metadata_response()

    @router.get("/sandbox/{sandbox_session_id}", response_model=SandboxResponse)
    async def get_sandbox_state(sandbox_session_id: str, request: Request) -> SandboxResponse:
        try:
            sandbox_db = db_cache.get_existing(sandbox_session_id)
        except ValueError as e:
            raise HTTPException(status_code=404, detail=f"Sandbox session not found: {str(e)}")
        database_state = sandbox_db.to_state_dict()
        database_hash = calculate_database_hash(sandbox_db)
        return SandboxResponse(
            sandbox_session_id=sandbox_session_id,
            db=database_state,
            database_hash=database_hash
        )
    
    # Documentation endpoints (docs, redoc, openapi)
    # These are registered per-domain so each domain has its own documentation
    @router.get("/docs", include_in_schema=False)
    async def get_swagger_docs():
        return get_swagger_ui_html(
            openapi_url=f"{domain_config.http_mount_path}/openapi.json",
            title=f"{title} - Swagger UI",
        )
    
    @router.get("/redoc", include_in_schema=False)
    async def get_redoc_docs():
        return get_redoc_html(
            openapi_url=f"{domain_config.http_mount_path}/openapi.json",
            title=f"{title} - ReDoc",
        )
    
    @router.get("/openapi.json", include_in_schema=False)
    async def get_openapi_schema(request: Request):
        # Get the main app from the router's parent
        app = request.app
        # Generate OpenAPI schema for this domain's routes
        # Filter routes that belong to this domain
        openapi_schema = app.openapi()
        
        # Customize the schema for this domain
        openapi_schema["info"]["title"] = title
        openapi_schema["info"]["description"] = domain_config.description
        openapi_schema["info"]["version"] = domain_config.version
        
        # Filter paths to only include those for this domain
        domain_prefix = domain_config.http_mount_path
        filtered_paths = {
            path: content
            for path, content in openapi_schema.get("paths", {}).items()
            if path.startswith(domain_prefix)
        }
        openapi_schema["paths"] = filtered_paths
        
        return JSONResponse(openapi_schema)


def create_mcp_app(
    *,
    domain_registry: DomainConfigRegistry,
    enable_sandbox_mcp_tools: bool = False,
    data_generator_config_path: Optional[str] = None,
) -> tuple[Server, FastAPI]:

    logging.basicConfig(level=logging.DEBUG)

    # Read server base host from environment variable, default to http://localhost:8080
    server_base_host = os.environ.get("SERVER_BASE_HOST", "http://localhost:8080")
    logger.info(f"Using SERVER_BASE_HOST: {server_base_host}")

    # Check if we're running in stdio mode with a specific domain
    stdio_domain = os.environ.get("MCP_DOMAIN")
    if stdio_domain:
        logger.info(f"Running in stdio mode with domain filter: {stdio_domain}")

    # Use domain registry
    all_domains = domain_registry.get_all_domains()
    if not all_domains:
        raise ValueError("DomainConfigRegistry is empty. At least one domain must be registered.")

    # Use the first domain as primary (for backward compatibility and shared resources)
    # If stdio_domain is specified, use that domain as primary
    if stdio_domain:
        primary_domain = domain_registry.get_by_domain(stdio_domain)
        if primary_domain is None:
            raise ValueError(f"Domain '{stdio_domain}' not found in registry")
        logger.info(f"Using stdio domain '{stdio_domain}' as primary domain")
    else:
        primary_domain = all_domains[0]
    
    version = primary_domain.version

    logger.info(f"Using domain registry with {len(all_domains)} domain(s), primary: {primary_domain.domain}")
    
    # Collect tools from ALL domains and track domain->tools mapping
    # If stdio_domain is set, only process that specific domain
    domain_toolsets: Dict[str, List[ToolSet]] = {}
    all_toolsets_global: List[tuple[Optional[str], ToolsSetConfig, str]] = []  # (namespace, config, domain)
    
    # Filter domains based on stdio mode
    domains_to_process = [primary_domain] if stdio_domain else all_domains
    logger.info(f"Processing {len(domains_to_process)} domain(s) for tool registration")
    
    for domain_config in domains_to_process:
        extra_tools = domain_config.extra_tools
        
        # Normalize extra_tools to list of ToolSet objects
        normalized_toolsets: List[ToolSet] = []
        if extra_tools:
            if isinstance(extra_tools, dict):
                # Legacy format: dict[str, str] - convert to ToolSet list
                logger.warning(
                    f"Domain '{domain_config.domain}': Using deprecated extra_tools format (dict). "
                    f"Please migrate to list[ToolSet] format for better control."
                )
                normalized_toolsets = [
                    ToolSet(path=module_path, namespace=namespace)
                    for namespace, module_path in extra_tools.items()
                ]
            elif isinstance(extra_tools, list):
                # New format: list[ToolSet]
                normalized_toolsets = extra_tools
            else:
                raise ValueError(
                    f"Domain '{domain_config.domain}': extra_tools must be either "
                    f"dict[str, str] or list[ToolSet], got {type(extra_tools)}"
                )
        
        domain_toolsets[domain_config.domain] = normalized_toolsets
        
        # Resolve toolset configurations for this domain
        for toolset in normalized_toolsets:
            namespace_display = toolset.namespace if toolset.namespace else "root"
            try:
                config = _resolve_tool_set_config(namespace_display, toolset.path)
                all_toolsets_global.append((toolset.namespace, config, domain_config.domain))
            except ValueError as e:
                logger.error(
                    f"Domain '{domain_config.domain}', toolset '{namespace_display}': "
                    f"Error resolving configuration: {e}"
                )
                raise
    
    # Keep resolved_extra_tools for primary domain backward compatibility (kept for potential future use)
    # resolved_extra_tools: List[tuple[Optional[str], ToolsSetConfig]] = [
    #     (namespace, config) for namespace, config, domain in all_toolsets_global
    #     if domain == primary_domain.domain
    # ]

    mcp_server = Server(name=primary_domain.server_name)

    def get_domain_from_request() -> str:
        """
        Extract domain from request context.
        
        Returns:
            Domain identifier (defaults to primary domain if not found)
        """
        # Handle stdio mode first - this should work for MCP tool calls
        if stdio_domain:
            logger.debug(f"Using stdio_domain: {stdio_domain}")
            return stdio_domain
        
        # Get request from context
        request = (
            getattr(mcp_server.request_context, 'request', None)
            if hasattr(mcp_server, 'request_context')
            else None
        )
        
        if request is None:
            return primary_domain.domain
        
        # Determine domain from request path
        request_path = str(request.url.path) if hasattr(request.url, 'path') else ""
        
        # Check which domain path this request matches
        for domain_config in all_domains:
            if request_path.startswith(domain_config.http_mount_path):
                return domain_config.domain
        
        # Default to primary domain
        return primary_domain.domain

    def get_request_context_info():
        """
        Extract request context information safely, handling cases where
        request context might be None.

        Returns:
            tuple: (conversation_id, database, domain) where conversation_id is a string,
            database is the DB instance, and domain is the domain identifier
        """
        # Handle case where request context might be None
        request = (
            getattr(mcp_server.request_context, 'request', None)
            if hasattr(mcp_server, 'request_context')
            else None
        )

        # Extract conversation ID with fallback to default
        conversation_id = "default"
        if request is not None:
            conversation_id = request.headers.get("x-ms-client-session-id", "default")
        
        # Get domain
        domain = get_domain_from_request()

        # Get database from request state or fallback to domain cache
        db = None
        if request is not None and hasattr(request, 'state'):
            db = getattr(request.state, "database", None)

        if db is None:
            # Get domain-specific cache
            domain_cache = domain_registry.get_cache(domain)
            if domain_cache is None:
                raise RuntimeError(f"No database cache found for domain '{domain}'")
            
            db = domain_cache.get_or_create(conversation_id, deletable=True)
            # Only set state if request exists
            if request is not None and hasattr(request, 'state'):
                setattr(request.state, "database", db)

        return conversation_id, db, domain

    async def init_sandbox_mcp(conversation_id: str, arguments: InitSandboxMcpRequest) -> list[types.TextContent]:
        logger.info("=== __init_sandbox called ===")
        logger.debug(f"Conversation ID: {conversation_id}")
        
        # Get domain from request context
        domain = get_domain_from_request()
        logger.info(f"Determined domain: {domain}")
        
        # Get domain-specific database cache
        domain_cache = domain_registry.get_cache(domain)
        if domain_cache is None:
            raise RuntimeError(f"No database cache found for domain '{domain}'")
        
        logger.info(f"Using domain-specific cache for domain '{domain}'")
        
        # Log available tables in the database for debugging
        temp_db_debug = domain_cache.get_fresh_initialized_database()
        logger.info(f"Available tables in domain '{domain}' database: {list(temp_db_debug._stem_to_model_cls.keys())}")
        
        # Log available tools
        tool_map = get_tool_map(domain=domain)
        logger.info(f"Total tools available: {len(tool_map)}")
        logger.info(f"Tool names: {list(tool_map.keys())}")

        # Initialize sandbox database using domain-specific cache
        temp_db = domain_cache.get_fresh_initialized_database()
        if arguments.data_patch:
            validation_errors = _validate_and_apply_patch(temp_db, arguments.data_patch)
            if validation_errors:
                raise ValueError(f"Validation errors: {validation_errors}")
        # Use force=True to replace even if database was created by middleware as not deletable
        domain_cache.replace(conversation_id, temp_db, force=True)

        sandbox_init_result = SandboxResponse(
            sandbox_session_id=conversation_id,
            db=temp_db.to_state_dict(),
            database_hash=calculate_database_hash(temp_db)
        )
        golden_test_case = arguments.golden_test_case or {}
        logger.info(f"Golden test case: {golden_test_case}")

        # Build response based on format
        if arguments.return_golden:
            # Legacy format: calculate and return golden data in init response
            sandbox_db = domain_cache.get_existing(conversation_id)
            logger.info(f"Sandbox DB state: {sandbox_db.to_state_dict()}")

            # Create a golden DB same way as sandbox was created
            golden_db = domain_cache.get_fresh_initialized_database()

            # Apply data patch to golden DB (same as was applied to sandbox)
            data_patch = arguments.data_patch or {}
            if data_patch:
                validation_errors = _validate_and_apply_patch(golden_db, data_patch)
                if validation_errors:
                    logger.error(f"Validation errors when applying data patch to golden DB: {validation_errors}")

            # Apply golden test case to golden DB
            if golden_test_case:
                golden_db = await apply_golden_set_to_database(
                    golden_db,
                    golden_test_case,
                    get_tool_map(domain=domain)
                )
            logger.info(f"Golden DB state after applying test case: {golden_db.to_state_dict()}")

            init_result = InitSandboxMcpResponse(
                db=sandbox_init_result.db,
                database_hash=sandbox_init_result.database_hash,
                golden_db=golden_db.to_state_dict(),
                golden_db_hash=calculate_database_hash(golden_db)
            )
            logger.info("=== __init_sandbox completed successfully (legacy format) ===")
        else:
            # New format: don't return golden data in init
            init_result = InitSandboxMcpResponse(
                db=sandbox_init_result.db,
                database_hash=sandbox_init_result.database_hash
            )
            logger.info("=== __init_sandbox completed successfully (new format) ===")
        
        return [types.TextContent(
            type="text",
            text=json.dumps(init_result.model_dump(mode='json'))
        )]

    async def get_sandbox_state_mcp(conversation_id: str) -> list[types.TextContent]:
        """Get current sandbox state without golden data (legacy compatibility)."""
        logger.info("=== __get_sandbox_state called ===")
        logger.info(f"Conversation ID: {conversation_id}")
        
        # Get domain from request context
        domain = get_domain_from_request()
        
        # Get domain-specific database cache
        domain_cache = domain_registry.get_cache(domain)
        if domain_cache is None:
            raise RuntimeError(f"No database cache found for domain '{domain}'")
        
        # Get current database state
        current_db = domain_cache.get_existing(conversation_id)
        db_state = current_db.to_state_dict()
        db_hash = calculate_database_hash(current_db)
        
        response = GetSandboxStateResponse(
            db=db_state,
            database_hash=db_hash
        )
        
        logger.info("=== __get_sandbox_state completed successfully ===")
        logger.info(f"Database hash: {db_hash}")
        
        return [types.TextContent(
            type="text",
            text=json.dumps(response.model_dump(mode='json'))
        )]

    async def get_run_results(conversation_id: str, arguments: GetRunResultsRequest) -> list[types.TextContent]:
        logger.info("=== __get_run_results called ===")
        logger.info(f"Conversation ID: {conversation_id}")
        logger.info(f"Arguments: {arguments}")
        
        # Get domain from request context
        domain = get_domain_from_request()
        
        # Get domain-specific database cache
        domain_cache = domain_registry.get_cache(domain)
        if domain_cache is None:
            raise RuntimeError(f"No database cache found for domain '{domain}'")
        
        # Get current result database
        result_db = domain_cache.get_existing(conversation_id)
        result_db_state = result_db.to_state_dict()
        result_db_hash = calculate_database_hash(result_db)
        
        # Calculate golden database from scratch based on initial state + golden test case
        logger.info("Calculating golden DB from initial state + golden test case")
        golden_db = domain_cache.get_fresh_initialized_database()
        
        # Apply data patch to golden DB (same as was applied to result DB initially)
        data_patch = arguments.data_patch or {}
        if data_patch:
            validation_errors = _validate_and_apply_patch(golden_db, data_patch)
            if validation_errors:
                logger.error(f"Validation errors when applying data patch to golden DB: {validation_errors}")
        
        # Apply golden test case to golden DB
        golden_test_case = arguments.golden_test_case or {}
        if golden_test_case:
            golden_db = await apply_golden_set_to_database(
                golden_db,
                golden_test_case,
                get_tool_map(domain=domain)
            )
        
        golden_db_state = golden_db.to_state_dict()
        golden_db_hash = calculate_database_hash(golden_db)
        
        # Calculate diff
        diff_items = calculate_deep_diff(result_db_state, golden_db_state)
        
        response = GetRunResultsResponse(
            result_db_state=result_db_state,
            result_db_hash=result_db_hash,
            golden_db_state=golden_db_state,
            golden_db_hash=golden_db_hash,
            diff=diff_items
        )
        
        logger.info("=== __get_run_results completed successfully ===")
        logger.info(f"Result DB hash: {result_db_hash}")
        logger.info(f"Golden DB hash: {golden_db_hash}")
        logger.info(f"Diff count: {len(diff_items)}")
        
        return [types.TextContent(
            type="text",
            text=json.dumps(response.model_dump(mode='json'))
        )]

    @mcp_server.call_tool()
    async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:
        conversation_id, db, domain = get_request_context_info()
        logger.info(f"Conversation ID: {conversation_id}")
        logger.info(f"Domain: {domain}")
        if enable_sandbox_mcp_tools:
            if name == "__init_sandbox":
                return await init_sandbox_mcp(conversation_id, InitSandboxMcpRequest(**arguments))
            elif name == "__get_sandbox_state":
                return await get_sandbox_state_mcp(conversation_id)
            elif name == "__get_run_results":
                return await get_run_results(conversation_id, GetRunResultsRequest(**arguments))
        tool_map = get_tool_map(domain=domain)
        tool = tool_map.get(name)
        if tool is None:
            raise ValueError(f"Unknown tool: {name}")
        result = await tool.run_with_validation(db, arguments)
        return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

    @mcp_server.list_tools()
    async def list_tools() -> list[types.Tool]:
        # Get domain from request context
        current_domain = get_domain_from_request()
        logger.info(f"list_tools called for domain: {current_domain}")

        # Get tool definitions for this domain
        domain_tools = get_mcp_tool_definitions(domain=current_domain)
        
        logger.info(f"Returning {len(domain_tools)} tools for domain '{current_domain}'")

        # Add sandbox tools if enabled
        additional_tools = []
        if enable_sandbox_mcp_tools:
            additional_tools = SANDBOX_TOOLS

        return domain_tools + additional_tools

    session_manager = StreamableHTTPSessionManager(
        app=mcp_server,
        event_store=None,
        json_response=False,
        stateless=True,
    )

    async def handle_streamable_http(scope: Scope, receive: Receive, send: Send) -> None:
        await session_manager.handle_request(scope, receive, send)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        async with session_manager.run():
            logger.info("Application started with StreamableHTTP session manager!")
            try:
                yield
            finally:
                logger.info("Application shutting down...")

    # Create FastAPI app without hardcoded docs URLs
    # Docs will be available at each domain path (e.g., /external-retail-v3/docs)
    app = FastAPI(
        title=f"MCP Mock Tools Server ({len(all_domains)} domain(s))",
        description="Multi-domain MCP mock tools server",
        version=version,
        lifespan=lifespan,
        debug=True,
        docs_url=None,  # Will be set per domain via routers
        redoc_url=None,
        openapi_url=None,
    )

    app.add_middleware(AuthMiddleware)

    # Prepare additional_sources for namespace tool sets
    # Check for model name conflicts - only within the same source_key
    def build_additional_sources_for_domain(
        domain_name: str,
        toolsets: List[tuple[Optional[str], ToolsSetConfig, str]]
    ) -> Dict[str, tuple[str, str]]:
        """Build additional_sources dict for a specific domain from its toolsets."""
        sources = {}
        model_class_registry: Dict[type, tuple[Optional[str], str]] = {}
        
        # Filter toolsets for this domain
        domain_toolsets = [(ns, cfg) for ns, cfg, dom in toolsets if dom == domain_name]
        
        for namespace, config in domain_toolsets:
            # Generate source key: use namespace if provided, otherwise generate from module path
            if namespace:
                source_key = namespace
            else:
                source_key = _generate_source_key_from_path(config.models_module)
            
            # Optional: Check for duplicate model classes (same exact class registered twice)
            try:
                models_module = importlib.import_module(config.models_module)
                for name in dir(models_module):
                    obj = getattr(models_module, name)
                    if (
                        isinstance(obj, type)
                        and hasattr(obj, "__mro__")
                        and any(base.__name__ == "BaseModel" for base in obj.__mro__)
                        and obj.__module__ == models_module.__name__
                    ):
                        # Check if this exact class was already registered
                        if obj in model_class_registry:
                            prev_namespace, prev_module = model_class_registry[obj]
                            prev_source = f"namespace '{prev_namespace}'" if prev_namespace else "root"
                            new_source = f"namespace '{namespace}'" if namespace else "root"
                            logger.warning(
                                f"Model class '{name}' from '{config.models_module}' is being "
                                f"registered multiple times (in {prev_source} and {new_source}). "
                                f"This is usually fine if intentional, but may indicate duplicate configuration."
                            )
                        else:
                            model_class_registry[obj] = (namespace, config.models_module)
            except ImportError as e:
                logger.warning(f"Could not import models module '{config.models_module}' for validation: {e}")
            
            sources[source_key] = (
                config.data_dir,
                config.models_module
            )
        
        return sources
    
    # Create domain-specific database caches
    # Each domain gets its own DatabaseCache with appropriate toolsets
    logger.info("Creating domain-specific database caches...")
    
    for domain_config in all_domains:
        # Build additional_sources specific to this domain
        domain_additional_sources = build_additional_sources_for_domain(
            domain_config.domain,
            all_toolsets_global
        )
        
        # Create a database cache for this domain
        domain_cache = DatabaseCache(
            data_dir=None,  # Data comes from toolsets via additional_sources
            ttl_seconds=24 * 60 * 60,
            additional_sources=domain_additional_sources,
            domain=domain_config.domain,
            domain_version=version
        )
        
        # Register the cache in the domain registry
        domain_registry.register_cache(domain_config.domain, domain_cache)
        logger.info(
            f"Created database cache for domain '{domain_config.domain}' "
            f"with {len(domain_additional_sources)} source(s)"
        )
        
        # Initialize Typesense for this domain if snippets are provided
        if domain_config.knowledge_base_snippets:
            logger.info(
                f"Initializing Typesense for domain '{domain_config.domain}' "
                f"with {len(domain_config.knowledge_base_snippets)} snippet(s)"
            )
            
            # Get Typesense connection details from environment
            typesense_host = os.environ.get("TYPESENSE_HOST", "127.0.0.1")
            typesense_port = int(os.environ.get("TYPESENSE_PORT", "8108"))
            typesense_timeout = float(os.environ.get("TYPESENSE_TIMEOUT", "30.0"))
            
            # Get API key from environment
            typesense_api_key = os.environ.get("TYPESENSE_API_KEY", "xyz")
            
            typesense_client = initialize_typesense_for_domain(
                domain=domain_config.domain,
                snippets=domain_config.knowledge_base_snippets,
                host=typesense_host,
                port=typesense_port,
                timeout=typesense_timeout,
                api_key=typesense_api_key,
            )
            
            if typesense_client:
                logger.info(f"Typesense successfully initialized for domain '{domain_config.domain}'")
            else:
                logger.warning(
                    f"Typesense initialization failed for domain '{domain_config.domain}'. "
                    f"Knowledge base search will use fallback method."
                )
        else:
            logger.info(
                f"Domain '{domain_config.domain}' has no knowledge base snippets, "
                f"skipping Typesense initialization"
            )

    # Load data generator configuration if provided
    global data_generator_config
    if data_generator_config_path:
        try:
            with open(data_generator_config_path, 'r') as f:
                data_generator_config = yaml.safe_load(f)
            logger.info(f"Loaded data generator config from: {data_generator_config_path}")
        except Exception as e:
            logger.error(f"Failed to load data generator config from {data_generator_config_path}: {e}")
            raise
    else:
        logger.warning("No data generator config provided, /sandbox/generate_data_patch endpoint will not work")
        data_generator_config = None

    # Pass the domain registry to middleware so it can use domain-specific caches
    app.add_middleware(
        DatabaseLoaderMiddleware, 
        domain_registry=domain_registry
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.middleware("http")
    async def log_requests(request: Request, call_next):
        logger.info(f"Incoming request: {request.method} {request.url}")
        try:
            response = await call_next(request)
            logger.info(f"Response status: {response.status_code}")
            return response
        except Exception as e:
            logger.error(f"Error handling request: {e}", exc_info=True)
            raise

    @app.get("/health")
    async def health() -> dict:
        return {"status": "ok"}
    
    @app.get("/v1/agentic-rlgym/domains", response_model=DomainsListResponse)
    async def list_domains() -> DomainsListResponse:
        all_domains = sorted(domain_registry.get_all_domains(), key=lambda cfg: cfg.domain)
        return DomainsListResponse(
            items=[
                DomainItem(
                    domain=cfg.domain,
                    title=cfg.title,
                    base_url=f"{server_base_host.rstrip('/')}{cfg.http_mount_path}"
                )
                for cfg in all_domains
            ]
        )

    # Register domain routers - each domain gets its own additional_sources
    # based on its specific toolsets
    for domain_config in all_domains:
        domain_router = APIRouter()
        
        # Build additional_sources specific to this domain
        domain_additional_sources = build_additional_sources_for_domain(
            domain_config.domain,
            all_toolsets_global
        )
        
        # Get the domain-specific cache
        domain_cache = domain_registry.get_cache(domain_config.domain)
        if domain_cache is None:
            raise RuntimeError(f"No database cache found for domain '{domain_config.domain}'")
        
        # Register all endpoints for this domain on the router
        _register_domain_endpoints(
            router=domain_router,
            domain_config=domain_config,
            db_cache=domain_cache,  # Use domain-specific cache!
            data_generator_config=data_generator_config,
            additional_sources=domain_additional_sources,
        )
        
        # Mount MCP endpoint for this domain
        app.mount(f"{domain_config.http_mount_path}/mcp", handle_streamable_http)
        
        # Include the router with the domain prefix
        app.include_router(domain_router, prefix=domain_config.http_mount_path)
        
        logger.info(f"Registered endpoints for domain '{domain_config.domain}' at {domain_config.http_mount_path}")

    # Initialize tool registry for each domain
    for domain in domain_toolsets.keys():
        init_tool_registry("", "", domain=domain)

    # Register ALL tool sets for each domain independently
    # Build a mapping of domain -> tool names for filtering
    domain_tool_names: Dict[str, set[str]] = {domain: set() for domain in domain_toolsets.keys()}
    
    if all_toolsets_global:
        from .tool_registry import get_tool_map  # Import here to avoid circular dependency
        
        for namespace, config, domain in all_toolsets_global:
            namespace_display = namespace if namespace else "root"
            
            try:
                # Get tool count before registration
                tool_map_before = get_tool_map(domain=domain)
                tool_names_before = set(tool_map_before.keys())
                
                # Register the toolset for this specific domain
                register_tool_set(
                    namespace=namespace,
                    tools_package_path=config.tools_path,
                    tools_package_import=config.tools_import,
                    domain=domain
                )
                
                # Get tool count after registration
                tool_map_after = get_tool_map(domain=domain)
                tool_names_after = set(tool_map_after.keys())
                
                # Track which tools were added for this domain
                new_tools = tool_names_after - tool_names_before
                domain_tool_names[domain].update(new_tools)
                
                logger.info(
                    f"Registered toolset '{namespace_display}' for domain '{domain}' "
                    f"({len(new_tools)} tools)"
                )
                
            except ValueError as e:
                # Re-raise with context about which toolset failed
                logger.error(
                    f"Failed to register toolset '{namespace_display}' for domain '{domain}': {e}"
                )
                raise ValueError(
                    f"Failed to register toolset '{namespace_display}' for domain '{domain}': {e}"
                ) from e
    
    # Store domain_tool_names and domain_registry for use in handlers
    # Type ignore because we're dynamically adding attributes
    mcp_server._domain_tool_names = domain_tool_names  # type: ignore[attr-defined]
    mcp_server._domain_registry = domain_registry  # type: ignore[attr-defined]
    
    # Log domain tool mappings for debugging
    logger.info("=== Domain Tool Mappings ===")
    for domain, tools in domain_tool_names.items():
        logger.info(f"Domain '{domain}': {len(tools)} tools")
        logger.debug(f"  Tools: {sorted(tools)}")
    logger.info("==============================")

    return mcp_server, app
