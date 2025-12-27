"""
Data models for CoreBanking connector.

This module defines Pydantic models for credit facilities, facility transactions,
payment transactions, and client payment tariffs in the corporate banking system.
"""

from datetime import datetime
from enum import Enum
from typing import ClassVar, Optional
from pydantic import BaseModel, Field


# Enums for CreditFacilities
class FacilityType(str, Enum):
    """Type of credit facility."""
    REVOLVING_CREDIT_FACILITY = "Revolving Credit Facility"
    TERM_LOAN = "Term Loan"
    BRIDGE_LOAN = "Bridge Loan"
    LETTER_OF_CREDIT = "Letter of Credit"
    STANDBY_LC = "Standby LC"
    TRADE_FINANCE_FACILITY = "Trade Finance Facility"
    WORKING_CAPITAL_LINE = "Working Capital Line"
    ASSET_BASED_LENDING = "Asset-Based Lending"
    OTHER = "Other"


class FacilityStatus(str, Enum):
    """Current status of credit facility."""
    ACTIVE = "Active"
    EXPIRED = "Expired"
    RENEWAL_IN_PROGRESS = "Renewal In Progress"
    PAID_OFF = "Paid Off"
    DEFAULTED = "Defaulted"
    SUSPENDED = "Suspended"


class SecurityType(str, Enum):
    """Type of collateral or security."""
    SECURED = "Secured"
    UNSECURED = "Unsecured"
    CASH_SECURED = "Cash Secured"
    ASSET_BACKED = "Asset Backed"
    GUARANTEED = "Guaranteed"


# Enums for FacilityTransactions
class FacilityTransactionType(str, Enum):
    """Type of facility transaction."""
    DRAWDOWN = "Drawdown"
    REPAYMENT = "Repayment"
    INTEREST_PAYMENT = "Interest Payment"
    FEE_PAYMENT = "Fee Payment"
    COMMITMENT_REDUCTION = "Commitment Reduction"
    COMMITMENT_INCREASE = "Commitment Increase"


# Enums for PaymentTransactions
class PaymentTransactionType(str, Enum):
    """Direction of payment flow."""
    INCOMING = "incoming"
    OUTGOING = "outgoing"


class PaymentMethod(str, Enum):
    """Payment instrument used."""
    WIRE = "Wire"
    ACH = "ACH"
    SWIFT = "SWIFT"
    SEPA = "SEPA"
    OTHER = "Other"


class CounterpartyType(str, Enum):
    """Type of counterparty in payment transaction."""
    BUSINESS = "business"
    INDIVIDUAL = "individual"
    GOVERNMENT = "government"
    FINANCIAL_INSTITUTION = "financial_institution"


# Enums for ClientPaymentTariffs
class PaymentTypeForTariff(str, Enum):
    """Type of payment for tariff pricing."""
    INCOMING_WIRE_DOMESTIC = "incoming_wire_domestic"
    OUTGOING_WIRE_DOMESTIC = "outgoing_wire_domestic"
    INCOMING_ACH_DOMESTIC = "incoming_ach_domestic"
    OUTGOING_ACH_DOMESTIC = "outgoing_ach_domestic"
    INCOMING_WIRE_INTERNATIONAL = "incoming_wire_international"
    OUTGOING_WIRE_INTERNATIONAL = "outgoing_wire_international"


class TariffStatus(str, Enum):
    """Current status of tariff agreement."""
    ACTIVE = "Active"
    EXPIRED = "Expired"
    SUPERSEDED = "Superseded"
    PENDING = "Pending"


# Main data models
class CreditFacility(BaseModel):
    """
    Credit facility extended to corporate client.
    
    Used for facility management, exposure monitoring, maturity tracking,
    covenant compliance, and renewal workflows.
    """
    
    table_name: ClassVar[str] = "CreditFacilities"
    
    facility_id: str = Field(
        ...,
        description="Unique identifier for the credit facility in core banking system."
    )
    account_id: str = Field(
        ...,
        description="Foreign key to Salesforce Accounts.account_id - client this facility belongs to."
    )
    facility_type: FacilityType = Field(
        ...,
        description="Type of credit facility."
    )
    committed_amount: float = Field(
        ...,
        description="Total committed facility amount in facility currency."
    )
    outstanding_balance: float = Field(
        ...,
        description="Current outstanding/drawn amount in facility currency."
    )
    available_balance: Optional[float] = Field(
        None,
        description="Available undrawn amount (calculated: committed_amount - outstanding_balance)."
    )
    currency: str = Field(
        ...,
        description="Facility currency (ISO 4217 code, e.g., USD, EUR, GBP, CAD)."
    )
    origination_date: str = Field(
        ...,
        description="Date when facility was originally established (ISO-8601)."
    )
    maturity_date: str = Field(
        ...,
        description="Facility expiration/maturity date (ISO-8601)."
    )
    interest_rate: Optional[str] = Field(
        None,
        description="Current interest rate (e.g., 'SOFR + 250bps' or '5.25%')."
    )
    status: FacilityStatus = Field(
        ...,
        description="Current facility status."
    )
    renewal_flag: Optional[bool] = Field(
        None,
        description="Indicates if renewal process has been initiated."
    )
    covenant_flag: Optional[bool] = Field(
        None,
        description="Indicates if facility has financial covenants attached."
    )
    covenant_package: Optional[str] = Field(
        None,
        description="Details of covenant package attached to facility (e.g., debt/EBITDA ratios, coverage requirements)."
    )
    security_type: Optional[SecurityType] = Field(
        None,
        description="Type of collateral/security."
    )
    product_manager_employee_id: Optional[str] = Field(
        None,
        description="Product Manager responsible for this facility type (foreign key to Employees)."
    )
    created_at: str = Field(
        ...,
        description="Timestamp when facility was created in system (ISO-8601)."
    )
    updated_at: str = Field(
        ...,
        description="Timestamp of most recent update to facility record (ISO-8601, system-generated)."
    )
    
    def get_id(self) -> str:
        """Return unique identifier for this facility."""
        return self.facility_id


class FacilityTransaction(BaseModel):
    """
    Individual transaction on credit facility.
    
    Used for transaction history, audit trails, cash flow analysis,
    and client reporting.
    """
    
    table_name: ClassVar[str] = "FacilityTransactions"
    
    transaction_id: str = Field(
        ...,
        description="Unique identifier for the transaction."
    )
    facility_id: str = Field(
        ...,
        description="Foreign key to CreditFacilities - the facility this transaction belongs to."
    )
    account_id: str = Field(
        ...,
        description="Foreign key to Salesforce Accounts - client account."
    )
    transaction_date: str = Field(
        ...,
        description="Date when transaction occurred (ISO-8601)."
    )
    transaction_type: FacilityTransactionType = Field(
        ...,
        description="Type of transaction."
    )
    amount_transaction_currency: float = Field(
        ...,
        description="Transaction amount in facility currency."
    )
    currency: str = Field(
        ...,
        description="Transaction currency (ISO 4217 code)."
    )
    outstanding_balance_after: float = Field(
        ...,
        description="Outstanding facility balance after this transaction."
    )
    reference_number: Optional[str] = Field(
        None,
        description="Bank reference number or wire transfer reference."
    )
    description: Optional[str] = Field(
        None,
        description="Transaction description or memo."
    )
    processed_by: Optional[str] = Field(
        None,
        description="Employee or system that processed the transaction."
    )
    created_at: str = Field(
        ...,
        description="Timestamp when transaction was recorded in system (ISO-8601, system-generated)."
    )
    
    def get_id(self) -> str:
        """Return unique identifier for this transaction."""
        return self.transaction_id


class PaymentTransaction(BaseModel):
    """
    Individual payment transaction for corporate client.
    
    Used for payment analytics, volume tracking, transaction reporting,
    and EDD compliance monitoring.
    """
    
    table_name: ClassVar[str] = "PaymentTransactions"
    
    transaction_id: str = Field(
        ...,
        description="Unique identifier for the payment transaction."
    )
    account_id: str = Field(
        ...,
        description="Foreign key to Salesforce Accounts - client account initiating or receiving payment."
    )
    transaction_date: str = Field(
        ...,
        description="Date when payment was processed (ISO-8601)."
    )
    transaction_type: PaymentTransactionType = Field(
        ...,
        description="Direction of payment flow."
    )
    payment_method: PaymentMethod = Field(
        ...,
        description="Payment instrument used."
    )
    counterparty_type: CounterpartyType = Field(
        ...,
        description="Type of counterparty receiving/sending payment."
    )
    counterparty_country: Optional[str] = Field(
        None,
        description="Counterparty country (ISO 3166-1 alpha-2 code). Used for EDD jurisdiction screening."
    )
    amount_transaction_currency: float = Field(
        ...,
        description="Payment amount in transaction currency."
    )
    currency: str = Field(
        ...,
        description="Payment currency (ISO 4217 code, e.g., USD, EUR, GBP, CNY)."
    )
    amount_usd: float = Field(
        ...,
        description="Payment amount converted to USD at the date of transaction for reporting consistency."
    )
    reference_number: Optional[str] = Field(
        None,
        description="Bank reference number or payment reference."
    )
    created_at: str = Field(
        ...,
        description="Timestamp when payment transaction was recorded in system (ISO-8601, system-generated)."
    )
    
    def get_id(self) -> str:
        """Return unique identifier for this payment transaction."""
        return self.transaction_id


class ClientPaymentTariff(BaseModel):
    """
    Negotiated payment tariff agreement for corporate client.
    
    Stores individual pricing arrangements by payment type.
    Used for pricing benchmarking, fee income calculation, and tariff analysis.
    """
    
    table_name: ClassVar[str] = "ClientPaymentTariffs"
    
    tariff_id: str = Field(
        ...,
        description="Unique identifier for the tariff agreement record."
    )
    account_id: str = Field(
        ...,
        description="Foreign key to Salesforce Accounts - client this tariff applies to."
    )
    payment_type: PaymentTypeForTariff = Field(
        ...,
        description="Type of payment this tariff applies to."
    )
    tariff_pct: Optional[float] = Field(
        None,
        description="Percentage component of tariff (e.g., 0.05 for 0.05% of transaction amount)."
    )
    tariff_fixed_usd: Optional[float] = Field(
        None,
        description="Fixed fee component in USD per transaction."
    )
    effective_date: str = Field(
        ...,
        description="Date when this tariff became effective (ISO-8601)."
    )
    expiry_date: Optional[str] = Field(
        None,
        description="Date when this tariff expires (ISO-8601); null if no expiry."
    )
    status: TariffStatus = Field(
        ...,
        description="Current status of tariff agreement."
    )
    approved_by_employee_id: Optional[str] = Field(
        None,
        description="Product Manager who approved this individual tariff (foreign key to Employees)."
    )
    notes: Optional[str] = Field(
        None,
        description="Additional notes on tariff agreement (e.g., 'Volume discount applied', 'Strategic relationship pricing')."
    )
    created_at: str = Field(
        ...,
        description="Timestamp when tariff record was created (ISO-8601, system-generated)."
    )
    updated_at: str = Field(
        ...,
        description="Timestamp of most recent update to tariff record (ISO-8601, system-generated)."
    )
    
    def get_id(self) -> str:
        """Return unique identifier for this tariff."""
        return self.tariff_id
