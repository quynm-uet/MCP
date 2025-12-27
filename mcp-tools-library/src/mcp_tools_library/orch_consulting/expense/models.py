"""Data models for Expense System."""

from enum import Enum
from typing import ClassVar, Optional

from pydantic import BaseModel, Field


class ReportStatus(str, Enum):
    """Expense report workflow status."""

    DRAFT = "Draft"
    SUBMITTED = "Submitted"
    PENDING_APPROVAL = "Pending Approval"
    APPROVED = "Approved"
    REJECTED = "Rejected"
    PAID = "Paid"
    CANCELLED = "Cancelled"


class ExpenseCategory(str, Enum):
    """Expense categories for policy compliance."""

    TRAVEL_AIRFARE = "Travel - Airfare"
    TRAVEL_HOTEL = "Travel - Hotel"
    TRAVEL_GROUND = "Travel - Ground Transportation"
    MEALS = "Meals & Entertainment"
    CLIENT_ENTERTAINMENT = "Client Entertainment"
    OFFICE_SUPPLIES = "Office Supplies"
    TECHNOLOGY = "Technology"
    TRAINING = "Training & Development"
    OTHER = "Other"


class TableList(BaseModel):
    """List of available tables in Expense System."""

    tables: list[str] = Field(default=["ExpenseReports", "ExpenseItems"])


class ExpenseReport(BaseModel):
    """Expense report header with approval workflow."""

    table_name: ClassVar[str] = "expensereports"

    report_id: str = Field(..., description="Unique expense report identifier")
    employee_id: str = Field(..., description="Employee ID who owns this report")
    report_name: str = Field(..., description="Report name/description")
    project_code: Optional[str] = Field(None, description="Primary project code for billing")
    status: ReportStatus = Field(..., description="Report status")
    approver_id: Optional[str] = Field(None, description="Current approver employee ID")
    submitted_date: Optional[str] = Field(None, description="Submission date (ISO format)")

    def get_id(self) -> str:
        """Return the unique identifier for this report."""
        return self.report_id


class ExpenseItem(BaseModel):
    """Individual expense line item with transaction details."""

    table_name: ClassVar[str] = "expenseitems"

    item_id: str = Field(..., description="Unique expense item identifier")
    report_id: str = Field(..., description="Parent expense report ID")
    expense_date: str = Field(..., description="Expense date (ISO format)")
    amount: float = Field(..., description="Transaction amount")
    currency: str = Field(..., description="Currency code (e.g., USD, EUR, GBP)")
    category: ExpenseCategory = Field(..., description="Expense category")
    receipt_link: Optional[str] = Field(None, description="Link to receipt document")
    project_code: Optional[str] = Field(None, description="Project code for this item")
    project_allocation_percent: Optional[float] = Field(
        None, description="Allocation percentage (0-100)"
    )

    def get_id(self) -> str:
        """Return the unique identifier for this item."""
        return self.item_id
