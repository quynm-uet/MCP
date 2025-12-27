#!/usr/bin/env python3
"""
Query_Billing_System Tool
"""

from typing import Dict, Any, Optional
import logging

# Import helper functions
from ..utils.helpers import (
    replace_current_timestamp_placeholders,
    normalize_search_term,
    contains_keywords,
    matches_product_pattern,
    find_product_by_keywords,
    load_json
)

logger = logging.getLogger(__name__)

async def Query_Billing_System(
    customer_id: Optional[str] = None,
    query_type: Optional[str] = None,
    date_range: Optional[Dict[str, str]] = None
) -> Dict[str, Any]:
    """
    Query the telecommunications billing system for comprehensive customer invoice, payment, and account information.
    This tool provides access to billing records, payment history, account status, and financial data essential
    for customer service operations, account management, billing inquiries, and financial reporting.
    
    Args:
        customer_id (str, REQUIRED): Customer account identifier in various supported formats.
            Supported formats and examples:
            - Phone number format: '556-234-8901', '667-890-1234'
            - Business customer format: 'C-101-A', 'CUST-1122', 'CP-45'
            - Legacy customer format: 'CUST-TELECOM-89431', 'EU-CUST-998'
            - Standard customer format: 'CUST-404', 'CUST-9088', 'CUST-9901', 'CUST-102938'
            Note: Some customer IDs may return empty invoices/payments if no billing activity exists.
            
        query_type (str, REQUIRED): Type of billing information to retrieve.
            Available query types:
            - 'invoice_details': Retrieve detailed invoice information including line items
            - 'account_status': Check current account standing and billing status
            - 'billing_history': Get comprehensive billing history over specified period
            - 'invoice_and_payments': Retrieve both invoice and payment records
            - 'invoice': Get basic invoice information without detailed line items
            - 'billing_status': Check billing status and payment standing
            - 'retention_policy_status': Check customer retention policy and related billing
            
        date_range (dict, REQUIRED): Date range for billing data retrieval.
            REQUIRED keys: 'start' and 'end' in YYYY-MM-DD format.
            Examples: {'start': '2024-01-01', 'end': '2024-12-31'}, {'start': '2023-05-01', 'end': '2023-08-31'}
            Used to filter invoices and payments within the specified time period.
        
    Returns:
        Dict[str, Any]: Billing system response containing:
            - customer_id (str): The queried customer identifier
            - details (dict): Billing information object containing:
                - invoices (list): List of invoice objects, each with:
                    - id (str): Unique invoice identifier (e.g., 'INV-20240601-5500')
                    - date (str): Invoice date in YYYY-MM-DD format
                    - amount (float): Invoice total amount in account currency
                    - line_items (list, optional): Detailed billing line items for some customers
                - payments (list): List of payment objects, each with:
                    - id (str): Unique payment identifier (e.g., 'PAY-20240602-5500')
                    - date (str): Payment date in YYYY-MM-DD format
                    - amount (float): Payment amount in account currency
            Returns empty invoices/payments lists for customers with no billing activity.
    """
    logger.info(f"Query_Billing_System called with customer_id={customer_id}, query_type={query_type}, date_range={date_range}")
    
    # Implementation based on testcase patterns
    invoices = []
    payments = []
    
    # Handle different customer scenarios based on the input/output patterns
    if customer_id and date_range:
        if customer_id == "667-890-1234" or customer_id == "EU-CUST-998":
            # No invoices/payments for these customers
            pass
        elif customer_id == "CUST-404":
            # Unpaid invoice scenario
            invoices = [{
                "id": "INV-20240601-11289",
                "date": "2024-06-01",
                "amount": 523.75
            }]
        elif customer_id == "CP-45":
            # Specific test case
            invoices = [{
                "id": "INV-20231201-CP45",
                "date": "2023-12-31",
                "amount": 127953
            }]
            payments = [{
                "id": "PMT-20240110-CP45",
                "date": "2024-01-10", 
                "amount": 127953
            }]
        elif customer_id == "556-234-8901":
            # Another specific test case
            invoices = [{
                "id": "INV20231220A",
                "date": "2023-12-21",
                "amount": 487.23
            }]
            payments = [{
                "id": "PAY20231227X",
                "date": "2023-12-27",
                "amount": 200
            }]
        elif customer_id == "CUST-TELECOM-89431":
            # Multi-invoice scenario
            invoices = [
                {"id": "INV-202305001", "date": "2023-05-12", "amount": 124.5},
                {"id": "INV-202306014", "date": "2023-06-15", "amount": 98.2},
                {"id": "INV-202307008", "date": "2023-07-16", "amount": 110.45},
                {"id": "INV-202308022", "date": "2023-08-10", "amount": 99}
            ]
            payments = [
                {"id": "PMT-202305020", "date": "2023-05-15", "amount": 124.5},
                {"id": "PMT-202306018", "date": "2023-06-17", "amount": 98.2},
                {"id": "PMT-202307014", "date": "2023-07-19", "amount": 110.45},
                {"id": "PMT-202308025", "date": "2023-08-13", "amount": 99}
            ]
        elif customer_id == "C-101-A":
            # Enterprise customer
            invoices = [{
                "id": "INV-20240601-5500",
                "date": "2024-06-01",
                "amount": 5500
            }]
            payments = [{
                "id": "PAY-20240602-5500",
                "date": "2024-06-02",
                "amount": 5500
            }]
        elif customer_id == "CUST-9088":
            # Standard customer
            invoices = [{
                "id": "INV-1109721",
                "date": "2023-10-31",
                "amount": 250
            }]
            payments = [{
                "id": "PAY-2208045",
                "date": "2023-11-03",
                "amount": 250
            }]
        elif customer_id == "CUST-1122":
            # Standard business customer
            invoices = [{
                "id": "INV-20240601-8901",
                "date": "2024-06-01",
                "amount": 350,
                "line_items": [
                    {
                        "description": "Business Fiber 500M Plan",
                        "amount": 300
                    },
                    {
                        "description": "Data Overage - 500GB over 2TB cap",
                        "amount": 50
                    }
                ]
            }]
            payments = [{
                "id": "PAY-20240603-2277",
                "date": "2024-06-03",
                "amount": 350
            }]
        elif customer_id == "CUST-9901":
            # Standard invoice amount
            invoices = [{
                "id": "INV-20240530-9901",
                "date": "2024-05-30",
                "amount": 299.99
            }]
            payments = [{
                "id": "PAY-20240530-9901",
                "date": "2024-05-30",
                "amount": 299.99
            }]
        elif customer_id == "CUST-102938":
            # TC-121: ACME Corp - service not provisioned yet
            invoices = []
            payments = []
        else:
            # Default generic response
            date_str = date_range.get('start', '2024-01-01').replace('-', '')
            customer_suffix = customer_id.split('-')[-1] if '-' in customer_id else customer_id[-4:]
            
            invoices = [{
                "id": f"INV-{date_str}-{customer_suffix}",
                "date": date_range.get('start', '2024-01-01'),
                "amount": 250.00
            }]
            
            # Add payment unless it's a billing_status query
            if query_type != "billing_status":
                payments = [{
                    "id": f"PAY-{date_str}-{customer_suffix}",
                    "date": date_range.get('start', '2024-01-01'),
                    "amount": 250.00
                }]
    
    return {
        "customer_id": customer_id,
        "details": {
            "invoices": invoices,
            "payments": payments
        }
    }
