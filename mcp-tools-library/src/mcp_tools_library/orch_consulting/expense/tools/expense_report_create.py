"""Create a new expense report.

Creates a new expense report in Draft status. Use this to start a new expense submission. 
After creation, add expense items using expense_item_add, then submit using expense_report_submit.
"""

from typing import Type
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool, InMemoryDatabase
from ..models import ExpenseReport, ReportStatus


class ExpenseReportCreateInput(BaseModel):
    """Input model for expense_report_create tool."""
    
    user_id: str = Field(..., description="Employee ID who is creating the expense report", examples=["EMP-00123"])
    report_name: str = Field(..., description="Descriptive name for the expense report", examples=["Client Meeting Travel - November 2025"])
    project_code: str = Field(..., description="Primary project code for billing allocation", examples=["PRJ-2025-001"])


class ExpenseReportCreateOutput(BaseModel):
    """Output model for expense_report_create tool."""
    
    model_config = ConfigDict(extra='forbid')
    
    report_id: str = Field(..., description="Unique identifier for the created expense report")


class ExpenseReportCreate(Tool):
    """Create a new expense report."""
    
    @property
    def name(self) -> str:
        return "report_create"
    
    @property
    def description(self) -> str:
        return "Create a new expense report in Draft status"
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return ExpenseReportCreateInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return ExpenseReportCreateOutput
    
    async def run(self, db: InMemoryDatabase, request: ExpenseReportCreateInput) -> ExpenseReportCreateOutput:
        """Execute the tool logic."""
        # Get existing reports to generate sequential ID
        all_reports = db.get_all(ExpenseReport)
        report_num = len(all_reports) + 1
        report_id = f"EXP-2025-{report_num:05d}"
        
        # Create new expense report in Draft status
        report = ExpenseReport(
            report_id=report_id,
            employee_id=request.user_id,
            report_name=request.report_name,
            project_code=request.project_code,
            status=ReportStatus.DRAFT,
            approver_id=None,
            submitted_date=None
        )
        
        db.create(report)
        
        return ExpenseReportCreateOutput(
            report_id=report_id
        )
