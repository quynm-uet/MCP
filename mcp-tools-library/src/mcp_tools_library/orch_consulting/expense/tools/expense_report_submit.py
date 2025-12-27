"""Submit an expense report for approval.

Submits a Draft expense report for approval. The system automatically determines the approver based 
on the employee's current project assignment (from Workday.ProjectStaffing). Report must contain at 
least one expense item and all items over $75 must have receipts attached. Once submitted, items 
cannot be added or modified without manager approval to reopen.
"""

from typing import Type
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool, InMemoryDatabase
from ..models import ExpenseReport, ExpenseItem, ReportStatus


class ExpenseReportSubmitInput(BaseModel):
    """Input model for expense_report_submit tool."""
    
    report_id: str = Field(..., description="Unique expense report identifier", examples=["EXP-2025-00456"])


class ExpenseReportSubmitOutput(BaseModel):
    """Output model for expense_report_submit tool."""
    
    model_config = ConfigDict(extra='forbid')
    
    success: bool = Field(..., description="Whether the submission was successful")
    approver_id: str = Field(..., description="Employee ID of the assigned approver")
    submitted_date: str = Field(..., description="Date the report was submitted (ISO format)")


class ExpenseReportSubmit(Tool):
    """Submit an expense report for approval."""
    
    @property
    def name(self) -> str:
        return "report_submit"
    
    @property
    def description(self) -> str:
        return "Submit a Draft expense report for approval"
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return ExpenseReportSubmitInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return ExpenseReportSubmitOutput
    
    async def run(self, db: InMemoryDatabase, request: ExpenseReportSubmitInput) -> ExpenseReportSubmitOutput:
        """Execute the tool logic."""
        # Get the report
        all_reports = db.get_all(ExpenseReport)
        report = None
        for r in all_reports:
            if r.report_id == request.report_id:
                report = r
                break
        
        if not report:
            raise Tool.ExecutionError(f"Expense report not found: {request.report_id}")
        
        # Must be in Draft status
        if report.status != ReportStatus.DRAFT:
            raise Tool.ExecutionError(f"Cannot submit report in {report.status.value} status. Report must be in Draft status.")
        
        # Get all items for this report
        all_items = db.get_all(ExpenseItem)
        report_items = [i for i in all_items if i.report_id == request.report_id]
        
        # Must have at least one item
        if len(report_items) == 0:
            raise Tool.ExecutionError("Cannot submit report with no expense items")
        
        # Check that all items over $75 have receipts
        for item in report_items:
            if item.amount > 75.0 and not item.receipt_link:
                raise Tool.ExecutionError(f"Item {item.item_id} over $75 requires a receipt")
        
        # Determine approver (simplified - would normally come from Workday)
        # For mock purposes, use a default approver
        approver_id = "EMP-00789"
        
        # Get current date
        submitted_date = datetime.now().strftime("%Y-%m-%d")
        
        # Update report status
        report_dict = report.model_dump()
        report_dict["status"] = ReportStatus.SUBMITTED
        report_dict["approver_id"] = approver_id
        report_dict["submitted_date"] = submitted_date
        
        updated_report = ExpenseReport(**report_dict)
        db.update(updated_report)
        
        return ExpenseReportSubmitOutput(
            success=True,
            approver_id=approver_id,
            submitted_date=submitted_date
        )
