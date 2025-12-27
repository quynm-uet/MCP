"""Test that all expected tools are loaded."""

from mcp_core.tool_registry import get_all_tool_maps


def test_tools_are_loaded():
    """Verify that tools from all toolsets are loaded."""
    # Get all tool maps (domain-scoped)
    all_tool_maps = get_all_tool_maps()
    
    # external_retail_v3 domain should have tools
    assert "external_retail_v3" in all_tool_maps, "Missing external_retail_v3 domain"
    
    tool_map = all_tool_maps["external_retail_v3"]
    tool_names = sorted(tool_map.keys())
    
    print(f"\nTotal tools loaded for external_retail_v3: {len(tool_names)}")
    print("\nAll available tools:")
    for name in tool_names:
        print(f"  - {name}")
    
    # Verify we have tools from each namespace
    # Only zendesk uses namespace prefix, others are mounted at root
    assert any(name.startswith("zendesk_") for name in tool_names), "Missing zendesk tools"

    # Check for tools from each toolset (mounted at root without prefix)
    expected_tools = {
        "get_order",  # OMS
        "create_refund",  # Stripe
        "get_shipment_tracking",  # OMS
        "check_warranty_coverage",  # Extend
        "create_rma",  # Loop Returns
        "get_installation_job",  # Jobber
        "check_inventory",  # NetSuite
        "get_product_details",  # Shopify PIM
        "get_promotion_details",  # Promo
        "get_customer_profile",  # Salesforce
    }

    missing_tools = expected_tools - set(tool_names)
    assert not missing_tools, f"Missing expected tools: {missing_tools}"
    
    # Verify at least 30 tools total (we have 11 toolsets with multiple tools each)
    assert len(tool_names) >= 30, f"Expected at least 30 tools, got {len(tool_names)}"
    
    # Verify all domains are loaded
    expected_domains = [
        "external_retail_v3",
        "internal_retail_v1", 
        "consulting_v1",
        "sandbox_auto_insurance_v1",
        "sandbox_food_store_v1",
        "sandbox_neobank_support_v1",
        "sandbox_telecom_support_v1",
        "external_booking_v1",
    ]
    
    for domain in expected_domains:
        assert domain in all_tool_maps, f"Missing {domain} domain"
        domain_tools = all_tool_maps[domain]
        print(f"\nTotal tools loaded for {domain}: {len(domain_tools)}")
    
    # Verify consulting_v1 domain has zendesk tools (separate toolset copy, same namespace)
    consulting_tools = all_tool_maps["consulting_v1"]
    consulting_tool_names = list(consulting_tools.keys())
    assert any(name.startswith("zendesk_") for name in consulting_tool_names), \
        "consulting_v1 should have zendesk tools (domain-scoped, separate toolset copy)"

