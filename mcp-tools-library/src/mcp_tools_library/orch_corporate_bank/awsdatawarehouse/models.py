"""Models for AWS Data Warehouse tools."""

from decimal import Decimal
from enum import Enum
from typing import Optional, ClassVar
from pydantic import BaseModel, Field


# Enums from database schema
class ReportingPeriod(str, Enum):
    """Reporting period values."""
    FY_2024 = "FY 2024"
    Q1_2025 = "Q1 2025"
    Q2_2025 = "Q2 2025"
    Q3_2025 = "Q3 2025"
    Q4_2025 = "Q4 2025"
    FY_2025 = "FY 2025"


class Product(str, Enum):
    """Product category values."""
    CASH_MANAGEMENT = "Cash Management"
    INTERNATIONAL_PAYMENTS = "International Payments & Cross-Border Services"
    DOMESTIC_PAYMENTS = "Domestic Payments"
    RECEIVABLES_MANAGEMENT = "Receivables Management"
    CAPITAL_MARKETS = "Capital Markets Products"
    CREDIT = "Credit"
    TRADE_FINANCE = "Trade Finance"
    TREASURY_LIQUIDITY = "Treasury & Liquidity Solutions"
    COMMERCIAL_CARD = "Commercial Card Programs"
    TOTAL = "Total"


class MetricType(str, Enum):
    """Performance metric type values."""
    TOTAL_REVENUE = "Total_Revenue"
    NET_INCOME = "Net_Income"
    NET_INTEREST_INCOME = "Net_Interest_Income"
    FEE_INCOME = "Fee_Income"
    TOTAL_EXPOSURE = "Total_Exposure"
    TOTAL_DEPOSITS = "Total_Deposits"
    CREDIT_UTILIZATION_RATE = "Credit_Utilization_Rate"
    PRODUCT_COUNT = "Product_Count"
    ROE = "ROE"
    RAROC = "RAROC"
    RISK_RATING = "Risk_Rating"
    COVENANT_COMPLIANCE_STATUS = "Covenant_Compliance_Status"


class MetricUnit(str, Enum):
    """Metric unit values."""
    USD = "USD"
    PERCENTAGE = "Percentage"
    COUNT = "Count"
    RATING = "Rating"
    BOOLEAN = "Boolean"


class FiscalPeriod(str, Enum):
    """Fiscal period type values."""
    ANNUAL = "Annual"
    Q1 = "Q1"
    Q2 = "Q2"
    Q3 = "Q3"
    Q4 = "Q4"


class FinancialLineItem(str, Enum):
    """Financial statement line item values."""
    REVENUE = "Revenue"
    EBITDA = "EBITDA"
    NET_INCOME = "Net_Income"
    TOTAL_REVENUE = "Total_Revenue"
    TOTAL_EBITDA = "Total_EBITDA"
    TOTAL_NET_INCOME = "Total_Net_Income"
    TOTAL_ASSETS = "Total_Assets"
    TOTAL_DEBT = "Total_Debt"


class FinancialUnit(str, Enum):
    """Financial value unit values."""
    USD_MILLIONS = "USD_Millions"
    USD_THOUSANDS = "USD_Thousands"
    RATIO = "Ratio"
    PERCENTAGE = "Percentage"


# Database models
class ClientPerformance(BaseModel):
    """Client performance metrics record model."""
    
    table_name: ClassVar[str] = "ClientPerformance"
    
    performance_id: str = Field(..., description="Unique identifier for the performance record")
    account_id: str = Field(..., description="Foreign key to Salesforce Accounts.account_id")
    legal_name: str = Field(..., description="Client legal name")
    reporting_period: ReportingPeriod = Field(..., description="Reporting period for the metric")
    product: Product = Field(..., description="Product category for the metric")
    metric: MetricType = Field(..., description="Name/type of the performance metric")
    metric_value: str = Field(..., description="Numeric or text value of the metric")
    metric_unit: Optional[MetricUnit] = Field(None, description="Unit of measurement")
    calculated_at: str = Field(..., description="Timestamp when metric was calculated")
    updated_at: str = Field(..., description="Timestamp of most recent update")
    
    def get_id(self) -> str:
        """Return the unique identifier for this performance record."""
        return self.performance_id


class ClientFinancials(BaseModel):
    """Client financial statements record model."""
    
    table_name: ClassVar[str] = "ClientFinancials"
    
    financial_id: str = Field(..., description="Unique identifier for the financial record")
    account_id: str = Field(..., description="Foreign key to Salesforce Accounts.account_id")
    legal_name: str = Field(..., description="Client legal name")
    fiscal_year: str = Field(..., description="Fiscal year for the financial data")
    fiscal_period: FiscalPeriod = Field(..., description="Reporting period type")
    line_item: FinancialLineItem = Field(..., description="Financial statement line item")
    value: str = Field(..., description="Numeric value for the line item")
    unit: FinancialUnit = Field(..., description="Unit of measurement")
    source_document: Optional[str] = Field(None, description="Source document reference")
    notes: Optional[str] = Field(None, description="Notes on changes or methodology")
    loaded_at: str = Field(..., description="Timestamp when data was loaded")
    updated_at: str = Field(..., description="Timestamp of most recent update")
    
    def get_id(self) -> str:
        """Return the unique identifier for this financial record."""
        return self.financial_id


__all__ = [
    "ReportingPeriod",
    "Product",
    "MetricType",
    "MetricUnit",
    "FiscalPeriod",
    "FinancialLineItem",
    "FinancialUnit",
    "ClientPerformance",
    "ClientFinancials",
]
