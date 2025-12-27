"""
Tool for retrieving a single item from CoreBanking tables.
"""

from typing import Dict, List, Optional, Type, Union
from pydantic import BaseModel, Field
from mcp_core import Tool
from mcp_core.db import InMemoryDatabase
from ..models import (
    CreditFacility,
    FacilityTransaction,
    PaymentTransaction,
    ClientPaymentTariff,
)


class GetItemInput(BaseModel):
    """Input model for get_item tool."""
    
    table: str = Field(
        ...,
        description="Target table name (CreditFacilities, FacilityTransactions, PaymentTransactions, ClientPaymentTariffs).",
        examples=["CreditFacilities"]
    )
    id: Optional[str] = Field(
        None,
        description="Unique identifier of the record (primary key). Use either id or filter, not both.",
        examples=["FAC-00123"]
    )
    filter: Optional[Dict[str, Union[str, List[str]]]] = Field(
        None,
        description="Filter object for finding a single record. Use either id or filter, not both.",
        examples=[{"account_id": "ACC-00123", "facility_type": "Revolving Credit Facility", "status": "Active"}]
    )
    select: Optional[List[str]] = Field(
        None,
        description="Optional list of columns to return.",
        examples=["account_id", "metric_value"]
    )


class GetItemOutput(BaseModel):
    """Output model for get_item tool."""
    
    item: Dict[str, Union[str, int, float, bool, None]] = Field(
        ...,
        description="The retrieved item."
    )


class GetItemTool(Tool):
    """Retrieve a single item from a table by unique identifier or filter."""
    
    # Table name to model class mapping
    TABLE_MODELS = {
        "CreditFacilities": CreditFacility,
        "FacilityTransactions": FacilityTransaction,
        "PaymentTransactions": PaymentTransaction,
        "ClientPaymentTariffs": ClientPaymentTariff,
    }
    
    # Primary key fields for each table
    PRIMARY_KEYS = {
        "CreditFacilities": "facility_id",
        "FacilityTransactions": "transaction_id",
        "PaymentTransactions": "transaction_id",
        "ClientPaymentTariffs": "tariff_id",
    }
    
    @property
    def name(self) -> str:
        return "get_item"
    
    @property
    def description(self) -> str:
        return (
            "Retrieve a single item from a table by unique identifier or filter. "
            "Reads one record from a specified table by its unique id or by a simple filter. "
            "Optionally limit returned columns using 'select'. Use this when you expect exactly "
            "one result (e.g., lookup by facility_id or transaction_id)."
        )
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return GetItemInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return GetItemOutput
    
    async def run(self, db: InMemoryDatabase, request: GetItemInput) -> GetItemOutput:
        """Retrieve a single item from the database."""
        
        # Validate table name
        if request.table not in self.TABLE_MODELS:
            raise Tool.ExecutionError(
                f"Invalid table name: {request.table}. "
                f"Valid tables: {', '.join(self.TABLE_MODELS.keys())}"
            )
        
        # Validate that either id or filter is provided, but not both
        if request.id is not None and request.filter is not None:
            raise Tool.ExecutionError("Provide either 'id' or 'filter', not both.")
        
        if request.id is None and request.filter is None:
            raise Tool.ExecutionError("Either 'id' or 'filter' must be provided.")
        
        # Get the model class
        model_class = self.TABLE_MODELS[request.table]
        
        # Get all items of this type
        all_items = db.get_all(model_class)
        
        # Find the matching item
        if request.id is not None:
            # Search by primary key
            primary_key = self.PRIMARY_KEYS[request.table]
            matching_items = [
                item for item in all_items
                if getattr(item, primary_key) == request.id
            ]
        else:
            # Search by filter
            matching_items = []
            for item in all_items:
                match = True
                for field_name, filter_value in request.filter.items():
                    if not hasattr(item, field_name):
                        match = False
                        break
                    
                    item_value = getattr(item, field_name)
                    
                    # Extract enum value if it's an enum
                    if hasattr(item_value, 'value'):
                        item_value = item_value.value
                    
                    # Support both single values and lists
                    if isinstance(filter_value, list):
                        if item_value not in filter_value:
                            match = False
                            break
                    else:
                        if item_value != filter_value:
                            match = False
                            break
                
                if match:
                    matching_items.append(item)
        
        # Check that exactly one item was found
        if len(matching_items) == 0:
            raise Tool.ExecutionError(
                f"No item found in table '{request.table}' matching the criteria."
            )
        
        if len(matching_items) > 1:
            raise Tool.ExecutionError(
                f"Multiple items found in table '{request.table}' matching the criteria. "
                f"Expected exactly one item."
            )
        
        item = matching_items[0]
        
        # Convert to dict
        item_dict = item.model_dump()
        
        # Apply field selection if specified
        if request.select:
            # Always include the primary key
            primary_key = self.PRIMARY_KEYS[request.table]
            fields_to_include = set(request.select)
            fields_to_include.add(primary_key)
            
            item_dict = {
                k: v for k, v in item_dict.items()
                if k in fields_to_include
            }
        
        return GetItemOutput(item=item_dict)
