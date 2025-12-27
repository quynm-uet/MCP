"""Integration tests for HTTP server endpoints.

Tests all HTTP endpoints including:
- Health check
- Sandbox metadata
- Data patch generation
- Sandbox initialization
- Sandbox state retrieval
"""

from unittest.mock import patch, AsyncMock

import pytest

from mcp_core.db.database import InMemoryDatabase


class TestHealthEndpoint:
    """Test the health check endpoint."""
    
    @pytest.mark.anyio
    async def test_health_returns_ok(self, async_client):
        """Test that health endpoint returns OK status."""
        response = await async_client.get("/health")
        assert response.status_code == 200
        
        data = response.json()
        assert data["status"] == "ok"


class TestSandboxMetadataEndpoint:
    """Test the sandbox metadata endpoint."""
    
    @pytest.mark.anyio
    async def test_metadata_returns_all_required_fields(self, async_client):
        """Test that metadata endpoint returns all required fields."""
        response = await async_client.get("/external-retail-v3/sandbox/metadata")
        assert response.status_code == 200
        
        data = response.json()
        
        # Check all required fields are present
        assert "server_key" in data, "server_key field is missing"
        assert "server_title" in data, "server_title field is missing"
        assert "policy" in data, "policy field is missing"
        assert "data_generation_rules" in data, "data_generation_rules field is missing"
        assert "document_store_url" in data, "document_store_url field is missing"
        assert "agent_link" in data, "agent_link field is missing"
        
        # Verify field types
        assert isinstance(data["server_key"], str)
        assert isinstance(data["server_title"], str)
        assert isinstance(data["document_store_url"], str)
        assert data["agent_link"] is None or isinstance(data["agent_link"], str)
        
        # server_key should be extracted from server_name
        assert data["server_key"] == "external-retail-v3"
        assert data["server_title"] == "External Retail Mock Tools Server"
    
    @pytest.mark.anyio
    async def test_metadata_via_mount_path(self, async_client):
        """Test that metadata is accessible via both paths."""
        # Test via sandbox mount path
        response = await async_client.get("/external-retail-v3/sandbox/metadata")
        assert response.status_code == 200
        
        data = response.json()
        assert data["server_key"] == "external-retail-v3"

    @pytest.mark.anyio
    async def test_metadata_returns_agent_link_when_configured(self, async_client):
        """Test that agent_link is returned when configured for a domain."""
        response = await async_client.get("/internal-retail-v1/sandbox/metadata")
        assert response.status_code == 200
        data = response.json()
        assert data["agent_link"] == "https://copilotstudio.preprod.microsoft.com/environments/01987e6e-f4a0-eb30-88c1-627601b6e99d/bots/cr87e_externalRetailAgent/canvas?__version__=2&enableFileAttachment=true"


class TestGenerateDataPatchEndpoint:
    """Test the generate_data_patch endpoint."""
    
    @pytest.mark.anyio
    async def test_generate_data_patch_with_mocked_llm(self, async_client, tmp_path):
        """Test that generate_data_patch generates a patch with mocked LLM."""
        pytest.skip("slow test")
        # Mock the LLM to prevent actual API calls - return empty database
        mock_db_dir = tmp_path / "mock_db"
        mock_db_dir.mkdir(exist_ok=True)
        mock_db = InMemoryDatabase(str(mock_db_dir))
        
        with patch("mcp_core.server_factory.run_data_generation_with_fallback", new=AsyncMock(return_value=mock_db)):
            response = await async_client.post(
                "/external-retail-v3/sandbox/generate_data_patch",
                json={"query": "Generate test data"}
            )
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify response has data_patch field
        assert "data_patch" in data
        assert isinstance(data["data_patch"], dict)
    
    @pytest.mark.anyio
    async def test_generate_data_patch_only_has_valid_fields(self, async_client, tmp_path):
        """Test that generate_data_patch response only contains valid fields."""
        pytest.skip("slow test")


        mock_db_dir = tmp_path / "mock_db"
        mock_db_dir.mkdir(exist_ok=True)
        mock_db = InMemoryDatabase(str(mock_db_dir))
        
        with patch("mcp_core.server_factory.run_data_generation_with_fallback", new=AsyncMock(return_value=mock_db)):
            response = await async_client.post(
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
        
        # All keys should correspond to valid model table names
        # In external_retail_server_v3, we have various models from toolsets
        for key in patch_data.keys():
            # Key should be a valid table name (lowercase, underscored)
            assert isinstance(key, str)
            assert key.islower() or "_" in key, f"Invalid table name format: {key}"


class TestSandboxInitEndpoint:
    """Test the sandbox init endpoint."""
    
    @pytest.mark.anyio
    async def test_generate_and_apply_data_patch_workflow(self, async_client, tmp_path):
        """Test complete workflow: generate data_patch and then init sandbox with it."""
        from unittest.mock import patch
        
        pytest.skip("slow test")

        # Step 1: Generate data_patch using the generate_data_patch endpoint
        # Mock the LLM to return an empty database (we just test the workflow)
        mock_db_dir = tmp_path / "mock_db"
        mock_db_dir.mkdir(exist_ok=True)
        mock_db = InMemoryDatabase(str(mock_db_dir))
        
        with patch("mcp_core.server_factory.run_data_generation_with_fallback", new=AsyncMock(return_value=mock_db)):
            generate_response = await async_client.post(
                "/external-retail-v3/sandbox/generate_data_patch",
                json={"query": "Generate test product and ticket"}
            )
        
        assert generate_response.status_code == 200
        generate_data = generate_response.json()
        
        # Verify data_patch was generated (will be empty since we mocked with empty DB)
        assert "data_patch" in generate_data
        data_patch = generate_data["data_patch"]
        assert isinstance(data_patch, dict)
        
        # Step 2: Initialize sandbox with the generated data_patch
        sandbox_id = "test-generated-patch-sandbox"
        
        init_response = await async_client.post(
            "/external-retail-v3/sandbox/init",
            params={"sandbox_session_id": sandbox_id},
            json={"data_patch": data_patch}
        )
        
        assert init_response.status_code == 200
        init_data = init_response.json()
        
        # Verify sandbox was initialized with the data_patch
        assert "db" in init_data
        assert "sandbox_session_id" in init_data
        assert init_data["sandbox_session_id"] == sandbox_id
        
        # Verify the workflow completed successfully
        # (We don't check for specific products since we mocked with empty DB)
        print(f"✅ Complete workflow successful: data_patch generated → Applied to sandbox ID {sandbox_id}")
    
    @pytest.mark.anyio
    async def test_init_creates_database_in_cache(self, async_client):
        """Test that init endpoint creates a database in cache."""
        sandbox_id = "test-init-sandbox-001"
        
        response = await async_client.post(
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
        
        # Verify the database is accessible via get endpoint
        get_response = await async_client.get(f"/external-retail-v3/sandbox/{sandbox_id}")
        assert get_response.status_code == 200
        get_data = get_response.json()
        assert get_data["sandbox_session_id"] == sandbox_id
        assert get_data["database_hash"] == data["database_hash"]
    
    @pytest.mark.anyio
    async def test_init_applies_data_patch(self, async_client):
        """Test that init endpoint applies the provided data patch."""
        sandbox_id = "test-init-sandbox-002"
        
        # Create a data patch for products (from external_retail toolset - shopify_pim)
        # Note: Table name includes full namespace path: external_retail_toolset_shopify_pim_models_products
        data_patch = {
            "external_retail_toolset_shopify_pim_models_products": [
                {
                    "sku": "PATCH-SKU-001",
                    "name": "Patched Test Product",
                    "category": "electronics",
                    "brand": "TestBrand",
                    "base_price": 99.99,
                    "weight_lbs": 5.5,
                    "is_refurbished": False,
                    "warranty_period_days": 365,
                    "points_redemption_eligible": True,
                    "requires_installation": False
                }
            ]
        }
        
        response = await async_client.post(
            "/external-retail-v3/sandbox/init",
            params={"sandbox_session_id": sandbox_id},
            json={"data_patch": data_patch}
        )
        
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify the patch was applied
        db_state = data["db"]
        table_name = "external_retail_toolset_shopify_pim_models_products"
        assert table_name in db_state
        
        # Check that patched items are in the database
        products = db_state[table_name]
        product_skus = [item["sku"] for item in products]
        assert "PATCH-SKU-001" in product_skus
        
        # Find and verify the patched product
        patched_product = next(item for item in products if item["sku"] == "PATCH-SKU-001")
        assert patched_product["name"] == "Patched Test Product"
        assert patched_product["base_price"] == 99.99
    
    @pytest.mark.anyio
    async def test_init_via_mount_path(self, async_client):
        """Test that init works via http_mount_path."""
        sandbox_id = "test-init-sandbox-003"
        
        response = await async_client.post(
            "/external-retail-v3/sandbox/init",
            params={"sandbox_session_id": sandbox_id},
            json={}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["sandbox_session_id"] == sandbox_id
    
    @pytest.mark.anyio
    async def test_init_with_invalid_patch_returns_error(self, async_client):
        """Test that init with invalid data patch returns validation error."""
        sandbox_id = "test-init-sandbox-004"
        
        # Invalid patch - missing required fields
        data_patch = {
            "products": [
                {
                    "id": "INVALID-001"
                    # Missing required fields like name, price, etc.
                }
            ]
        }
        
        response = await async_client.post(
            "/external-retail-v3/sandbox/init",
            params={"sandbox_session_id": sandbox_id},
            json={"data_patch": data_patch}
        )
        
        # Should return 422 validation error
        assert response.status_code == 422
    
    @pytest.mark.anyio
    async def test_init_with_data_patch_and_verify_golden_application(self, async_client):
        """Test sandbox initialization with data_patch and verify it can be used with tools."""
        sandbox_id = "test-init-sandbox-005"
        
        # Data patch: add custom product and custom Zendesk ticket
        data_patch = {
            "external_retail_toolset_shopify_pim_models_products": [
                {
                    "sku": "TEST-GOLDEN-SKU",
                    "name": "Test Product for Golden",
                    "category": "electronics",
                    "brand": "TestBrand",
                    "base_price": 299.99,
                    "weight_lbs": 5.0,
                    "is_refurbished": False,
                    "warranty_period_days": 365,
                    "points_redemption_eligible": True,
                    "requires_installation": False
                }
            ],
            "zendesk_tickets": [
                {
                    "id": "9999",
                    "subject": "Initial Ticket from Data Patch",
                    "description": "This ticket was added via data_patch",
                    "status": "new",
                    "priority": "normal",
                    "type": "question",
                    "requester_id": "1",
                    "tags": ["test", "data_patch"],
                    "created_at": "2025-01-01T10:00:00Z",
                    "updated_at": "2025-01-01T10:00:00Z"
                }
            ]
        }
        
        response = await async_client.post(
            "/external-retail-v3/sandbox/init",
            params={"sandbox_session_id": sandbox_id},
            json={"data_patch": data_patch}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify data_patch was applied
        db_state = data["db"]
        
        # Check for custom product
        products_table = "external_retail_toolset_shopify_pim_models_products"
        assert products_table in db_state
        products = db_state[products_table]
        product_skus = [p["sku"] for p in products]
        assert "TEST-GOLDEN-SKU" in product_skus, "Product from data_patch not found"
        
        # Check for custom ticket
        tickets_table = "zendesk_tickets"
        assert tickets_table in db_state
        tickets = db_state[tickets_table]
        ticket_ids = [str(t["id"]) for t in tickets]
        assert "9999" in ticket_ids, "Ticket from data_patch not found"
        
        custom_ticket = next(t for t in tickets if str(t["id"]) == "9999")
        assert custom_ticket["subject"] == "Initial Ticket from Data Patch"
        assert custom_ticket["description"] == "This ticket was added via data_patch"
        
        print(f"✅ Data patch successfully applied: Product {product_skus[-1]} and Ticket ID 9999 created")


class TestSandboxGetStateEndpoint:
    """Test the sandbox get state endpoint."""
    
    @pytest.mark.anyio
    async def test_get_sandbox_state(self, async_client):
        """Test retrieving sandbox state."""
        # First, create a sandbox
        sandbox_id = "test-get-state-sandbox-001"
        
        init_response = await async_client.post(
            "/external-retail-v3/sandbox/init",
            params={"sandbox_session_id": sandbox_id},
            json={}
        )
        assert init_response.status_code == 200
        init_data = init_response.json()
        
        # Now get the state
        response = await async_client.get(f"/external-retail-v3/sandbox/{sandbox_id}")
        assert response.status_code == 200
        
        data = response.json()
        assert "sandbox_session_id" in data
        assert "db" in data
        assert "database_hash" in data
        assert data["sandbox_session_id"] == sandbox_id
        
        # Hash should match the one from init
        assert data["database_hash"] == init_data["database_hash"]
    
    @pytest.mark.anyio
    async def test_get_nonexistent_sandbox_returns_404(self, async_client):
        """Test that getting a non-existent sandbox returns 404."""
        response = await async_client.get("/external-retail-v3/sandbox/nonexistent-sandbox-id")
        assert response.status_code == 404
    
    @pytest.mark.anyio
    async def test_get_sandbox_via_mount_path(self, async_client):
        """Test getting sandbox state via mount path."""
        # First, create a sandbox
        sandbox_id = "test-get-state-sandbox-002"
        
        await async_client.post(
            "/external-retail-v3/sandbox/init",
            params={"sandbox_session_id": sandbox_id},
            json={}
        )
        
        # Get via mount path
        response = await async_client.get(f"/external-retail-v3/sandbox/{sandbox_id}")
        assert response.status_code == 200
        
        data = response.json()
        assert data["sandbox_session_id"] == sandbox_id

