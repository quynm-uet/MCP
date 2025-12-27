from typing import Optional, Type

from pydantic import BaseModel, ConfigDict, Field
from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

from ..models import Account, Contact


class ContactInfo(BaseModel):
    """Basic contact information for store management."""

    model_config = ConfigDict(extra="forbid")

    name: str = Field(
        ...,
        description="Full name of the contact.",
        examples=["Jane Doe"],
    )
    email: str = Field(
        ...,
        description="Email address.",
        examples=["jane.doe@company.com"],
    )
    phone: Optional[str] = Field(
        None,
        description="Contact phone number.",
        examples=["+1-555-123-4567"],
    )
    employee_id: str = Field(
        ...,
        description="Employee ID.",
        examples=["EMP-00012345"],
    )


class GetStoreContactsInput(BaseModel):
    """Input model for retrieving store contacts."""

    model_config = ConfigDict(extra="forbid")

    store_number: str = Field(
        ...,
        description="Store number.",
        examples=["STR-00001234"],
    )


class GetStoreContactsOutput(BaseModel):
    """Output model containing store management contacts."""

    model_config = ConfigDict(extra="forbid")

    store_manager: Optional[ContactInfo] = Field(
        None,
        description="Store manager contact.",
    )
    district_manager: Optional[ContactInfo] = Field(
        None,
        description="District manager contact.",
    )
    regional_director: Optional[ContactInfo] = Field(
        None,
        description="Regional director contact.",
    )


class GetStoreContactsTool(Tool):
    """Retrieve key management contacts for a store."""

    @property
    def name(self) -> str:
        return "get_store_contacts"

    @property
    def description(self) -> str:
        return (
            "Retrieves contact information for store management including store manager, district manager, and regional director."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetStoreContactsInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetStoreContactsOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: GetStoreContactsInput,
    ) -> GetStoreContactsOutput:

        account = next(
            (
                a for a in db.get_all(Account)
                if a.account_number == request.store_number
            ),
            None,
        )

        if not account:
            raise Tool.ExecutionError("Store not found.")

        contacts = db.get_all(Contact)

        def resolve(employee_id: Optional[str]) -> Optional[ContactInfo]:
            if not employee_id:
                return None

            contact = next(
                (c for c in contacts if c.employee_id == employee_id),
                None,
            )
            if not contact:
                return None

            return ContactInfo(
                name=f"{contact.first_name} {contact.last_name}",
                email=contact.email,
                phone=None,
                employee_id=contact.employee_id,
            )

        return GetStoreContactsOutput(
            store_manager=resolve(account.store_manager_id),
            district_manager=resolve(account.district_manager_id),
            regional_director=None,
        )
