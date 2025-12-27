"""Tool implementation for getting customer account details from Core Banking."""

from typing import Any, Dict, Type

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase
from mcp_core.utils.schema_utils import get_schema_without_refs
from pydantic import BaseModel, ConfigDict, Field

from mcp_tools_library.sandbox_neobank_support.main.models import (
    CoreBankingAccess,
    CustomerAccount,
    Employee,
)


class GetCustomerAccountInput(BaseModel):
    """Input for get_customer_account tool."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True, validate_assignment=True)

    customer_id: str = Field(
        ...,
        description="Customer ID to retrieve account for",
        examples=["CUST001"],
    )
    employee_email: str = Field(
        ...,
        description="Email of the employee making the request (for audit logging)",
        examples=["john.smith@vdb.com"],
    )


class GetCustomerAccountOutput(BaseModel):
    """Output for get_customer_account tool."""

    model_config = ConfigDict(
        extra="forbid",
        populate_by_name=True,
        validate_assignment=True,
        use_enum_values=True,
    )

    customer_id: str = Field(
        ..., description="Customer ID", examples=["CUST001"]
    )
    account_number: str = Field(
        ..., description="Customer account number", examples=["4000123456789012"]
    )
    account_type: str = Field(
        ..., description="Type of account", examples=["checking"]
    )
    status: str = Field(
        ..., description="Current account status", examples=["active"]
    )
    balance: float = Field(
        ..., description="Current account balance", examples=[15432.50]
    )
    currency: str = Field(
        ..., description="Account currency", examples=["USD"]
    )
    opened_date: str = Field(
        ..., description="Date when account was opened", examples=["2023-01-15"]
    )


class GetCustomerAccountTool(Tool):
    """Tool implementation for getting customer account details."""

    @property
    def name(self) -> str:
        return "core_banking_api_get_customer_account"

    @property
    def description(self) -> str:
        return (
            "Retrieve customer account details from Core Banking system including balance, status, and account information. "
            "Returns account holder name, type (checking/savings), status (active/suspended/closed), current balance, and opening date. "
            "Requires valid employee credentials with Core Banking access. All queries are logged for compliance. "
            "Use this when a customer service agent needs to view account details to resolve customer inquiries."
        )

    @property
    def input_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(GetCustomerAccountInput)

    @property
    def output_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(GetCustomerAccountOutput)

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetCustomerAccountInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetCustomerAccountOutput

    async def run(
        self, db: InMemoryDatabase, request: GetCustomerAccountInput
    ) -> GetCustomerAccountOutput:
        """Get customer account details from Core Banking."""
        try:
            # Verify employee exists
            all_employees = db.get_all(Employee)
            employee = None
            for emp in all_employees:
                if emp.email == request.employee_email:
                    employee = emp
                    break

            if not employee:
                raise Tool.ExecutionError(f"Employee not found: {request.employee_email}")

            # Verify employee has Core Banking access
            all_access = db.get_all(CoreBankingAccess)
            employee_access = None
            for access in all_access:
                if access.employee_id == employee.id and access.is_active:
                    employee_access = access
                    break

            if not employee_access:
                raise Tool.ExecutionError(
                    f"No Core Banking access found for employee: {request.employee_email}"
                )

            # Get customer account from database
            all_customer_accounts = db.get_all(CustomerAccount)
            customer_account = None
            for account in all_customer_accounts:
                if account.id == request.customer_id:
                    customer_account = account
                    break

            if not customer_account:
                raise Tool.ExecutionError(
                    f"Customer account not found: {request.customer_id}"
                )

            # Return customer account details
            return GetCustomerAccountOutput(
                customer_id=customer_account.id,
                account_number=customer_account.account_number,
                account_type=customer_account.account_type,
                status=customer_account.status,
                balance=customer_account.balance,
                currency=customer_account.currency,
                opened_date=customer_account.opened_date,
            )

        except Tool.ExecutionError:
            raise
        except Exception as e:
            error_message = f"Failed to get customer account: {str(e)}"
            raise Tool.ExecutionError(error_message)
