"""Concur specific Pydantic models."""

import enum
from typing import Any, Dict, List, Optional, Union

from pydantic import BaseModel, ConfigDict, Field


class TableType(str, enum.Enum):
    """Enum of valid table types in Concur."""

    USERS = "Users"
    TRAVEL_REQUESTS = "TravelRequests"
    CORPORATE_CARD_TRANSACTIONS = "CorporateCardTransactions"
    CARD_TRANSACTION_DISPUTES = "CardTransactionDisputes"
    EXPENSE_ITEMS = "ExpenseItems"
    EXPENSE_REPORTS = "ExpenseReports"
    EXPENSE_LINES = "ExpenseLines"
    RECEIPTS = "Receipts"
    COST_CENTERS = "CostCenters"
    PROJECTS = "Projects"
    REPORT_EXPORTS = "ReportExports"


# Alias for consistency with other toolsets
TableName = TableType


class TravelRequestStatusEnum(str, enum.Enum):
    """Enum of valid travel request status values."""

    DRAFT = "Draft"
    SUBMITTED = "Submitted"


class CorporateCardTransactionDisputeStatusEnum(str, enum.Enum):
    """Enum of valid dispute status values."""

    PENDING = "pending"
    OPENED = "opened"
    CLOSED = "closed"


class CorporateCardTransactionStatusEnum(str, enum.Enum):
    """Enum of valid corporate card transaction status values."""

    OPEN = "Open"


class ExpenseItemReportStatusEnum(str, enum.Enum):
    """Enum of valid expense report status values."""

    OPEN = "open"


class ExpenseItemStatusEnum(str, enum.Enum):
    """Enum of valid expense item status values."""

    OPEN = "open"


class CorporateCardTransactionCategoryEnum(str, enum.Enum):
    """Enum of valid corporate card transaction category values."""

    MEALS = "Meals"
    LODGING = "Lodging"
    AIRFARE = "Airfare"
    GROUND_TRANSPORT = "GroundTransport"
    RIDESHARE = "Rideshare"
    PARKING_TOLLS = "ParkingTolls"


class ExpenseItemCategoryEnum(str, enum.Enum):
    """Enum of valid expense item category values."""

    LODGING = "Lodging"
    RIDESHARE = "Rideshare"


class ExpenseReportStatusEnum(str, enum.Enum):
    """Enum of valid expense report status values."""

    DRAFT = "draft"
    SUBMITTED = "submitted"
    APPROVED = "approved"
    REJECTED = "rejected"


class ExpenseLineTypeEnum(str, enum.Enum):
    """Enum of valid expense line type values."""

    CARD = "card"
    MILEAGE = "mileage"
    OTHER = "other"


class ExpenseLineStatusEnum(str, enum.Enum):
    """Enum of valid expense line status values."""

    OPEN = "open"
    SUBMITTED = "submitted"


class ExpenseLineCategoryEnum(str, enum.Enum):
    """Enum of valid expense line category values."""

    LODGING = "Lodging"
    MEALS = "Meals"
    GROUND_TRANSPORT = "GroundTransport"
    RIDESHARE = "Rideshare"


class ReportExportFormatEnum(str, enum.Enum):
    """Enum of valid report export format values."""

    PDF = "PDF"


class User(BaseModel):
    """User entity model."""

    model_config = ConfigDict(extra="forbid")

    user_id: str = Field(..., description="Unique Concur user identifier.")
    email: str = Field(..., description="User's primary work email.")

    def get_id(self) -> str:
        """Return the ID of this user."""
        return self.user_id


class TravelRequest(BaseModel):
    """Travel request entity model."""

    model_config = ConfigDict(extra="forbid")

    request_id: str = Field(..., description="Unique travel request identifier.")
    user_id: str = Field(..., description="Owner of the travel request.")
    destinations: Optional[List[str]] = Field(None, description="Array of destination strings.")
    dates: Optional[Dict[str, str]] = Field(None, description="Trip dates with start and end (ISO-8601).")
    purpose: Optional[str] = Field(None, description="Purpose text for the trip.")
    cost_estimate: Optional[float] = Field(None, description="Estimated trip cost (numeric).")
    approver_id: Optional[str] = Field(None, description="Approver user_id when explicitly routed.")
    status: Optional[TravelRequestStatusEnum] = Field(None, description="Workflow status (e.g., Draft, Submitted).")

    def get_id(self) -> str:
        """Return the ID of this travel request."""
        return self.request_id


class CorporateCardTransaction(BaseModel):
    """Corporate card transaction entity model."""

    model_config = ConfigDict(extra="forbid")

    txn_id: str = Field(..., description="Unique transaction identifier.")
    user_id: str = Field(..., description="Cardholder user_id.")
    post_date: Optional[str] = Field(None, description="Transaction post date (ISO-8601).")
    amount: Optional[float] = Field(None, description="Transaction amount.")
    currency: Optional[str] = Field(None, description="Transaction currency code (e.g., USD).")
    merchant: Optional[str] = Field(None, description="Merchant name.")
    category: Optional[CorporateCardTransactionCategoryEnum] = Field(
        None, description="Spending category (e.g., Meals, Lodging, Airfare, GroundTransport, Rideshare, ParkingTolls)."
    )
    card_last4: Optional[str] = Field(None, description="Last 4 digits of the corporate card.")
    report_id: Optional[str] = Field(None, description="Matched expense report id (use null/omitted when unmatched).")
    matched_report_id: Optional[str] = Field(None, description="Alias for report_id for backward compatibility.")
    is_personal: Optional[bool] = Field(None, description="Whether the transaction is marked personal (true/false).")
    has_receipt: Optional[bool] = Field(None, description="Indicates if a receipt is already attached (true/false).")
    comments: Optional[Union[str, List[str]]] = Field(
        None, description="Array or text of comments for reconciliation."
    )
    receipt_link: Optional[str] = Field(None, description="Link to supporting receipt in SharePoint.")
    status: Optional[CorporateCardTransactionStatusEnum] = Field(None, description="Record status for filters (e.g., Open).")

    def get_id(self) -> str:
        """Return the ID of this corporate card transaction."""
        return self.txn_id


class CardTransactionDispute(BaseModel):
    """Card transaction dispute entity model."""

    model_config = ConfigDict(extra="forbid")

    txn_id: str = Field(..., description="Transaction id being disputed.")
    dispute_status: Optional[CorporateCardTransactionDisputeStatusEnum] = Field(
        None, description="Dispute workflow status (e.g., pending)."
    )
    dispute_reason: Optional[str] = Field(None, description="Program code for dispute reason.")
    updated_at: Optional[str] = Field(None, description="Last update timestamp for dispute (ISO-8601).")

    def get_id(self) -> str:
        """Return the ID of this dispute (same as transaction ID)."""
        return self.txn_id


class ExpenseItem(BaseModel):
    """Expense item entity model."""

    model_config = ConfigDict(extra="forbid")

    id: str = Field(..., description="Expense item id.")
    user_id: str = Field(..., description="Owner user_id.")
    report_status: Optional[ExpenseItemReportStatusEnum] = Field(None, description="Status of the expense report (e.g., open).")
    status: Optional[ExpenseItemStatusEnum] = Field(None, description="Item status (e.g., open).")
    category: Optional[ExpenseItemCategoryEnum] = Field(None, description="Category (e.g., Lodging, Rideshare).")
    merchant: Optional[str] = Field(None, description="Merchant name.")
    date: Optional[str] = Field(None, description="Transaction date (ISO-8601).")
    amount: Optional[float] = Field(None, description="Transaction amount.")
    receipt_link: Optional[str] = Field(None, description="Link to supporting receipt in SharePoint.")

    def get_id(self) -> str:
        """Return the ID of this expense item."""
        return self.id


class ExpenseReport(BaseModel):
    """Expense report entity model."""

    model_config = ConfigDict(extra="forbid")

    report_id: str = Field(..., description="Unique expense report identifier.")
    owner_user_id: str = Field(..., description="Report owner (Concur user_id).")
    title: Optional[str] = Field(None, description="Report title.")
    status: Optional[ExpenseReportStatusEnum] = Field(None, description="Workflow status (e.g., draft, submitted).")
    created_at: Optional[str] = Field(None, description="Creation timestamp (ISO-8601).")
    submitted_at: Optional[str] = Field(None, description="Submission timestamp (ISO-8601).")

    def get_id(self) -> str:
        """Return the ID of this expense report."""
        return self.report_id


class ExpenseLine(BaseModel):
    """Expense line entity model."""

    model_config = ConfigDict(extra="forbid")

    line_id: str = Field(..., description="Unique line identifier.")
    report_id: str = Field(..., description="Parent expense report id.")
    user_id: str = Field(..., description="Owner user_id (for matching convenience).")
    type: Optional[ExpenseLineTypeEnum] = Field(None, description="Type: card/mileage/other.")
    merchant: Optional[str] = Field(None, description="Merchant or description.")
    amount: Optional[float] = Field(None, description="Amount of the line.")
    currency: Optional[str] = Field(None, description="Currency code (e.g., USD).")
    category: Optional[ExpenseLineCategoryEnum] = Field(
        None, description="Category (e.g., Lodging, Meals, GroundTransport, Rideshare)."
    )
    attendees: Optional[List[str]] = Field(None, description="List of attendee names/emails.")
    receipt_id: Optional[str] = Field(None, description="Linked receipt id (see Receipts table).")
    cost_center: Optional[str] = Field(None, description="Cost center code applied.")
    project_code: Optional[str] = Field(None, description="Project code applied.")
    allocation_percent: Optional[float] = Field(None, description="Allocation percent (0-100).")
    status: Optional[ExpenseLineStatusEnum] = Field(None, description="Line status (e.g., open, submitted).")
    date: Optional[str] = Field(None, description="Transaction date (ISO-8601).")

    def get_id(self) -> str:
        """Return the ID of this expense line."""
        return self.line_id


class Receipt(BaseModel):
    """Receipt entity model."""

    model_config = ConfigDict(extra="forbid")

    receipt_id: str = Field(..., description="Unique receipt identifier.")
    file_name: str = Field(..., description="Original file name.")
    url: str = Field(..., description="Link to the uploaded file (e.g., SharePoint URL).")
    uploaded_by_user_id: str = Field(..., description="Who uploaded the receipt (user_id).")
    uploaded_at: Optional[str] = Field(None, description="Upload timestamp (ISO-8601).")

    def get_id(self) -> str:
        """Return the ID of this receipt."""
        return self.receipt_id


class CostCenter(BaseModel):
    """Cost center entity model."""

    model_config = ConfigDict(extra="forbid")

    cost_center_code: str = Field(..., description="Unique cost center code.")
    cost_center_name: str = Field(..., description="Display name for the cost center.")
    is_active: Optional[bool] = Field(None, description="Whether the cost center is active.")

    def get_id(self) -> str:
        """Return the ID of this cost center."""
        return self.cost_center_code


class Project(BaseModel):
    """Project entity model."""

    model_config = ConfigDict(extra="forbid")

    project_code: str = Field(..., description="Unique project code.")
    project_name: str = Field(..., description="Display name for the project.")
    is_active: Optional[bool] = Field(None, description="Whether the project is active.")

    def get_id(self) -> str:
        """Return the ID of this project."""
        return self.project_code


class ReportExport(BaseModel):
    """Report export entity model."""

    model_config = ConfigDict(extra="forbid")

    export_id: str = Field(..., description="Unique export job identifier.")
    report_id: str = Field(..., description="Report id that was exported.")
    export_url: str = Field(..., description="URL for the exported artifact.")
    exported_at: Optional[str] = Field(None, description="Export completion timestamp (ISO-8601).")
    format: Optional[ReportExportFormatEnum] = Field(None, description="Export format (e.g., PDF).")

    def get_id(self) -> str:
        """Return the ID of this report export."""
        return self.export_id


class Item(BaseModel):
    """Generic item record returned from a Concur table."""

    model_config = ConfigDict(extra="allow")


class TableList(BaseModel):
    """List of available tables in Concur connector."""

    tables: List[str] = Field(description="Array of table names.")


# === CREATE INPUT MODELS ===

class UserCreateInput(BaseModel):
    """Input schema for creating a user."""

    user_id: str = Field(..., description="Unique Concur user identifier.", examples=["USER-00123"])
    email: str = Field(..., description="User's primary work email.", examples=["user@example.com"])


class TravelRequestCreateInput(BaseModel):
    """Input schema for creating a travel request."""

    request_id: Optional[str] = Field(None, description="Request ID. If not provided, will be auto-generated.", examples=["REQ-001234"])
    user_id: str = Field(..., description="User ID of the requester.", examples=["USER-00123"])
    destinations: Optional[List[str]] = Field(None, description="List of destinations.", examples=[["Mexico City, MX", "Cancun, MX"]])
    dates: Optional[Dict[str, str]] = Field(None, description="Travel dates with start and end.", examples=[{"start": "2025-08-10", "end": "2025-08-12"}])
    purpose: Optional[str] = Field(None, description="Purpose of the travel.", examples=["Vendor meetings"])
    cost_estimate: Optional[float] = Field(None, description="Estimated cost.", examples=[18000.0])
    approver_id: Optional[str] = Field(None, description="ID of the approver.", examples=["USER-CFO-01"])
    status: Optional[TravelRequestStatusEnum] = Field(None, description="Request status.", examples=["Draft"])


class CorporateCardTransactionCreateInput(BaseModel):
    """Input schema for creating a corporate card transaction."""

    txn_id: Optional[str] = Field(None, description="Transaction ID. If not provided, will be auto-generated.", examples=["TXN-123"])
    user_id: str = Field(..., description="User ID of the cardholder.", examples=["USER-00123"])
    post_date: Optional[str] = Field(None, description="Post date of the transaction.", examples=["2025-08-10"])
    amount: Optional[float] = Field(None, description="Transaction amount.", examples=[150.50])
    currency: Optional[str] = Field(None, description="Transaction currency code.", examples=["USD"])
    merchant: Optional[str] = Field(None, description="Merchant name.", examples=["Starbucks"])
    category: Optional[CorporateCardTransactionCategoryEnum] = Field(None, description="Spending category.", examples=["Meals"])
    card_last4: Optional[str] = Field(None, description="Last 4 digits of the corporate card.", examples=["1234"])
    report_id: Optional[str] = Field(None, description="Matched expense report id.", examples=["REP-001"])
    matched_report_id: Optional[str] = Field(None, description="Alias for report_id for backward compatibility.", examples=["REP-001"])
    is_personal: Optional[bool] = Field(None, description="Whether the transaction is marked personal.", examples=[False])
    has_receipt: Optional[bool] = Field(None, description="Indicates if a receipt is already attached.", examples=[True])
    comments: Optional[Union[str, List[str]]] = Field(None, description="Comments for reconciliation.", examples=["Business meal"])
    receipt_link: Optional[str] = Field(None, description="Link to receipt.", examples=["https://example.com/receipt.pdf"])
    status: Optional[CorporateCardTransactionStatusEnum] = Field(None, description="Transaction status.", examples=["Open"])


class ExpenseItemCreateInput(BaseModel):
    """Input schema for creating an expense item."""

    id: Optional[str] = Field(None, description="Expense item ID. If not provided, will be auto-generated.", examples=["EXP-001"])
    user_id: str = Field(..., description="User ID of the expense submitter.", examples=["USER-00123"])
    report_status: Optional[ExpenseItemReportStatusEnum] = Field(None, description="Status of the expense report.", examples=["open"])
    status: Optional[ExpenseItemStatusEnum] = Field(None, description="Expense item status.", examples=["open"])
    category: Optional[ExpenseItemCategoryEnum] = Field(None, description="Expense category.", examples=["Lodging"])
    merchant: Optional[str] = Field(None, description="Merchant name.", examples=["Restaurant ABC"])
    date: Optional[str] = Field(None, description="Expense date.", examples=["2025-08-10"])
    amount: Optional[float] = Field(None, description="Expense amount.", examples=[75.50])
    receipt_link: Optional[str] = Field(None, description="Link to receipt.", examples=["https://example.com/receipt.pdf"])


class CardTransactionDisputeCreateInput(BaseModel):
    """Input schema for creating a card transaction dispute."""

    txn_id: str = Field(..., description="Transaction id being disputed.", examples=["TXN-123"])
    dispute_status: Optional[CorporateCardTransactionDisputeStatusEnum] = Field(None, description="Dispute workflow status.", examples=["pending"])
    dispute_reason: Optional[str] = Field(None, description="Program code for dispute reason.", examples=["CARD_NOT_PRESENT"])
    updated_at: Optional[str] = Field(None, description="Last update timestamp for dispute.", examples=["2025-08-10T12:00:00Z"])


class ExpenseReportCreateInput(BaseModel):
    """Input schema for creating an expense report."""

    report_id: Optional[str] = Field(None, description="Report ID. If not provided, will be auto-generated.", examples=["REP-001"])
    owner_user_id: str = Field(..., description="Report owner user ID.", examples=["USER-00123"])
    title: Optional[str] = Field(None, description="Report title.", examples=["Q3 Travel Expenses"])
    status: Optional[ExpenseReportStatusEnum] = Field(None, description="Workflow status.", examples=["draft"])
    created_at: Optional[str] = Field(None, description="Creation timestamp.", examples=["2025-08-10T12:00:00Z"])
    submitted_at: Optional[str] = Field(None, description="Submission timestamp.", examples=["2025-08-10T12:00:00Z"])


class ExpenseLineCreateInput(BaseModel):
    """Input schema for creating an expense line."""

    line_id: Optional[str] = Field(None, description="Line ID. If not provided, will be auto-generated.", examples=["LINE-001"])
    report_id: str = Field(..., description="Parent expense report id.", examples=["REP-001"])
    user_id: str = Field(..., description="Owner user_id.", examples=["USER-00123"])
    type: Optional[ExpenseLineTypeEnum] = Field(None, description="Type: card/mileage/other.", examples=["card"])
    merchant: Optional[str] = Field(None, description="Merchant or description.", examples=["Restaurant ABC"])
    amount: Optional[float] = Field(None, description="Amount of the line.", examples=[75.50])
    currency: Optional[str] = Field(None, description="Currency code.", examples=["USD"])
    category: Optional[ExpenseLineCategoryEnum] = Field(None, description="Category.", examples=["Meals"])
    attendees: Optional[List[str]] = Field(None, description="List of attendee names/emails.", examples=[["john@example.com"]])
    receipt_id: Optional[str] = Field(None, description="Linked receipt id.", examples=["REC-001"])
    cost_center: Optional[str] = Field(None, description="Cost center code applied.", examples=["CC-001"])
    project_code: Optional[str] = Field(None, description="Project code applied.", examples=["PROJ-001"])
    allocation_percent: Optional[float] = Field(None, description="Allocation percent (0-100).", examples=[100.0])
    status: Optional[ExpenseLineStatusEnum] = Field(None, description="Line status.", examples=["open"])
    date: Optional[str] = Field(None, description="Transaction date.", examples=["2025-08-10"])


class ReceiptCreateInput(BaseModel):
    """Input schema for creating a receipt."""

    receipt_id: Optional[str] = Field(None, description="Receipt ID. If not provided, will be auto-generated.", examples=["REC-001"])
    file_name: str = Field(..., description="Original file name.", examples=["receipt.pdf"])
    url: str = Field(..., description="Link to the uploaded file.", examples=["https://sharepoint.com/receipt.pdf"])
    uploaded_by_user_id: str = Field(..., description="Who uploaded the receipt.", examples=["USER-00123"])
    uploaded_at: Optional[str] = Field(None, description="Upload timestamp.", examples=["2025-08-10T12:00:00Z"])


class CostCenterCreateInput(BaseModel):
    """Input schema for creating a cost center."""

    cost_center_code: str = Field(..., description="Unique cost center code.", examples=["CC-001"])
    cost_center_name: str = Field(..., description="Display name for the cost center.", examples=["Engineering"])
    is_active: Optional[bool] = Field(None, description="Whether the cost center is active.", examples=[True])


class ProjectCreateInput(BaseModel):
    """Input schema for creating a project."""

    project_code: str = Field(..., description="Unique project code.", examples=["PROJ-001"])
    project_name: str = Field(..., description="Display name for the project.", examples=["Project Alpha"])
    is_active: Optional[bool] = Field(None, description="Whether the project is active.", examples=[True])


class ReportExportCreateInput(BaseModel):
    """Input schema for creating a report export."""

    export_id: Optional[str] = Field(None, description="Export ID. If not provided, will be auto-generated.", examples=["EXP-001"])
    report_id: str = Field(..., description="Report id that was exported.", examples=["REP-001"])
    export_url: str = Field(..., description="URL for the exported artifact.", examples=["https://sharepoint.com/export.pdf"])
    exported_at: Optional[str] = Field(None, description="Export completion timestamp.", examples=["2025-08-10T12:00:00Z"])
    format: Optional[ReportExportFormatEnum] = Field(None, description="Export format.", examples=["PDF"])


# === UPDATE INPUT MODELS ===

class UserUpdateInput(BaseModel):
    """Input schema for updating a user."""

    email: Optional[str] = Field(None, description="User email address.", examples=["user@example.com"])


class TravelRequestUpdateInput(BaseModel):
    """Input schema for updating a travel request."""

    user_id: Optional[str] = Field(None, description="User ID of the requester.", examples=["USER-00123"])
    destinations: Optional[List[str]] = Field(None, description="List of destinations.", examples=[["Mexico City, MX"]])
    dates: Optional[Dict[str, str]] = Field(None, description="Travel dates with start and end.", examples=[{"start": "2025-08-10", "end": "2025-08-12"}])
    purpose: Optional[str] = Field(None, description="Purpose of the travel.", examples=["Vendor meetings"])
    cost_estimate: Optional[float] = Field(None, description="Estimated cost.", examples=[18000.0])
    approver_id: Optional[str] = Field(None, description="ID of the approver.", examples=["USER-CFO-01"])
    status: Optional[TravelRequestStatusEnum] = Field(None, description="Request status.", examples=["Submitted"])


class CorporateCardTransactionUpdateInput(BaseModel):
    """Input schema for updating a corporate card transaction."""

    user_id: Optional[str] = Field(None, description="User ID of the cardholder.", examples=["USER-00123"])
    post_date: Optional[str] = Field(None, description="Post date of the transaction.", examples=["2025-08-10"])
    amount: Optional[float] = Field(None, description="Transaction amount.", examples=[150.50])
    currency: Optional[str] = Field(None, description="Transaction currency code.", examples=["USD"])
    merchant: Optional[str] = Field(None, description="Merchant name.", examples=["Starbucks"])
    category: Optional[CorporateCardTransactionCategoryEnum] = Field(None, description="Spending category.", examples=["Meals"])
    card_last4: Optional[str] = Field(None, description="Last 4 digits of the corporate card.", examples=["1234"])
    report_id: Optional[str] = Field(None, description="Matched expense report id.", examples=["REP-001"])
    matched_report_id: Optional[str] = Field(None, description="Alias for report_id for backward compatibility.", examples=["REP-001"])
    is_personal: Optional[bool] = Field(None, description="Whether the transaction is marked personal.", examples=[False])
    has_receipt: Optional[bool] = Field(None, description="Indicates if a receipt is already attached.", examples=[True])
    comments: Optional[Union[str, List[str]]] = Field(None, description="Comments for reconciliation.", examples=["Business meal"])
    receipt_link: Optional[str] = Field(None, description="Link to receipt.", examples=["https://example.com/receipt.pdf"])
    status: Optional[CorporateCardTransactionStatusEnum] = Field(None, description="Transaction status.", examples=["Open"])


class ExpenseItemUpdateInput(BaseModel):
    """Input schema for updating an expense item."""

    user_id: Optional[str] = Field(None, description="User ID of the expense submitter.", examples=["USER-00123"])
    report_status: Optional[ExpenseItemReportStatusEnum] = Field(None, description="Status of the expense report.", examples=["open"])
    status: Optional[ExpenseItemStatusEnum] = Field(None, description="Expense item status.", examples=["open"])
    category: Optional[ExpenseItemCategoryEnum] = Field(None, description="Expense category.", examples=["Lodging"])
    merchant: Optional[str] = Field(None, description="Merchant name.", examples=["Restaurant ABC"])
    date: Optional[str] = Field(None, description="Expense date.", examples=["2025-08-10"])
    amount: Optional[float] = Field(None, description="Expense amount.", examples=[75.50])
    receipt_link: Optional[str] = Field(None, description="Link to receipt.", examples=["https://example.com/receipt.pdf"])


class CardTransactionDisputeUpdateInput(BaseModel):
    """Input schema for updating a card transaction dispute."""

    dispute_status: Optional[CorporateCardTransactionDisputeStatusEnum] = Field(None, description="Dispute workflow status.", examples=["opened"])
    dispute_reason: Optional[str] = Field(None, description="Program code for dispute reason.", examples=["CARD_NOT_PRESENT"])
    updated_at: Optional[str] = Field(None, description="Last update timestamp for dispute.", examples=["2025-08-10T12:00:00Z"])


class ExpenseReportUpdateInput(BaseModel):
    """Input schema for updating an expense report."""

    owner_user_id: Optional[str] = Field(None, description="Report owner user ID.", examples=["USER-00123"])
    title: Optional[str] = Field(None, description="Report title.", examples=["Q3 Travel Expenses"])
    status: Optional[ExpenseReportStatusEnum] = Field(None, description="Workflow status.", examples=["submitted"])
    created_at: Optional[str] = Field(None, description="Creation timestamp.", examples=["2025-08-10T12:00:00Z"])
    submitted_at: Optional[str] = Field(None, description="Submission timestamp.", examples=["2025-08-10T12:00:00Z"])


class ExpenseLineUpdateInput(BaseModel):
    """Input schema for updating an expense line."""

    report_id: Optional[str] = Field(None, description="Parent expense report id.", examples=["REP-001"])
    user_id: Optional[str] = Field(None, description="Owner user_id.", examples=["USER-00123"])
    type: Optional[ExpenseLineTypeEnum] = Field(None, description="Type: card/mileage/other.", examples=["card"])
    merchant: Optional[str] = Field(None, description="Merchant or description.", examples=["Restaurant ABC"])
    amount: Optional[float] = Field(None, description="Amount of the line.", examples=[75.50])
    currency: Optional[str] = Field(None, description="Currency code.", examples=["USD"])
    category: Optional[ExpenseLineCategoryEnum] = Field(None, description="Category.", examples=["Meals"])
    attendees: Optional[List[str]] = Field(None, description="List of attendee names/emails.", examples=[["john@example.com"]])
    receipt_id: Optional[str] = Field(None, description="Linked receipt id.", examples=["REC-001"])
    cost_center: Optional[str] = Field(None, description="Cost center code applied.", examples=["CC-001"])
    project_code: Optional[str] = Field(None, description="Project code applied.", examples=["PROJ-001"])
    allocation_percent: Optional[float] = Field(None, description="Allocation percent (0-100).", examples=[100.0])
    status: Optional[ExpenseLineStatusEnum] = Field(None, description="Line status.", examples=["submitted"])
    date: Optional[str] = Field(None, description="Transaction date.", examples=["2025-08-10"])


class ReceiptUpdateInput(BaseModel):
    """Input schema for updating a receipt."""

    file_name: Optional[str] = Field(None, description="Original file name.", examples=["receipt.pdf"])
    url: Optional[str] = Field(None, description="Link to the uploaded file.", examples=["https://sharepoint.com/receipt.pdf"])
    uploaded_by_user_id: Optional[str] = Field(None, description="Who uploaded the receipt.", examples=["USER-00123"])
    uploaded_at: Optional[str] = Field(None, description="Upload timestamp.", examples=["2025-08-10T12:00:00Z"])


class CostCenterUpdateInput(BaseModel):
    """Input schema for updating a cost center."""

    cost_center_name: Optional[str] = Field(None, description="Display name for the cost center.", examples=["Engineering"])
    is_active: Optional[bool] = Field(None, description="Whether the cost center is active.", examples=[True])


class ProjectUpdateInput(BaseModel):
    """Input schema for updating a project."""

    project_name: Optional[str] = Field(None, description="Display name for the project.", examples=["Project Alpha"])
    is_active: Optional[bool] = Field(None, description="Whether the project is active.", examples=[True])


class ReportExportUpdateInput(BaseModel):
    """Input schema for updating a report export."""

    report_id: Optional[str] = Field(None, description="Report id that was exported.", examples=["REP-001"])
    export_url: Optional[str] = Field(None, description="URL for the exported artifact.", examples=["https://sharepoint.com/export.pdf"])
    exported_at: Optional[str] = Field(None, description="Export completion timestamp.", examples=["2025-08-10T12:00:00Z"])
    format: Optional[ReportExportFormatEnum] = Field(None, description="Export format.", examples=["PDF"])


# === FILTER MODELS FOR UPDATE ===

class UserFilter(BaseModel):
    """Filter model for identifying a user."""

    user_id: str = Field(..., description="User ID.", examples=["USER-00123"])


class TravelRequestFilter(BaseModel):
    """Filter model for identifying a travel request."""

    request_id: Optional[str] = Field(None, description="Request ID.", examples=["REQ-001234"])
    user_id: Optional[str] = Field(None, description="User ID of the requester.", examples=["USER-00123"])


class CorporateCardTransactionFilter(BaseModel):
    """Filter model for identifying a corporate card transaction."""

    txn_id: str = Field(..., description="Transaction ID.", examples=["TXN-123"])


class ExpenseItemFilter(BaseModel):
    """Filter model for identifying an expense item."""

    id: str = Field(..., description="Expense item ID.", examples=["EXP-001"])


class CardTransactionDisputeFilter(BaseModel):
    """Filter model for identifying a card transaction dispute."""

    txn_id: str = Field(..., description="Transaction ID.", examples=["TXN-123"])


class ExpenseReportFilter(BaseModel):
    """Filter model for identifying an expense report."""

    report_id: str = Field(..., description="Report ID.", examples=["REP-001"])


class ExpenseLineFilter(BaseModel):
    """Filter model for identifying an expense line."""

    line_id: str = Field(..., description="Line ID.", examples=["LINE-001"])


class ReceiptFilter(BaseModel):
    """Filter model for identifying a receipt."""

    receipt_id: str = Field(..., description="Receipt ID.", examples=["REC-001"])


class CostCenterFilter(BaseModel):
    """Filter model for identifying a cost center."""

    cost_center_code: str = Field(..., description="Cost center code.", examples=["CC-001"])


class ProjectFilter(BaseModel):
    """Filter model for identifying a project."""

    project_code: str = Field(..., description="Project code.", examples=["PROJ-001"])


class ReportExportFilter(BaseModel):
    """Filter model for identifying a report export."""

    export_id: str = Field(..., description="Export ID.", examples=["EXP-001"])
