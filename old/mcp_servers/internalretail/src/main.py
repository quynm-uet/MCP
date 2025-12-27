#!/usr/bin/env python3
"""
Entry point for External Retail MCP Server
"""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

import mcp.types as types
import starlette
import starlette.requests
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from mcp.server.lowlevel import Server
from mcp.server.streamable_http_manager import StreamableHTTPSessionManager
from starlette.types import Receive, Scope, Send

# Import all tool functions from tools.py
from tools import (
    Get_SAP_OrderStatus,
    Update_SAP_ShippingAddress,
    Send_Email_Confirmation,
    Get_Product_Attributes,
    Search_Knowledge_Base,
    Search_Inventory_Products,
    Get_Product_Recommendations,
    Validate_PromoCode,
    Create_Return_Request,
    Reset_Customer_Password,
    Fetch_Website_Content,
    Check_Compliance_Regulations,
    Create_Maintenance_Ticket,
    Get_SAP_InventoryLevel,
    Get_VendorMgmt_Analytics,
    Search_ProductMaster_Catalog,
    Query_LMS_Completion,
    Get_Workforce_Schedule,
    Query_Analytics_Sales,
    Query_POS_Transactions,
    Query_WMS_StockLocation,
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create MCP server
mcp_server = Server(name="External Retail")


@mcp_server.list_tools()
async def list_tools() -> list[types.Tool]:
    """List all available tools with comprehensive descriptions for agent usage."""
    return [
        types.Tool(
            name="Get_SAP_OrderStatus",
            description="Retrieve detailed order status information from the SAP system. Returns comprehensive order details including customer information, shipping status, dates, and addresses. Use this tool when customers ask about their order status, delivery information, or order history.",
            inputSchema={
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "The unique order identifier to look up. Format examples: 'SAH-2024-89234', 'R20240615-73921', 'ORD583429'. Required for all order status queries.",
                    },
                    "conversation_id": {
                        "type": "string",
                        "description": "Optional conversation tracking identifier for customer service workflows. Format: 'conv-1750356015670-x2v6xxag0'. Used for session tracking and audit purposes.",
                    },
                },
                "required": ["order_id"],
            },
        ),
        types.Tool(
            name="Update_SAP_ShippingAddress",
            description="Update shipping address and/or delivery method for existing orders in the SAP system. Use this tool when customers want to change their delivery address, upgrade shipping speed, or modify delivery instructions. Can also pause orders for later delivery.",
            inputSchema={
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "The order ID to update. Must be a valid existing order ID. Examples: 'SAH-2024-89235', 'ORD583429'.",
                    },
                    "shipment_address": {
                        "type": "string",
                        "description": "New shipping address. Can be a full address or partial address update. Examples: '456 Oak St', '1427 Maple Drive, Suite 202, Springfield, IL 62704, USA'.",
                    },
                    "shipment_method": {
                        "type": "string",
                        "description": "Shipping method or delivery option. Valid values: 'standard', 'express', 'overnight', 'hold' (to pause order), 'Delivery on YYYY-MM-DD' (for scheduled delivery). Examples: 'express', 'hold', 'Delivery on 2024-06-27'.",
                    },
                    "conversation_id": {
                        "type": "string",
                        "description": "Optional conversation tracking identifier for audit and customer service workflows.",
                    },
                    "customer_id": {
                        "type": "string",
                        "description": "Customer identifier for verification purposes. Examples: 'CUST-33583', 'CUS-458723'. Used to validate order ownership.",
                    },
                },
                "required": ["order_id"],
            },
        ),
        types.Tool(
            name="Send_Email_Confirmation",
            description="Send automated email confirmations to customers using predefined templates. Use this tool for order confirmations, password resets, shipping updates, return confirmations, and other customer communications.",
            inputSchema={
                "type": "object",
                "properties": {
                    "to": {
                        "type": "string",
                        "description": "Recipient email address. Must be a valid email format. Examples: 'customer@email.com', 'user123@oldmail.com'.",
                    },
                    "subject": {
                        "type": "string",
                        "description": "Email subject line. Should be descriptive and relevant to the email type. Examples: 'Your Order Confirmation', 'Password Reset Request', 'Shipping Update for Order SAH-2024-89240'.",
                    },
                    "template": {
                        "type": "string",
                        "description": "Email template identifier. Valid templates: 'order_confirmation', 'password_reset', 'customer_password_reset', 'reset-password-retail-customer', 'return_label', 'return_label_italy_gift', 'shipping_update', 'order_pause_confirmation', 'order_delivery_rescheduled', 'account_deactivated'. Choose based on the type of email being sent.",
                    },
                    "data": {
                        "type": "object",
                        "description": "Template data containing variables to populate the email template. Structure varies by template. Common fields: customer_id, order_id, reset_link, order_date, status, total_amount, shipment_address. Example: {'customer_id': 'CUST-58932', 'reset_link': 'https://reset.example.com/token123'}",
                    },
                    "order_id": {
                        "type": "string",
                        "description": "Order ID if the email relates to a specific order. Used for order-related templates like shipping updates and confirmations.",
                    },
                },
                "required": ["to", "subject", "template"],
            },
        ),
        types.Tool(
            name="Get_Product_Attributes",
            description="Retrieve detailed product attributes and specifications. Use this tool when customers ask about product features, specifications, compatibility, colors, sizes, or technical details. Returns structured attribute data for informed purchasing decisions.",
            inputSchema={
                "type": "object",
                "properties": {
                    "product_id": {
                        "type": "string",
                        "description": "Unique product identifier in the system. Examples: 'PROD-123', 'ITEM-456'. Use when you have the specific product ID.",
                    },
                    "sku": {
                        "type": "string",
                        "description": "Stock Keeping Unit - the product's SKU code. Examples: 'SKU-456', 'GUCCI-88745-BLK', 'DYSON-AIRWRAP-001'. Often used for inventory and catalog lookups.",
                    },
                    "product_name": {
                        "type": "string",
                        "description": "Product name or title to search for. Examples: 'iPhone case', 'Samsung TV', 'Dyson Airwrap', 'Nike Runner', 'Wireless Earbuds', 'Ergonomic Office Chair'. Use exact or partial product names.",
                    },
                    "category": {
                        "type": "string",
                        "description": "Product category for filtering. Common categories: 'Electronics', 'Clothing', 'Home & Garden', 'Sports', 'Beauty', 'Automotive'. Helps narrow down search results.",
                    },
                    "attributes": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Specific attributes to retrieve. Common attributes: 'size', 'color', 'price', 'weight', 'brand', 'warranty', 'material', 'compatibility', 'power', 'dimensions'. Leave empty to get all available attributes.",
                    },
                },
                "required": [],
            },
        ),
        types.Tool(
            name="Search_Knowledge_Base",
            description="Search the company knowledge base for policies, procedures, product information, and customer service guidance. Use this tool to answer customer questions about policies, troubleshooting, account management, and general company information.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query for the knowledge base. Examples: 'return policy', 'shipping methods', 'account recovery options', 'warranty information', 'store hours', 'international shipping', 'loyalty program', 'size charts'. Use descriptive keywords related to the customer's question.",
                    },
                    "category": {
                        "type": "string",
                        "description": "Category filter for targeted search. Valid categories: 'policies', 'user help', 'products', 'customer service', 'promotions', 'account management', 'shipping', 'returns'. Use to narrow down search scope when you know the topic area.",
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of search results to return. Default: 5. Range: 1-20. Use higher values for comprehensive searches, lower for quick answers.",
                    },
                    "include_metadata": {
                        "type": "boolean",
                        "description": "Whether to include additional metadata in search results such as article tags, last updated dates, and relevance scores. Default: false. Set to true for detailed information.",
                    },
                },
                "required": ["query"],
            },
        ),
        types.Tool(
            name="Search_Inventory_Products",
            description="Search product inventory across warehouses and stores. Use this tool to check product availability, find products by various criteria, verify stock levels, and locate items for customers. Returns real-time inventory data with quantities and locations.",
            inputSchema={
                "type": "object",
                "properties": {
                    "search_term": {
                        "type": "string",
                        "description": "General product search term. Examples: 'wireless earbuds', 'Nike Air Max', 'designer bag', 'kitchen appliances', 'eco-friendly', 'gaming laptop'. Use for broad product searches.",
                    },
                    "product_name": {
                        "type": "string",
                        "description": "Specific product name to search for. More precise than search_term. Examples: 'Sony ABC123 Wireless Earbuds', 'Metal Table Lamp', 'Lavender Soy Candle'.",
                    },
                    "sku": {
                        "type": "string",
                        "description": "Stock Keeping Unit for exact product lookup. Examples: 'SKU-12345', 'CANDLE-LAVSOY-22', 'SONY-ABC123', 'GUCCI-88745-BLK'. Use for precise inventory checks.",
                    },
                    "location": {
                        "type": "string",
                        "description": "Warehouse or store location to search. Examples: 'Warehouse A', 'Main Warehouse', 'Italy', 'Brooklyn', 'Chicago'. Use for location-specific availability.",
                    },
                    "color": {
                        "type": "string",
                        "description": "Product color filter. Examples: 'red', 'blue', 'black', 'white', 'green', 'gold', 'silver', 'rose gold'. Can use comma-separated for multiple colors: 'green,gold'.",
                    },
                    "size": {
                        "type": "string",
                        "description": "Product size filter. Examples: 'S', 'M', 'L', 'XL', '10', '12', '13'. Size formats vary by product category (clothing sizes, shoe sizes, etc.).",
                    },
                    "category": {
                        "type": "string",
                        "description": "Product category filter. Examples: 'Electronics', 'Clothing', 'Footwear', 'Home & Garden', 'Kitchen Appliances', 'Sports', 'Beauty'. Use to narrow search scope.",
                    },
                    "price_min": {
                        "type": "number",
                        "description": "Minimum price filter in dollars. Examples: 0, 50, 100, 500. Use for price range searches.",
                    },
                    "price_max": {
                        "type": "number",
                        "description": "Maximum price filter in dollars. Examples: 50, 100, 500, 1000. Use with price_min for price range filtering.",
                    },
                    "in_stock_only": {
                        "type": "boolean",
                        "description": "Whether to return only in-stock items. Default: true. Set to false to include out-of-stock items in results.",
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of results to return. Default: 10. Range: 1-50. Use higher values for comprehensive searches.",
                    },
                    "offset": {
                        "type": "integer",
                        "description": "Pagination offset for large result sets. Default: 0. Use for getting additional results beyond the limit.",
                    },
                    "store_id": {
                        "type": "string",
                        "description": "Specific store identifier for store-specific inventory. Examples: 'STORE-001', 'STORE-NYC-001'. Use for checking availability at specific retail locations.",
                    },
                },
                "required": [],
            },
        ),
        types.Tool(
            name="Get_Product_Recommendations",
            description="Generate personalized product recommendations based on various criteria. Use this tool to suggest similar products, complementary items, trending products, or category-based recommendations to help customers discover relevant products.",
            inputSchema={
                "type": "object",
                "properties": {
                    "product_id": {
                        "type": "string",
                        "description": "Base product ID to generate recommendations from. Use when customer is viewing a specific product and wants similar items.",
                    },
                    "user_id": {
                        "type": "string",
                        "description": "User identifier for personalized recommendations based on purchase history and preferences. Examples: 'USER-123', 'CUST-789'.",
                    },
                    "category": {
                        "type": "string",
                        "description": "Product category for category-based recommendations. Valid categories: 'electronics', 'clothing', 'home', 'sports', 'beauty', 'automotive'. Use for browsing within specific categories.",
                    },
                    "recommendation_type": {
                        "type": "string",
                        "description": "Type of recommendations to generate. Valid types: 'similar' (similar products), 'similar_items' (exact similarity matching), 'complementary' (items that go well together), 'trending' (popular items), 'best_sellers' (top-selling products), 'category_based' (within same category). Choose based on the recommendation context.",
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of recommendations to return. Default: 5. Range: 1-20. Adjust based on interface space and user needs.",
                    },
                    "price_from": {
                        "type": "number",
                        "description": "Minimum price filter for recommendations in dollars. Examples: 0, 25, 50, 100. Use to match customer budget constraints.",
                    },
                    "price_to": {
                        "type": "number",
                        "description": "Maximum price filter for recommendations in dollars. Examples: 30, 50, 100, 150, 500. Use with price_from for budget-appropriate suggestions.",
                    },
                    "embedding": {
                        "type": "array",
                        "items": {"type": "number"},
                        "description": "Product embedding vector for similarity-based recommendations. Advanced feature for ML-powered recommendations. Usually auto-generated from product features.",
                    },
                    "product_name": {
                        "type": "string",
                        "description": "Product name to base recommendations on. Examples: 'Nike Air Max', 'iPhone case', 'wireless earbuds'. Alternative to product_id when you have the product name.",
                    },
                },
                "required": [],
            },
        ),
        types.Tool(
            name="Validate_PromoCode",
            description="Validate promotional codes and discount coupons for customer orders. Use this tool to check if promo codes are valid, expired, already used, or have usage restrictions. Returns validation status and applicable discount information.",
            inputSchema={
                "type": "object",
                "properties": {
                    "promo_code": {
                        "type": "string",
                        "description": "Primary promotional code to validate. Examples: 'SAVE20', 'WELCOME10', 'SUMMER2024', 'EXTRA15', 'SUMMER25'. Case-sensitive validation.",
                    },
                    "code": {
                        "type": "string",
                        "description": "Alternative parameter for promotional code. Use when promo_code is not provided. Same format as promo_code.",
                    },
                    "order_total": {
                        "type": "number",
                        "description": "Total order amount in dollars for minimum purchase validation. Some codes require minimum order values. Examples: 50.00, 100.00, 250.00.",
                    },
                    "customer_id": {
                        "type": "string",
                        "description": "Customer identifier for usage tracking and restrictions. Examples: 'CUST-123', 'USER-456'. Used to check if customer has already used the code.",
                    },
                    "product_ids": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of product IDs in the order for product-specific promotions. Examples: ['PROD-001', 'PROD-002']. Some codes apply only to specific products.",
                    },
                    "apply_to_cart": {
                        "type": "boolean",
                        "description": "Whether to apply the validated code to the customer's cart. Default: false. Set to true to automatically apply valid codes.",
                    },
                },
                "required": [],
            },
        ),
        types.Tool(
            name="Create_Return_Request",
            description="Create return requests for customer orders. Use this tool when customers want to return items due to defects, wrong size, incorrect products, or other issues. Generates return authorization and tracking information.",
            inputSchema={
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "Order ID containing items to be returned. Must be a valid existing order. Examples: 'SAH-2024-89301', 'SAH-2024-89230', 'R20240615-73921'.",
                    },
                    "reason": {
                        "type": "string",
                        "description": "Reason for the return request. Common reasons: 'defective item', 'doesn't fit', 'wrong product', 'wrong size', 'wrong color', 'damaged in shipping', 'customer request', 'not as described', 'quality issues'. Be specific for processing efficiency.",
                    },
                    "return_type": {
                        "type": "string",
                        "description": "Type of return processing requested. Valid types: 'refund' (money back), 'exchange' (different item), 'store_credit' (credit for future purchases). Default: 'refund'.",
                    },
                    "conversation_id": {
                        "type": "string",
                        "description": "Conversation tracking identifier for customer service workflows and audit trails.",
                    },
                    "items": {
                        "type": "array",
                        "items": {"type": "object"},
                        "description": "Specific items to return from the order. Each object should contain item details like SKU, quantity, reason. If not provided, assumes all items from the order are being returned.",
                    },
                    "customer_id": {
                        "type": "string",
                        "description": "Customer identifier for verification and tracking. Examples: 'CUST-58932', 'CUST-123'. Used to validate order ownership.",
                    },
                },
                "required": ["order_id", "reason"],
            },
        ),
        types.Tool(
            name="Reset_Customer_Password",
            description="Reset customer account passwords and generate temporary access credentials. Use this tool for password reset requests, account recovery, and security-related password management. Can send reset emails and generate temporary passwords.",
            inputSchema={
                "type": "object",
                "properties": {
                    "email": {
                        "type": "string",
                        "description": "Customer email address for password reset. Examples: 'customer@email.com', 'user@example.org', 'abc@abc.com'. Must be registered in the system.",
                    },
                    "send_email": {
                        "type": "boolean",
                        "description": "Whether to send password reset email to customer. Default: true. Set to false for internal password resets without email notification.",
                    },
                    "temporary_password": {
                        "type": "boolean",
                        "description": "Whether to generate a temporary password for immediate access. Default: true. Temporary passwords allow customers to log in while setting a new permanent password.",
                    },
                    "verification_method": {
                        "type": "string",
                        "description": "Method for sending reset verification. Valid methods: 'email' (email link), 'sms' (text message), 'app' (mobile app notification). Default: 'email'. Choose based on customer preference and security requirements.",
                    },
                },
                "required": [],
            },
        ),
        types.Tool(
            name="Fetch_Website_Content",
            description="Fetch and retrieve content from company websites and web pages. Use this tool to get current information from web pages, policy documents, product pages, and other online resources when customers need up-to-date information not available in the knowledge base.",
            inputSchema={
                "type": "object",
                "properties": {
                    "url": {
                        "type": "string",
                        "description": "URL to fetch content from. Must be a valid HTTP/HTTPS URL. Examples: 'https://sahara.com/returns', 'https://www.sahara.com/size-guide', 'https://sahara.com/stores', 'https://sahara.com/promotions'. Use company domains for reliable content.",
                    },
                    "format": {
                        "type": "string",
                        "description": "Output format for the retrieved content. Valid formats: 'html' (raw HTML), 'text' (plain text), 'json' (structured data), 'markdown' (formatted text). Default: 'html'. Choose based on how you need to process the content.",
                    },
                    "content_type": {
                        "type": "string",
                        "description": "Alternative parameter to 'format' for specifying content type. Use when 'format' is not provided. Same values as format parameter.",
                    },
                    "cache": {
                        "type": "boolean",
                        "description": "Whether to use cached content for faster responses. Default: true. Set to false when you need the most current information and can't use cached data.",
                    },
                },
                "required": ["url"],
            },
        ),
        types.Tool(
            name="Check_Compliance_Regulations",
            description="Check compliance regulations for retail operations. Use this tool to lookup regulatory requirements, compliance policies, and safety standards for different types of business operations.",
            inputSchema={
                "type": "object",
                "properties": {
                    "regulation_type": {
                        "type": "string",
                        "description": "Type of regulation to check. Examples: 'DEA', 'financial', 'tax', 'equipment safety compliance', 'health', 'environmental', 'labor', 'OSHA', 'fire_safety'.",
                    },
                    "category": {
                        "type": "string",
                        "description": "Specific category within the regulation type. Examples: 'schedule_II', 'gift_card_limits', 'exemption', 'retail equipment audit documentation', 'food handling', 'waste disposal', 'overtime'.",
                    },
                    "effective_date": {
                        "type": "string",
                        "description": "Optional date from which regulation is effective (format: YYYY-MM-DD).",
                    },
                },
                "required": ["regulation_type", "category"],
            },
        ),
        types.Tool(
            name="Create_Maintenance_Ticket",
            description="Create maintenance tickets for equipment issues. Use this tool when equipment needs repair, maintenance, or inspection. Automatically assigns technicians based on priority and location.",
            inputSchema={
                "type": "object",
                "properties": {
                    "equipment_id": {
                        "type": "string",
                        "description": "ID of the equipment requiring maintenance. Examples: 'EQ-001', 'HVAC-Floor2', 'POS-Terminal-3'.",
                    },
                    "issue_description": {
                        "type": "string",
                        "description": "Detailed description of the issue. Be specific about symptoms, error messages, or observed problems.",
                    },
                    "priority": {
                        "type": "string",
                        "description": "Priority level for the maintenance request. Valid values: 'critical', 'urgent', 'high', 'medium', 'normal'. Critical issues get immediate response.",
                    },
                    "location": {
                        "type": "string",
                        "description": "Location where the equipment is situated. Examples: 'Floor 2 Break Room', 'Main Sales Floor', 'Loading Dock A'.",
                    },
                },
                "required": [
                    "equipment_id",
                    "issue_description",
                    "priority",
                    "location",
                ],
            },
        ),
        types.Tool(
            name="Get_SAP_InventoryLevel",
            description="Get inventory level information from SAP system. Use this tool to check stock levels, reorder points, and warehouse availability for specific products.",
            inputSchema={
                "type": "object",
                "properties": {
                    "sku": {
                        "type": "string",
                        "description": "Stock Keeping Unit identifier. Examples: 'SKU-12345', 'PROD-001', 'ABC-123'.",
                    },
                    "store_id": {
                        "type": "string",
                        "description": "Store identifier. Examples: 'STORE-001', 'NYC-001', 'LAX-MAIN'.",
                    },
                    "include_warehouse": {
                        "type": "boolean",
                        "description": "Whether to include warehouse stock levels in addition to store stock. Default: false.",
                    },
                },
                "required": ["sku", "store_id"],
            },
        ),
        types.Tool(
            name="Get_VendorMgmt_Analytics",
            description="Get vendor management analytics and performance metrics. Use this tool to analyze vendor performance, delivery rates, quality scores, and other vendor-related KPIs.",
            inputSchema={
                "type": "object",
                "properties": {
                    "metrics": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of metrics to retrieve. Examples: ['delivery_rate', 'quality_score', 'cost_effectiveness', 'compliance_rating'].",
                    },
                    "date_range": {
                        "type": "object",
                        "description": "Date range for analytics. Examples: {'start': '2024-01-01', 'end': '2024-12-31'} or {'recent': true}.",
                    },
                    "vendor_id": {
                        "type": "string",
                        "description": "Optional vendor identifier to filter results to specific vendor.",
                    },
                },
                "required": ["metrics", "date_range"],
            },
        ),
        types.Tool(
            name="Search_ProductMaster_Catalog",
            description="Search the product master catalog for detailed product information. Use this tool to find products, check specifications, and get catalog data across the entire product database.",
            inputSchema={
                "type": "object",
                "properties": {
                    "search_term": {
                        "type": "string",
                        "description": "Product search term. Can be product name, SKU, or product description. Examples: 'gaming headset', 'EL-5983', 'Matcha Latte Kit'.",
                    },
                    "active_only": {
                        "type": "boolean",
                        "description": "Whether to search only active products. Default: true.",
                    },
                    "store_ids": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of store IDs to search within.",
                    },
                    "date_range": {
                        "type": "object",
                        "description": "Date range for search filtering.",
                    },
                    "metrics": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Metrics to include in results.",
                    },
                    "group_by": {
                        "type": "string",
                        "description": "Field to group results by.",
                    },
                    "category": {
                        "type": "string",
                        "description": "Product category filter. Examples: 'electronics', 'grocery', 'audio', 'beverages'.",
                    },
                },
                "required": [
                    "search_term",
                    "active_only",
                    "store_ids",
                    "date_range",
                    "metrics",
                    "group_by",
                ],
            },
        ),
        types.Tool(
            name="Query_LMS_Completion",
            description="Query Learning Management System for training completion status. Use this tool to check employee training records, certifications, and compliance status.",
            inputSchema={
                "type": "object",
                "properties": {
                    "employee_ids": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of employee IDs to check training for.",
                    },
                    "training_type": {
                        "type": "string",
                        "description": "Type of training to check. Examples: 'safety', 'food_safety', 'POS', 'sales_training', 'mandatory'.",
                    },
                    "date_range": {
                        "type": "object",
                        "description": "Date range for training completion check. Examples: {'recent': true}, {'start': '2024-01-01', 'end': '2024-12-31'}.",
                    },
                    "certification": {
                        "type": "string",
                        "description": "Optional specific certification to check. Examples: 'safety_basic', 'food_handler', 'POS_basic'.",
                    },
                },
                "required": ["employee_ids", "training_type", "date_range"],
            },
        ),
        types.Tool(
            name="Get_Workforce_Schedule",
            description="Get workforce scheduling information. Use this tool to check employee schedules, shift assignments, and staffing information for stores and departments.",
            inputSchema={
                "type": "object",
                "properties": {
                    "date_range": {
                        "type": "object",
                        "description": "Date range to get schedule for. Examples: {'start': '2024-06-01', 'end': '2024-06-07'} or {'next_week': true}.",
                    },
                    "store_id": {
                        "type": "string",
                        "description": "Store identifier. Examples: '1703', '2145', 'NYC-104', 'KR-102'.",
                    },
                    "department": {
                        "type": "string",
                        "description": "Department to check schedules for. Examples: 'sales', 'electronics', 'grocery', 'customer_service'.",
                    },
                    "shift": {
                        "type": "string",
                        "description": "Shift type to filter by. Examples: 'morning', 'evening', 'night', 'all'.",
                    },
                },
                "required": ["date_range", "store_id", "department", "shift"],
            },
        ),
        types.Tool(
            name="Query_Analytics_Sales",
            description="Query sales analytics and performance data. Use this tool to get sales metrics, revenue data, transaction analysis, and business intelligence insights.",
            inputSchema={
                "type": "object",
                "properties": {
                    "store_ids": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of store IDs to include in analytics.",
                    },
                    "date_range": {
                        "type": "object",
                        "description": "Date range for analytics. Examples: {'start': '2024-01-01', 'end': '2024-12-31'}, {'last_week': true}.",
                    },
                    "metrics": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Metrics to retrieve. Examples: ['revenue', 'transactions', 'avg_order_value', 'units_sold'].",
                    },
                    "sku_ids": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Optional SKU IDs to filter analytics by specific products.",
                    },
                    "search_term": {
                        "type": "string",
                        "description": "Optional search term to filter products.",
                    },
                    "category": {
                        "type": "string",
                        "description": "Optional product category to filter by.",
                    },
                    "active_only": {
                        "type": "boolean",
                        "description": "Whether to include only active products.",
                    },
                    "group_by": {
                        "type": "string",
                        "description": "Optional field to group results by.",
                    },
                },
                "required": [
                    "store_ids",
                    "date_range",
                    "metrics",
                    "sku_ids",
                    "search_term",
                    "category",
                    "active_only",
                ],
            },
        ),
        types.Tool(
            name="Query_POS_Transactions",
            description="Query Point of Sale transaction data. Use this tool to search and analyze transaction records, payment data, and sales history from POS systems.",
            inputSchema={
                "type": "object",
                "properties": {
                    "filters": {
                        "type": "object",
                        "description": "Filters to apply to transaction search. Examples: {'payment_method': 'credit', 'amount_min': 100}.",
                    },
                    "date_range": {
                        "type": "object",
                        "description": "Date range for transaction search. Examples: {'start': '2024-06-01', 'end': '2024-06-30'}.",
                    },
                    "store_id": {
                        "type": "string",
                        "description": "Store ID to search transactions from. Examples: '1010', '2145', 'ALL', 'online'.",
                    },
                    "include_voids": {
                        "type": "boolean",
                        "description": "Whether to include voided transactions in results.",
                    },
                },
                "required": ["filters", "date_range", "store_id", "include_voids"],
            },
        ),
        types.Tool(
            name="Query_WMS_StockLocation",
            description="Query Warehouse Management System for stock location information. Use this tool to find where products are stored, check stock locations, and manage warehouse inventory.",
            inputSchema={
                "type": "object",
                "properties": {
                    "department": {
                        "type": "string",
                        "description": "Department to search in. Examples: 'electronics', 'grocery', 'health_beauty', 'audio', 'logistics'.",
                    },
                    "location_type": {
                        "type": "string",
                        "description": "Type of location to search. Examples: 'warehouse', 'store', 'shelf', 'freezer', 'delivery_zone'.",
                    },
                    "sku": {
                        "type": "string",
                        "description": "Optional SKU to search for specific product location.",
                    },
                },
                "required": ["department", "location_type"],
            },
        ),
    ]


@mcp_server.call_tool()
async def call_tool(name: str, arguments: dict) -> Any:
    """Route tool calls to the appropriate function."""
    try:
        if name == "Get_SAP_OrderStatus":
            return await Get_SAP_OrderStatus(**arguments)
        elif name == "Update_SAP_ShippingAddress":
            return await Update_SAP_ShippingAddress(**arguments)
        elif name == "Send_Email_Confirmation":
            return await Send_Email_Confirmation(**arguments)
        elif name == "Get_Product_Attributes":
            return await Get_Product_Attributes(**arguments)
        elif name == "Search_Knowledge_Base":
            return await Search_Knowledge_Base(**arguments)
        elif name == "Search_Inventory_Products":
            return await Search_Inventory_Products(**arguments)
        elif name == "Get_Product_Recommendations":
            return await Get_Product_Recommendations(**arguments)
        elif name == "Validate_PromoCode":
            return await Validate_PromoCode(**arguments)
        elif name == "Create_Return_Request":
            return await Create_Return_Request(**arguments)
        elif name == "Reset_Customer_Password":
            return await Reset_Customer_Password(**arguments)
        elif name == "Fetch_Website_Content":
            return await Fetch_Website_Content(**arguments)
        elif name == "Check_Compliance_Regulations":
            return await Check_Compliance_Regulations(**arguments)
        elif name == "Create_Maintenance_Ticket":
            return await Create_Maintenance_Ticket(**arguments)
        elif name == "Get_SAP_InventoryLevel":
            return await Get_SAP_InventoryLevel(**arguments)
        elif name == "Get_VendorMgmt_Analytics":
            return await Get_VendorMgmt_Analytics(**arguments)
        elif name == "Search_ProductMaster_Catalog":
            return await Search_ProductMaster_Catalog(**arguments)
        elif name == "Query_LMS_Completion":
            return await Query_LMS_Completion(**arguments)
        elif name == "Get_Workforce_Schedule":
            return await Get_Workforce_Schedule(**arguments)
        elif name == "Query_Analytics_Sales":
            return await Query_Analytics_Sales(**arguments)
        elif name == "Query_POS_Transactions":
            return await Query_POS_Transactions(**arguments)
        elif name == "Query_WMS_StockLocation":
            return await Query_WMS_StockLocation(**arguments)
        else:
            raise ValueError(f"Unknown tool: {name}")
    except Exception as e:
        logger.error(f"Error calling tool {name}: {e}")
        raise


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Manage the lifecycle of the application."""
    logger.info("Starting External Retail MCP Server")
    yield
    logger.info("Shutting down External Retail MCP Server")


# Create FastAPI app
app = FastAPI(
    title="External Retail MCP Server",
    description="MCP Server for External Retail tools",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


async def log_requests(request: Request, call_next):
    """Log incoming requests."""
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    logger.info(
        f"{request.method} {request.url.path} - {response.status_code} - {process_time:.4f}s"
    )
    return response


app.middleware("http")(log_requests)

# Create session manager for MCP server
session_manager = StreamableHTTPSessionManager(mcp_server, stateless=True)


class MCPApp:
    """ASGI app for MCP server."""

    def __init__(self, session_manager: StreamableHTTPSessionManager):
        self.session_manager = session_manager

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Handle ASGI requests."""
        if scope["type"] == "http":
            request = starlette.requests.Request(scope, receive)
            response = await self.session_manager.handle_request(request)
            await response(scope, receive, send)
        else:
            # Handle other scope types (websocket, etc.)
            await send(
                {
                    "type": "http.response.start",
                    "status": 404,
                    "headers": [[b"content-type", b"text/plain"]],
                }
            )
            await send(
                {
                    "type": "http.response.body",
                    "body": b"Not Found",
                }
            )


# Mount MCP app at /mcp endpoint
mcp_asgi_app = MCPApp(session_manager)
app.mount("/mcp", mcp_asgi_app)


@app.get("/")
async def root():
    """Root endpoint."""
    return {"message": "External Retail MCP Server is running", "version": "1.0.0"}


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}


if __name__ == "__main__":
    import time
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
