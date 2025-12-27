#!/usr/bin/env python3
"""Test script for TC-096 and TC-097"""

import json
import asyncio
import sys
sys.path.append('src')

from src.tools import Search_ProductMaster_Catalog, Get_Workforce_Schedule, Create_Maintenance_Ticket, Query_Analytics_Sales

async def test_tc096():
    """Test TC-096: Search ProductMaster Catalog and Get Workforce Schedule with old data"""
    print("\n=== Testing TC-096 ===")
    
    # Test 1: Search_ProductMaster_Catalog
    print("\nTest 1: Search_ProductMaster_Catalog")
    result1 = await Search_ProductMaster_Catalog(
        search_term="fish",
        category="history",
        active_only=True
    )
    print(f"Result: {json.dumps(result1, indent=2)}")
    
    # Test 2: Get_Workforce_Schedule with old data
    print("\nTest 2: Get_Workforce_Schedule with old data")
    result2 = await Get_Workforce_Schedule(
        date_range={"start_date": "2023-03-01", "end_date": "2023-04-01"},
        store_id="NYC-104",
        department="Seafood",
        shift=None  # Pass None for null
    )
    print(f"Result: {json.dumps(result2, indent=2)}")
    
    # Check results
    tc096_pass = (
        result1.get("products") == [] and
        result1.get("timestamp") == "2025-06-20T16:45:37.031Z" and
        result2.get("schedules") == [] and
        result2.get("timestamp") == "2025-06-20T16:45:37.031Z"
    )
    
    print(f"\nTC-096 Result: {'PASS' if tc096_pass else 'FAIL'}")
    return tc096_pass

async def test_tc097():
    """Test TC-097: Air conditioning maintenance ticket and sales analytics"""
    print("\n=== Testing TC-097 ===")
    
    # Test 1: Create_Maintenance_Ticket
    print("\nTest 1: Create_Maintenance_Ticket")
    result1 = await Create_Maintenance_Ticket(
        equipment_id="Air conditioner",
        issue_description="Air conditioning is not functioning properly at Store 1283. Customers and staff have reported discomfort and inconsistent cooling.",
        priority="high",
        location="Store 1283"
    )
    print(f"Result: {json.dumps(result1, indent=2)}")
    
    # Test 2: Query_Analytics_Sales
    print("\nTest 2: Query_Analytics_Sales")
    result2 = await Query_Analytics_Sales(
        store_ids=["1283"],
        date_range={"start": "2024-06-01", "end": "2024-06-20"},
        metrics=["revenue", "transactions"],
        group_by="week"
    )
    print(f"Result: {json.dumps(result2, indent=2)}")
    
    # Check results
    tc097_pass = (
        result1.get("ticket_id") == "MT-2024-0215" and
        result1.get("timestamp") == "2025-06-20T16:45:37.031Z" and
        result2.get("timestamp") == "2025-06-20T16:45:37.031Z" and
        len(result2.get("results", [])) == 3
    )
    
    print(f"\nTC-097 Result: {'PASS' if tc097_pass else 'FAIL'}")
    return tc097_pass

async def main():
    """Run tests for TC-096 and TC-097"""
    tc096_result = await test_tc096()
    tc097_result = await test_tc097()
    
    print("\n=== SUMMARY ===")
    print(f"TC-096: {'PASS' if tc096_result else 'FAIL'}")
    print(f"TC-097: {'PASS' if tc097_result else 'FAIL'}")
    
    if tc096_result and tc097_result:
        print("\nAll tests passed!")
        return 0
    else:
        print("\nSome tests failed!")
        return 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)