"""Retrieve an expense report by ID.

Returns expense report details including status, approver, and submission information. 
Use to check report status, review approval workflow, or verify report details before submission.
"""

from typing import Type, Optional
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool, InMemoryDatabase
from ..models import ExpenseReport


class ExpenseReportGetInput(BaseModel):
    """Input model for expense_report_get tool."""
    
    report_id: str = Field(..., description="Unique expense report identifier", examples=["EXP-2025-00456"])


class ExpenseReportGetOutput(BaseModel):
    """Output model for expense_report_get tool."""
    
    model_config = ConfigDict(extra='forbid')
    
    report_id: str = Field(..., description="Unique expense report identifier")
    employee_id: str = Field(..., description="Employee ID who owns this report")
    report_name: str = Field(..., description="Report name/description")
    project_code: Optional[str] = Field(None, description="Primary project code for billing")
    status: str = Field(..., description="Report status")
    approver_id: Optional[str] = Field(None, description="Current approver employee ID")
    submitted_date: Optional[str] = Field(None, description="Submission date (ISO format)")


class ExpenseReportGet(Tool):
    """Retrieve an expense report by ID."""
    
    @property
    def name(self) -> str:
        return "report_get"
    
    @property
    def description(self) -> str:
        return "Retrieve an expense report by ID with status and approval information"
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return ExpenseReportGetInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return ExpenseReportGetOutput
    
    async def run(self, db: InMemoryDatabase, request: ExpenseReportGetInput) -> ExpenseReportGetOutput:
        """Execute the tool logic."""
        # Get all reports and find the requested one
        all_reports = db.get_all(ExpenseReport)
        report = None
        for r in all_reports:
            if r.report_id == request.report_id:
                report = r
                break
        
        if not report:
            raise Tool.ExecutionError(f"Expense report not found: {request.report_id}")
        
        return ExpenseReportGetOutput(
            report_id=report.report_id,
            employee_id=report.employee_id,
            report_name=report.report_name,
            project_code=report.project_code,
            status=report.status.value,
            approver_id=report.approver_id,
            submitted_date=report.submitted_date
        )
