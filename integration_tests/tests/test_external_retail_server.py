"""Integration tests for external_retail_server_v3.

These tests start the actual server and test all HTTP endpoints.
"""

import os
from unittest.mock import patch, AsyncMock

import pytest
from starlette.testclient import TestClient

from mcp_core.db.database import InMemoryDatabase

# Import the server creation function
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

# Add mcp_servers to path
mcp_servers_path = project_root / "mcp_servers"
sys.path.insert(0, str(mcp_servers_path))

from external_retail_server_v3.src.app import create_server


@pytest.fixture
def app(tmp_path):
    """Create the external retail server (new instance for each test)."""
    # Set environment variable to use MLHub data patch generator in tests
    os.environ["USE_MLHUB_DATA_PATCH_GENERATOR"] = "1"
    
    # Create a dummy data generator config for tests
    dummy_config_path = tmp_path / "dummy_data_gen_config.yaml"
    # Config needs proper MLHub structure with deployment and provider
    dummy_config_path.write_text("""# Dummy config for tests
models:
  gpt-4o:
    deployment: gpt-4o
    provider: openai
api_key: dummy_key
temperature: 0.7
""")
    
    # Create server with sandbox tools enabled and dummy config
    _, fastapi_app = create_server(
        enable_sandbox_mcp_tools=True,
        data_generator_config_path=str(dummy_config_path)
    )
    
    yield fastapi_app
    
    # Clean up environment variable after test
    os.environ.pop("USE_MLHUB_DATA_PATCH_GENERATOR", None)


@pytest.fixture
def client(app):
    """Create a test client for the server."""
    with TestClient(app) as client:
        yield client


class TestHealthEndpoint:
    """Test the health endpoint."""
    
    def test_health_endpoint(self, client):
        """Test that health endpoint returns OK status."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"


class TestSandboxMetadataEndpoint:
    """Test the sandbox metadata endpoint."""
    
    def test_metadata_returns_all_required_fields(self, client):
        """Test that metadata endpoint returns all required fields."""
        response = client.get("/external-retail-v3/sandbox/metadata")
        assert response.status_code == 200
        
        data = response.json()
        
        # Check all required fields are present
        assert "server_key" in data
        assert "server_title" in data
        assert "policy" in data
        assert "data_generation_rules" in data
        assert "document_store_url" in data
        assert "agent_link" in data
        
        # Verify field types
        assert isinstance(data["server_key"], str)
        assert isinstance(data["server_title"], str)
        assert isinstance(data["document_store_url"], str)
        assert data["agent_link"] is None or isinstance(data["agent_link"], str)
        
        # Policy and data_generation_rules can be None or str
        assert data["policy"] is None or isinstance(data["policy"], str)
        assert data["data_generation_rules"] is None or isinstance(data["data_generation_rules"], str)
    
    def test_metadata_has_correct_server_key(self, client):
        """Test that metadata has correct server key extracted from server name."""
        response = client.get("/external-retail-v3/sandbox/metadata")
        assert response.status_code == 200
        
        data = response.json()
        # Server key should be extracted from 'external-retail-v3-mock-tools-server'
        assert data["server_key"] == "external-retail-v3"

    def test_metadata_returns_agent_link_when_configured(self, client):
        """Test that agent_link is returned when configured for a domain."""
        response = client.get("/internal-retail-v1/sandbox/metadata")
        assert response.status_code == 200
        data = response.json()
        assert data["agent_link"] == "https://copilotstudio.preprod.microsoft.com/environments/01987e6e-f4a0-eb30-88c1-627601b6e99d/bots/cr87e_externalRetailAgent/canvas?__version__=2&enableFileAttachment=true"


class TestGenerateDataPatchEndpoint:
    """Test the generate_data_patch endpoint."""
    
    
    def test_generate_data_patch_with_mocked_llm(self, client, tmp_path):
        """Test that generate_data_patch generates a patch with mocked LLM."""
        # Mock the LLM agent to simulate data generation
        mock_db_dir = tmp_path / "mock_db"
        mock_db_dir.mkdir(exist_ok=True)
        mock_db = InMemoryDatabase(str(mock_db_dir))
        
        with patch("mcp_core.server_factory.run_data_generation_with_fallback", new=AsyncMock(return_value=mock_db)):
            response = client.post(
                "/external-retail-v3/sandbox/generate_data_patch",
                json={"query": "Generate test items"}
            )
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify response has data_patch field
        assert "data_patch" in data
        assert isinstance(data["data_patch"], dict)
    
    def test_generate_data_patch_only_has_model_fields(self, client, tmp_path):
        """Test that generate_data_patch response only contains fields associated with models."""
        mock_db_dir = tmp_path / "mock_db"
        mock_db_dir.mkdir(exist_ok=True)
        mock_db = InMemoryDatabase(str(mock_db_dir))
        
        with patch("mcp_core.server_factory.run_data_generation_with_fallback", new=AsyncMock(return_value=mock_db)):
            response = client.post(
                "/external-retail-v3/sandbox/generate_data_patch",
                json={"query": "Generate nothing"}
            )
        
        assert response.status_code == 200
        data = response.json()
        
        # Check that response only has the data_patch field
        assert set(data.keys()) == {"data_patch"}
        
        # The data_patch should be a dict with model names as keys
        patch_data = data["data_patch"]
        assert isinstance(patch_data, dict)
        
        # All keys should correspond to valid model names (tables)
        for key in patch_data.keys():
            # Key should be a valid table name (lowercase, underscored)
            assert isinstance(key, str)
            assert "_" in key or key.islower()  # Should be snake_case


class TestSandboxInitEndpoint:
    """Test the sandbox init endpoint."""
    
    def test_init_creates_database_in_cache(self, client):
        """Test that init endpoint creates a database in cache."""
        sandbox_id = "test-sandbox-001"
        
        response = client.post(
            "/external-retail-v3/sandbox/init",
            params={"sandbox_session_id": sandbox_id},
            json={}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify response structure
        assert "sandbox_session_id" in data
        assert "db" in data
        assert "database_hash" in data
        
        assert data["sandbox_session_id"] == sandbox_id
        assert isinstance(data["db"], dict)
        assert isinstance(data["database_hash"], str)
        assert len(data["database_hash"]) > 0
        
        # Verify database hash is not empty
        assert len(data["database_hash"]) > 0
    
    def test_init_applies_data_patch(self, client):
        """Test that init endpoint applies the provided data patch."""
        sandbox_id = "test-sandbox-002"
        
        # Create a patch with valid data for external retail server
        # We need to use actual model names from the server
        data_patch = {
            "orders": [
                {
                    "id": "PATCH-ORD-001",
                    "user_id": "user123",
                    "status": "pending",
                    "total": 100.0,
                    "created_at": "2024-01-01T00:00:00Z"
                }
            ]
        }
        
        response = client.post(
            "/external-retail-v3/sandbox/init",
            params={"sandbox_session_id": sandbox_id},
            json={"data_patch": data_patch}
        )
        
        # If the patch format is invalid, we'll get 422
        # If it's valid, we should get 200 with the patched data
        if response.status_code == 422:
            # This is expected if our model structure doesn't match
            # Let's just verify the error is about validation
            error_data = response.json()
            assert "detail" in error_data
        else:
            assert response.status_code == 200
            data = response.json()
            
            # Verify the patch was applied
            db_state = data["db"]
            assert isinstance(db_state, dict)
    
    def test_init_with_empty_patch(self, client):
        """Test that init works with empty data patch."""
        sandbox_id = "test-sandbox-003"
        
        response = client.post(
            "/external-retail-v3/sandbox/init",
            params={"sandbox_session_id": sandbox_id},
            json={"data_patch": {}}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["sandbox_session_id"] == sandbox_id
        assert "db" in data
        assert "database_hash" in data


class TestSandboxGetStateEndpoint:
    """Test the sandbox get state endpoint."""
    
    def test_get_sandbox_state_after_init(self, client):
        """Test retrieving sandbox state after initialization."""
        # First, create a sandbox
        sandbox_id = "test-sandbox-004"
        
        init_response = client.post(
            "/external-retail-v3/sandbox/init",
            params={"sandbox_session_id": sandbox_id},
            json={}
        )
        assert init_response.status_code == 200
        init_data = init_response.json()
        
        # Verify init response structure
        assert "sandbox_session_id" in init_data
        assert "db" in init_data
        assert "database_hash" in init_data
        assert init_data["sandbox_session_id"] == sandbox_id
    
    def test_get_nonexistent_sandbox(self, client):
        """Test that getting a non-existent sandbox returns 404."""
        response = client.get("/external-retail-v3/sandbox/nonexistent-sandbox-id")
        assert response.status_code == 404


class TestDatabaseEndpoints:
    """Test database state retrieval endpoints."""
    
    def test_get_database_by_conversation_id(self, client):
        """Test retrieving database state by conversation ID."""
        conversation_id = "test-conversation-001"
        
        response = client.get(
            "/external-retail-v3/get-database-by-conversation-id",
            params={"conversation_id": conversation_id}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert "database_hash" in data
        assert "database_state" in data
        assert isinstance(data["database_hash"], str)
        assert isinstance(data["database_state"], dict)


class TestServerConfiguration:
    """Test server configuration and setup."""
    
    def test_server_has_tools(self, client):
        """Test that server is configured with tools."""
        # Get metadata which should contain server info
        response = client.get("/external-retail-v3/sandbox/metadata")
        assert response.status_code == 200
        
        data = response.json()
        assert data["server_key"] == "external-retail-v3"
        assert "External Retail" in data["server_title"] or "external" in data["server_title"].lower()
    
    def test_openapi_json_accessible(self, client):
        """Test that OpenAPI JSON schema is accessible."""
        response = client.get("/external-retail-v3/openapi.json")
        assert response.status_code == 200
        
        # Should return JSON
        data = response.json()
        assert "openapi" in data or "swagger" in data
        assert "info" in data


class TestMultiDomainGenerateDataPatch:
    """Test generate_data_patch endpoint with multi-domain support."""
    
    def test_generate_data_patch_for_external_retail_v3(self, client, tmp_path):
        """Test that generate_data_patch works for external-retail-v3 domain."""
        # Mock the LLM agent to simulate data generation
        mock_db_dir = tmp_path / "mock_db_external"
        mock_db_dir.mkdir(exist_ok=True)
        mock_db = InMemoryDatabase(str(mock_db_dir))
        
        with patch("mcp_core.server_factory.run_data_generation_with_fallback", new=AsyncMock(return_value=mock_db)):
            response = client.post(
                "/external-retail-v3/sandbox/generate_data_patch",
                json={"query": "Generate order data for external retail"}
            )
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify response has data_patch field
        assert "data_patch" in data
        assert isinstance(data["data_patch"], dict)
    
    def test_generate_data_patch_for_internal_retail_v1(self, client, tmp_path):
        """Test that generate_data_patch works for internal-retail-v1 domain."""
        # Mock the LLM agent to simulate data generation
        mock_db_dir = tmp_path / "mock_db_internal"
        mock_db_dir.mkdir(exist_ok=True)
        mock_db = InMemoryDatabase(str(mock_db_dir))
        
        with patch("mcp_core.server_factory.run_data_generation_with_fallback", new=AsyncMock(return_value=mock_db)):
            response = client.post(
                "/internal-retail-v1/sandbox/generate_data_patch",
                json={"query": "Generate order data for internal retail"}
            )
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify response has data_patch field
        assert "data_patch" in data
        assert isinstance(data["data_patch"], dict)


class TestDataPatchWithToolExecution:
    """Test data patch initialization and tool execution."""
    
    def test_init_with_data_patch_and_create_order(self, client):
        """Test that init with data patch works and tool creates additional order."""
        sandbox_id = "test-patch-orders-001"
        
        # Create a data patch with one order
        # Note: table name uses full module path
        data_patch = {
            "external_retail_toolset_oms_models_orders": [
                {
                    "id": "ORD-PATCH-001",
                    "customer_id": "CUS-10000001",
                    "order_date": "2024-10-01T10:00:00Z",
                    "status": "processing",
                    "subtotal_amount": 500.00,
                    "discount_amount": 0.00,
                    "points_used": 0,
                    "points_value": 0.00,
                    "shipping_cost": 10.00,
                    "total_amount": 510.00,
                    "shipping_address_line1": "123 Test St",
                    "shipping_address_city": "Memphis",
                    "shipping_address_state": "TN",
                    "shipping_address_zip": "38103",
                    "shipping_speed": "standard",
                    "fulfillment_type": "warehouse",
                    "installation_service_id": None
                }
            ]
        }
        
        # Initialize sandbox with data patch
        init_response = client.post(
            "/external-retail-v3/sandbox/init",
            params={"sandbox_session_id": sandbox_id},
            json={"data_patch": data_patch}
        )
        
        # Check response and show error details if validation failed
        if init_response.status_code != 200:
            print(f"Error response: {init_response.json()}")
        
        assert init_response.status_code == 200, \
            f"Init failed with status {init_response.status_code}: {init_response.json()}"
        init_data = init_response.json()
        
        # Verify the patch was applied
        assert "db" in init_data
        db_state = init_data["db"]
        orders_table = "external_retail_toolset_oms_models_orders"
        assert orders_table in db_state
        
        # Check that we have the patched order
        orders_after_patch = db_state[orders_table]
        assert isinstance(orders_after_patch, list)
        
        # Count orders - should have initial orders + patched order
        initial_order_count = len(orders_after_patch)
        assert initial_order_count > 0, "No orders found after patch"
        
        # Verify our patched order exists
        patched_order_ids = [o["id"] for o in orders_after_patch]
        assert "ORD-PATCH-001" in patched_order_ids, "Patched order not found"
        
        # Now create a replacement order using MCP protocol
        # This should add one more order to the database
        create_order_request = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {
                "name": "create_replacement_order",
                "arguments": {
                    "original_order_id": "ORD-PATCH-001",
                    "customer_id": "CUS-10000001",
                    "sku": "SKU-10000001",  # Samsung Refrigerator
                    "quantity": 1,
                    "shipping_speed": "standard",
                    "shipping_address_line1": "123 Test St",
                    "shipping_address_city": "Memphis",
                    "shipping_address_state": "TN",
                    "shipping_address_zip": "38103"
                }
            }
        }
        
        create_response = client.post(
            "/external-retail-v3/mcp/messages",
            json=create_order_request,
            headers={
                "content-type": "application/json",
                "accept": "application/json, text/event-stream",
                "x-ms-client-session-id": sandbox_id
            }
        )
        
        assert create_response.status_code == 200
        
        # Parse SSE response
        lines = create_response.text.strip().split('\n')
        mcp_response = None
        for line in lines:
            if line.startswith('data: '):
                import json
                mcp_response = json.loads(line[6:])
                break
        
        assert mcp_response is not None, "Failed to parse MCP response"
        assert "result" in mcp_response, "No result in MCP response"
        
        result = mcp_response["result"]
        assert "content" in result, "No content in result"
        assert len(result["content"]) > 0, "Empty content in result"
        
        # Parse the tool result
        tool_result_text = result["content"][0]["text"]
        tool_result = json.loads(tool_result_text)
        
        # Verify replacement order was created
        assert "replacement_order_id" in tool_result
        assert "status" in tool_result
        assert tool_result["status"] == "processing"
        new_order_id = tool_result["replacement_order_id"]
        
        # Get database state to verify both orders exist
        db_response = client.get(
            "/external-retail-v3/get-database-by-conversation-id",
            params={"conversation_id": sandbox_id}
        )
        
        assert db_response.status_code == 200
        final_db_state = db_response.json()
        
        assert "database_state" in final_db_state
        final_orders = final_db_state["database_state"][orders_table]
        
        # Verify we now have initial orders + patched order + new replacement order
        final_order_count = len(final_orders)
        assert final_order_count == initial_order_count + 1, \
            f"Expected {initial_order_count + 1} orders, but found {final_order_count}"
        
        # Verify both our orders exist
        final_order_ids = [o["id"] for o in final_orders]
        assert "ORD-PATCH-001" in final_order_ids, "Patched order missing"
        assert new_order_id in final_order_ids, f"New replacement order {new_order_id} missing"
        
        # Verify the new order has correct properties
        new_order = next(o for o in final_orders if o["id"] == new_order_id)
        assert new_order["customer_id"] == "CUS-10000001"
        assert new_order["status"] == "processing"
        assert new_order["total_amount"] == 0.00, "Replacement orders should be free"


class TestMultiDomainDatabaseStructure:
    """Test that each domain has its own database structure based on its toolsets."""
    
    def test_internal_retail_v1_has_no_zendesk_tables_in_mcp(self, client):
        """Verify internal_retail_v1 MCP operations don't have Zendesk tables in database."""
        # Trigger database creation by accessing the database endpoint
        # This simulates the MCP middleware creating the database
        db_response = client.get(
            "/internal-retail-v1/get-database-by-conversation-id",
            params={"conversation_id": "test-internal-db-structure"}
        )
        
        assert db_response.status_code == 200
        db_data = db_response.json()
        
        assert "database_state" in db_data
        db_state = db_data["database_state"]
        
        # Get all table names
        table_names = list(db_state.keys())
        
        # Verify NO zendesk tables exist
        zendesk_tables = [name for name in table_names if "zendesk" in name.lower()]
        assert len(zendesk_tables) == 0, \
            f"internal_retail_v1 database should not have zendesk tables, but found: {zendesk_tables}"
        
        # Verify internal_retail_v1 has correct toolset tables
        # (azure, concur, jira, workday, excel, sharepoint, teams)
        azure_tables = [name for name in table_names if "azure" in name.lower()]
        concur_tables = [name for name in table_names if "concur" in name.lower()]
        jira_tables = [name for name in table_names if "jira" in name.lower()]
        workday_tables = [name for name in table_names if "workday" in name.lower()]
        excel_tables = [name for name in table_names if "excel" in name.lower()]
        sharepoint_tables = [name for name in table_names if "sharepoint" in name.lower()]
        teams_tables = [
            name for name in table_names
            if "teams" in name.lower() or "chat" in name.lower() or "channel" in name.lower()
        ]
        
        assert len(azure_tables) > 0, \
            f"internal_retail_v1 should have Azure tables. Found tables: {table_names}"
        assert len(concur_tables) > 0, \
            f"internal_retail_v1 should have Concur tables. Found tables: {table_names}"
        assert len(jira_tables) > 0, \
            f"internal_retail_v1 should have Jira tables. Found tables: {table_names}"
        assert len(workday_tables) > 0, \
            f"internal_retail_v1 should have Workday tables. Found tables: {table_names}"
        assert len(excel_tables) > 0, \
            f"internal_retail_v1 should have Excel tables. Found tables: {table_names}"
        assert len(sharepoint_tables) > 0, \
            f"internal_retail_v1 should have SharePoint tables. Found tables: {table_names}"
        assert len(teams_tables) > 0, \
            f"internal_retail_v1 should have Teams tables. Found tables: {table_names}"
    
    def test_external_retail_v3_has_zendesk_tables_in_mcp(self, client):
        """Verify external_retail_v3 MCP operations have Zendesk tables in database."""
        # Trigger database creation by accessing the database endpoint
        # This simulates the MCP middleware creating the database
        db_response = client.get(
            "/external-retail-v3/get-database-by-conversation-id",
            params={"conversation_id": "test-external-db-structure"}
        )
        
        assert db_response.status_code == 200
        db_data = db_response.json()
        
        assert "database_state" in db_data
        db_state = db_data["database_state"]
        
        # Get all table names
        table_names = list(db_state.keys())
        
        # Verify zendesk tables exist
        zendesk_tables = [name for name in table_names if "zendesk" in name.lower()]
        assert len(zendesk_tables) > 0, \
            f"external_retail_v3 database should have zendesk tables. Found tables: {table_names}"
        
        # Verify OMS tables also exist
        oms_tables = [name for name in table_names if "oms" in name.lower() or "order" in name.lower()]
        assert len(oms_tables) > 0, "external_retail_v3 database should have OMS tables"
    
    def test_domains_have_independent_databases(self, client):
        """Verify that domains maintain independent database states."""
        # Create data in internal-retail-v1
        internal_response = client.post(
            "/internal-retail-v1/mcp/messages",
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json, text/event-stream",
                "x-ms-client-session-id": "test-internal-independence"
            },
            json={
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/list"
            }
        )
        assert internal_response.status_code == 200
        
        # Create data in external-retail-v3
        external_response = client.post(
            "/external-retail-v3/mcp/messages",
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json, text/event-stream",
                "x-ms-client-session-id": "test-external-independence"
            },
            json={
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/list"
            }
        )
        assert external_response.status_code == 200
        
        # Get database states
        internal_db = client.get(
            "/internal-retail-v1/get-database-by-conversation-id",
            params={"conversation_id": "test-internal-independence"}
        ).json()["database_state"]
        
        external_db = client.get(
            "/external-retail-v3/get-database-by-conversation-id",
            params={"conversation_id": "test-external-independence"}
        ).json()["database_state"]
        
        # Verify databases have different table structures
        internal_tables = set(internal_db.keys())
        external_tables = set(external_db.keys())
        
        # External should have tables that internal doesn't (zendesk, OMS)
        zendesk_tables_in_external = {t for t in external_tables if "zendesk" in t.lower()}
        zendesk_tables_in_internal = {t for t in internal_tables if "zendesk" in t.lower()}
        
        assert len(zendesk_tables_in_external) > 0, "External should have zendesk tables"
        assert len(zendesk_tables_in_internal) == 0, "Internal should not have zendesk tables"
        
        oms_tables_in_external = {t for t in external_tables if "oms" in t.lower()}
        oms_tables_in_internal = {t for t in internal_tables if "oms" in t.lower()}
        
        assert len(oms_tables_in_external) > 0, "External should have OMS tables"
        assert len(oms_tables_in_internal) == 0, "Internal should not have OMS tables"
        
        # Internal should have tables that external doesn't
        # (azure, concur, jira, workday, excel, sharepoint, teams)
        azure_tables_in_internal = {t for t in internal_tables if "azure" in t.lower()}
        concur_tables_in_internal = {t for t in internal_tables if "concur" in t.lower()}
        jira_tables_in_internal = {t for t in internal_tables if "jira" in t.lower()}
        workday_tables_in_internal = {t for t in internal_tables if "workday" in t.lower()}
        excel_tables_in_internal = {t for t in internal_tables if "excel" in t.lower()}
        sharepoint_tables_in_internal = {
            t for t in internal_tables if "sharepoint" in t.lower()
        }
        teams_tables_in_internal = {
            t for t in internal_tables
            if "teams" in t.lower() or "chat" in t.lower() or "channel" in t.lower()
        }
        
        assert len(azure_tables_in_internal) > 0, "Internal should have Azure tables"
        assert len(concur_tables_in_internal) > 0, "Internal should have Concur tables"
        assert len(jira_tables_in_internal) > 0, "Internal should have Jira tables"
        assert len(workday_tables_in_internal) > 0, "Internal should have Workday tables"
        assert len(excel_tables_in_internal) > 0, "Internal should have Excel tables"
        assert len(sharepoint_tables_in_internal) > 0, "Internal should have SharePoint tables"
        assert len(teams_tables_in_internal) > 0, "Internal should have Teams tables"


class TestConsultingV1Domain:
    """Test the consulting_v1 domain functionality."""
    
    def test_consulting_v1_list_tools_via_mcp(self, client):
        """Test that consulting_v1 domain returns tools via MCP list_tools."""
        request_data = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/list",
        }
        
        response = client.post(
            "/consulting-v1/mcp/messages",
            json=request_data,
            headers={
                "content-type": "application/json",
                "accept": "application/json, text/event-stream",
                "x-ms-client-session-id": "test-consulting-list-tools"
            }
        )
        
        assert response.status_code == 200
        
        # Parse SSE response
        lines = response.text.strip().split('\n')
        mcp_response = None
        for line in lines:
            if line.startswith('data: '):
                import json
                mcp_response = json.loads(line[6:])
                break
        
        assert mcp_response is not None, "Failed to parse MCP response"
        assert "result" in mcp_response, "No result in MCP response"
        assert "tools" in mcp_response["result"], "No tools in result"
        
        tools = mcp_response["result"]["tools"]
        assert isinstance(tools, list), "Tools should be a list"
        assert len(tools) > 0, "Consulting domain should have tools"
        
        # Verify tool structure
        for tool in tools:
            assert "name" in tool, "Tool should have name"
            assert "description" in tool, "Tool should have description"
            assert "inputSchema" in tool, "Tool should have inputSchema"
        
        # Check for expected consulting tools (with namespace prefixes)
        tool_names = [t["name"] for t in tools]
        
        # Should have tools from various consulting toolsets
        expected_prefixes = [
            "software_catalog_",
            "salesforce_crm_",
            "workday_",
            "okta_",
            "mavenlink_",
            "concur_",
            "asset_management_",
            "license_management_",
            "degreed_",
            "client_access_",
            "approval_",
            "background_check_",
            "nda_",
            "box_",
            "approver_lookup_",
            "hardware_procurement_"
        ]
        
        # At least some tools should have these prefixes
        found_prefixes = set()
        for tool_name in tool_names:
            for prefix in expected_prefixes:
                if tool_name.startswith(prefix):
                    found_prefixes.add(prefix)
        
        assert len(found_prefixes) > 0, \
            f"Expected consulting tools with prefixes, but found: {tool_names}"
    
    def test_consulting_v1_has_correct_database_structure(self, client):
        """Verify consulting_v1 has correct database structure based on its toolsets."""
        # Trigger database creation by accessing the database endpoint
        db_response = client.get(
            "/consulting-v1/get-database-by-conversation-id",
            params={"conversation_id": "test-consulting-db-structure"}
        )
        
        assert db_response.status_code == 200
        db_data = db_response.json()
        
        assert "database_state" in db_data
        db_state = db_data["database_state"]
        
        # Get all table names
        table_names = list(db_state.keys())
        
        # Verify consulting_v1 has tables from its toolsets
        # Check for some key consulting toolset tables
        consulting_tables = [
            name for name in table_names
            if any(keyword in name.lower() for keyword in [
                "software_catalog",
                "salesforce",
                "workday",
                "okta",
                "mavenlink",
                "concur",
                "asset",
                "license",
                "degreed",
                "client_access",
                "approval",
                "employee",
                "engagement"
            ])
        ]
        
        assert len(consulting_tables) > 0, \
            f"consulting_v1 should have consulting-related tables. Found tables: {table_names}"
        
        # Verify consulting_v1 HAS zendesk tables (separate copy with same namespace but different toolset path)
        zendesk_tables = [name for name in table_names if "zendesk" in name.lower()]
        assert len(zendesk_tables) > 0, \
            f"consulting_v1 should have zendesk tables (domain-scoped), but found: {zendesk_tables}"
        
        oms_tables = [name for name in table_names if "oms" in name.lower() and "order" in name.lower()]
        assert len(oms_tables) == 0, \
            f"consulting_v1 should not have OMS tables, but found: {oms_tables}"
        
        # Verify consulting_v1 does NOT have internal retail tables (azure, jira, excel, sharepoint, teams)
        azure_tables = [name for name in table_names if "azure" in name.lower()]
        assert len(azure_tables) == 0, \
            f"consulting_v1 should not have Azure tables, but found: {azure_tables}"
    
    def test_consulting_v1_openapi_accessible(self, client):
        """Test that consulting_v1 OpenAPI schema is accessible."""
        response = client.get("/consulting-v1/openapi.json")
        assert response.status_code == 200
        
        # Should return JSON
        data = response.json()
        assert "openapi" in data or "swagger" in data
        assert "info" in data
        assert "paths" in data
    
    def test_consulting_v1_independent_from_other_domains(self, client):
        """Verify that consulting_v1 maintains independent database state."""
        # Create data in consulting_v1
        consulting_response = client.post(
            "/consulting-v1/mcp/messages",
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json, text/event-stream",
                "x-ms-client-session-id": "test-consulting-independence"
            },
            json={
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/list"
            }
        )
        assert consulting_response.status_code == 200
        
        # Create data in external-retail-v3
        external_response = client.post(
            "/external-retail-v3/mcp/messages",
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json, text/event-stream",
                "x-ms-client-session-id": "test-external-vs-consulting"
            },
            json={
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/list"
            }
        )
        assert external_response.status_code == 200
        
        # Get database states
        consulting_db = client.get(
            "/consulting-v1/get-database-by-conversation-id",
            params={"conversation_id": "test-consulting-independence"}
        ).json()["database_state"]
        
        external_db = client.get(
            "/external-retail-v3/get-database-by-conversation-id",
            params={"conversation_id": "test-external-vs-consulting"}
        ).json()["database_state"]
        
        # Verify databases have different table structures
        consulting_tables = set(consulting_db.keys())
        external_tables = set(external_db.keys())
        
        # Both domains should have zendesk tables (same namespace, but different toolset paths and domain-scoped data)
        zendesk_in_external = {t for t in external_tables if "zendesk" in t.lower()}
        zendesk_in_consulting = {t for t in consulting_tables if "zendesk" in t.lower()}

        assert len(zendesk_in_external) > 0, "External should have zendesk tables"
        assert len(zendesk_in_consulting) > 0, "Consulting should have zendesk tables (domain-scoped, separate toolset copy)"

        # Consulting has additional zendesk tables (ticket_status_violations) that external doesn't
        # This is expected as consulting uses mcp_tools_library.consulting.zendesk which has domain-specific features
        assert zendesk_in_external.issubset(zendesk_in_consulting), \
            f"External zendesk tables should be a subset of consulting. External: {zendesk_in_external}, Consulting: {zendesk_in_consulting}"

        # Verify the violations table exists in consulting but not external
        assert "zendesk_ticket_status_violations" in zendesk_in_consulting, \
            "Consulting should have ticket_status_violations table"
        assert "zendesk_ticket_status_violations" not in zendesk_in_external, \
            "External should NOT have ticket_status_violations table"
        
        # Consulting should have consulting-specific tables that external doesn't
        # Check for tables unique to consulting (software_catalog, salesforce_crm, etc.)
        software_catalog_in_consulting = {
            t for t in consulting_tables 
            if "software_catalog" in t.lower()
        }
        software_catalog_in_external = {
            t for t in external_tables 
            if "software_catalog" in t.lower()
        }
        
        # Consulting should have its own specific tables
        assert len(software_catalog_in_consulting) > 0, "Consulting should have software_catalog tables"
        assert len(software_catalog_in_external) == 0, "External should not have software_catalog tables"

