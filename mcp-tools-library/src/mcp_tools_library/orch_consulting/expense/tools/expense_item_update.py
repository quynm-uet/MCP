"""Update an existing expense item.

Modifies one or more fields in an existing expense item. Commonly used to correct project codes, 
split expenses across multiple projects (by updating allocation percentages), or update transaction details. 
Cannot update items in reports with status 'Approved' or 'Paid'.
"""

from typing import Type, Dict, Union
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool, InMemoryDatabase
from ..models import ExpenseItem, ExpenseReport, ReportStatus, ExpenseCategory


class ExpenseItemUpdateInput(BaseModel):
    """Input model for expense_item_update tool."""
    
    item_id: str = Field(..., description="Unique expense item identifier", examples=["EXPITEM-2025-00789"])
    fields: Dict[str, Union[str, float, int, None]] = Field(..., description="Fields to update with new values", examples=[{"project_code": "PRJ-2025-002", "project_allocation_percent": 60}])


class ExpenseItemUpdateOutput(BaseModel):
    """Output model for expense_item_update tool."""
    
    model_config = ConfigDict(extra='forbid')
    
    success: bool = Field(..., description="Whether the update was successful")


class ExpenseItemUpdate(Tool):
    """Update an existing expense item."""
    
    @property
    def name(self) -> str:
        return "item_update"
    
    @property
    def description(self) -> str:
        return "Update an existing expense item (cannot update items in Approved or Paid reports)"
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return ExpenseItemUpdateInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return ExpenseItemUpdateOutput
    
    async def run(self, db: InMemoryDatabase, request: ExpenseItemUpdateInput) -> ExpenseItemUpdateOutput:
        """Execute the tool logic."""
        # Get all items and find the one to update
        all_items = db.get_all(ExpenseItem)
        item = None
        for i in all_items:
            if i.item_id == request.item_id:
                item = i
                break
        
        if not item:
            raise Tool.ExecutionError(f"Expense item not found: {request.item_id}")
        
        # Get the parent report to check status
        all_reports = db.get_all(ExpenseReport)
        report = None
        for r in all_reports:
            if r.report_id == item.report_id:
                report = r
                break
        
        if not report:
            raise Tool.ExecutionError(f"Parent report not found: {item.report_id}")
        
        # Cannot update items in Approved or Paid reports
        if report.status in [ReportStatus.APPROVED, ReportStatus.PAID]:
            raise Tool.ExecutionError(f"Cannot update items in {report.status.value} reports")
        
        # Merge the update fields into the current item
        item_dict = item.model_dump()
        for key, value in request.fields.items():
            if key == "category" and isinstance(value, str):
                # Convert string to ExpenseCategory enum
                item_dict[key] = ExpenseCategory(value)
            else:
                item_dict[key] = value
        
        # Create updated item with merged data
        updated_item = ExpenseItem(**item_dict)
        
        # Update in database
        db.update(updated_item)
        
        return ExpenseItemUpdateOutput(success=True)
