"""Add an expense item to an existing expense report.

Creates a new line item in the specified expense report. Include receipt link for expenses over $75 
(required by policy). For split expenses across multiple projects, add separate items with the same 
details but different project_code and project_allocation_percent.
"""

from typing import Type, Optional
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool, InMemoryDatabase
from ..models import ExpenseItem, ExpenseReport, ExpenseCategory


class ExpenseItemAddInput(BaseModel):
    """Input model for expense_item_add tool."""
    
    report_id: str = Field(..., description="Parent expense report ID", examples=["EXP-2025-00456"])
    expense_date: str = Field(..., description="Date when expense was incurred (ISO format YYYY-MM-DD)", examples=["2025-11-20"])
    amount: float = Field(..., description="Transaction amount (decimal)", examples=[145.50])
    currency: str = Field(..., description="Currency code (ISO 4217: USD, EUR, GBP, etc.)", examples=["USD"])
    category: str = Field(..., description="Expense category", examples=["Meals & Entertainment"])
    receipt_link: Optional[str] = Field(None, description="Link to receipt document (required for expenses > $75)", examples=["https://northbridge-onedrive.com/receipts/receipt_20251120_001.pdf"])


class ExpenseItemAddOutput(BaseModel):
    """Output model for expense_item_add tool."""
    
    model_config = ConfigDict(extra='forbid')
    
    item_id: str = Field(..., description="Unique identifier for the created expense item")


class ExpenseItemAdd(Tool):
    """Add an expense item to an existing expense report."""
    
    @property
    def name(self) -> str:
        return "item_add"
    
    @property
    def description(self) -> str:
        return "Add an expense item to an existing expense report"
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return ExpenseItemAddInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return ExpenseItemAddOutput
    
    async def run(self, db: InMemoryDatabase, request: ExpenseItemAddInput) -> ExpenseItemAddOutput:
        """Execute the tool logic."""
        # Verify that the report exists
        all_reports = db.get_all(ExpenseReport)
        report = None
        for r in all_reports:
            if r.report_id == request.report_id:
                report = r
                break
        
        if not report:
            raise Tool.ExecutionError(f"Expense report not found: {request.report_id}")
        
        # Get existing items to generate sequential ID
        all_items = db.get_all(ExpenseItem)
        item_num = len(all_items) + 1
        item_id = f"EXPITEM-2025-{item_num:05d}"
        
        # Create expense item
        item = ExpenseItem(
            item_id=item_id,
            report_id=request.report_id,
            expense_date=request.expense_date,
            amount=request.amount,
            currency=request.currency,
            category=ExpenseCategory(request.category),
            receipt_link=request.receipt_link,
            project_code=None,
            project_allocation_percent=None
        )
        
        db.create(item)
        
        return ExpenseItemAddOutput(
            item_id=item_id
        )
