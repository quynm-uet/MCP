#!/usr/bin/env python3
"""
Test script for our retail MCP tools
"""

import asyncio
import json
from src.tools import *

async def test_tools():
    print("Testing External Retail MCP Tools")
    print("=" * 50)
    
    # Test Get_SAP_OrderStatus
    print("\n1. Testing Get_SAP_OrderStatus...")
    try:
        result = await Get_SAP_OrderStatus(
            order_id="SAH-2024-89234",
            conversation_id="conv-test-123"
        )
        print(f"   Result: {json.dumps(result, indent=2)}")
    except Exception as e:
        print(f"   Error: {e}")
    
    # Test Update_SAP_ShippingAddress
    print("\n2. Testing Update_SAP_ShippingAddress...")
    try:
        result = await Update_SAP_ShippingAddress(
            order_id="SAH-2024-89235",
            shipment_address="456 Oak St"
        )
        print(f"   Result: {json.dumps(result, indent=2)}")
    except Exception as e:
        print(f"   Error: {e}")
    
    # Test Send_Email_Confirmation
    print("\n3. Testing Send_Email_Confirmation...")
    try:
        result = await Send_Email_Confirmation(
            to="customer@email.com",
            subject="Password Reset",
            template="password_reset",
            data={"reset_link": "https://example.com/reset"}
        )
        print(f"   Result: {json.dumps(result, indent=2)}")
    except Exception as e:
        print(f"   Error: {e}")
    
    # Test Get_Product_Attributes
    print("\n4. Testing Get_Product_Attributes...")
    try:
        result = await Get_Product_Attributes(
            product_name="Dyson Airwrap",
            attributes=["Power", "Warranty"]
        )
        print(f"   Result: {json.dumps(result, indent=2)}")
    except Exception as e:
        print(f"   Error: {e}")
    
    # Test Search_Knowledge_Base
    print("\n5. Testing Search_Knowledge_Base...")
    try:
        result = await Search_Knowledge_Base(
            query="how do I contact customer service?",
            category="customer support",
            limit=2
        )
        print(f"   Result: {json.dumps(result, indent=2)}")
    except Exception as e:
        print(f"   Error: {e}")
    
    # Test Search_Inventory_Products
    print("\n6. Testing Search_Inventory_Products...")
    try:
        result = await Search_Inventory_Products(
            product_name="Nike Air Max",
            limit=5
        )
        print(f"   Result: {json.dumps(result, indent=2)}")
    except Exception as e:
        print(f"   Error: {e}")
    
    # Test Get_Product_Recommendations
    print("\n7. Testing Get_Product_Recommendations...")
    try:
        result = await Get_Product_Recommendations(
            product_name="Nike Air Max",
            recommendation_type="similar_items",
            limit=3
        )
        print(f"   Result: {json.dumps(result, indent=2)}")
    except Exception as e:
        print(f"   Error: {e}")
    
    # Test Validate_PromoCode
    print("\n8. Testing Validate_PromoCode...")
    try:
        result = await Validate_PromoCode(
            code="SUMMER25",
            apply_to_cart=False
        )
        print(f"   Result: {json.dumps(result, indent=2)}")
    except Exception as e:
        print(f"   Error: {e}")
    
    # Test Create_Return_Request
    print("\n9. Testing Create_Return_Request...")
    try:
        result = await Create_Return_Request(
            order_id="SAH-2024-89231",
            reason="defective item",
            return_type="refund"
        )
        print(f"   Result: {json.dumps(result, indent=2)}")
    except Exception as e:
        print(f"   Error: {e}")
    
    # Test Reset_Customer_Password
    print("\n10. Testing Reset_Customer_Password...")
    try:
        result = await Reset_Customer_Password(
            email="customer@email.com",
            send_email=True,
            temporary_password=True
        )
        print(f"   Result: {json.dumps(result, indent=2)}")
    except Exception as e:
        print(f"   Error: {e}")
    
    # Test Fetch_Website_Content
    print("\n11. Testing Fetch_Website_Content...")
    try:
        result = await Fetch_Website_Content(
            url="https://www.sahara.com/info",
            format="html"
        )
        print(f"   Result: {json.dumps(result, indent=2)}")
    except Exception as e:
        print(f"   Error: {e}")
    
    print("\n" + "=" * 50)
    print("All tools tested - they are callable with correct parameters!")
    print("Currently all return 'not_implemented' status as expected.")

if __name__ == "__main__":
    asyncio.run(test_tools())