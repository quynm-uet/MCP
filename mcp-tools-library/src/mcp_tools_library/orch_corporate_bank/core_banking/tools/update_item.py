"""
Tool for updating items in CoreBanking tables.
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


class UpdateItemInput(BaseModel):
    """Input model for update_item tool."""
    
    table: str = Field(
        ...,
        description="Target table name (CreditFacilities, FacilityTransactions, PaymentTransactions, ClientPaymentTariffs).",
        examples=["CreditFacilities"]
    )
    id: Optional[str] = Field(
        None,
        description="Unique identifier of the record (alternative to 'filter').",
        examples=["FAC-00123"]
    )
    filter: Optional[Dict[str, Union[str, List[str]]]] = Field(
        None,
        description="Filter identifying the record to update (alternative to 'id').",
        examples=[{"facility_id": "FAC-00123"}]
    )
    item: Dict[str, Union[str, int, float, bool, None]] = Field(
        ...,
        description="Fields to update on the record.",
        examples=[{"currency": "CAD", "updated_at": "2025-12-07T10:30:00Z"}]
    )


class UpdateItemOutput(BaseModel):
    """Output model for update_item tool."""
    
    success: bool = Field(
        ...,
        description="Whether the update was successful."
    )


class UpdateItemTool(Tool):
    """Update one or more fields for a record in a table."""
    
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
        return "update_item"
    
    @property
    def description(self) -> str:
        return (
            "Update one or more fields for a record in a table. "
            "Updates an existing item. Identify the target via 'id' (primary key) or 'filter'. "
            "Provide only the fields to update in 'item' object. Typically used for updating "
            "facility currency, status, renewal flags, or tariff information."
        )
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return UpdateItemInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return UpdateItemOutput
    
    async def run(self, db: InMemoryDatabase, request: UpdateItemInput) -> UpdateItemOutput:
        """Update an item in the database."""
        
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
        
        # Update the item with new values
        item_dict = item.model_dump()
        item_dict.update(request.item)
        
        # Create updated instance
        updated_item = model_class(**item_dict)
        
        # Save to database
        db.update(updated_item)
        
        return UpdateItemOutput(success=True)
