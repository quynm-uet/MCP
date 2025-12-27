from typing import List, Optional, Type, Literal

from pydantic import BaseModel, Field
from mcp_core import Tool, InMemoryDatabase

from ..models import CSMConsumer, CustomerContact


class FindUserInput(BaseModel):
    sys_id: Optional[str] = Field(
        None,
        description="Exact sys_id of the user to look up.",
        examples=["abc123def4567890abc123def4567890"],
    )
    email: Optional[str] = Field(
        None,
        description="Email address to search for. Case-insensitive exact match.",
        examples=["john.doe@example.com"],
    )
    name_contains: Optional[str] = Field(
        None,
        description="Substring to search for in user's full name (first name + last name). Case-insensitive.",
        examples=["john"],
    )
    role_filter: Optional[Literal["consumer", "contact", "any"]] = Field(
        "any",
        description="Restricts search to consumers, contacts, or both.",
        examples=["consumer"],
    )


class FindUserOutput(BaseModel):
    users: List[dict] = Field(
        ...,
        description="List of matched users from ServiceNow consumer and contact tables.",
    )


class FindUserTool(Tool):
    @property
    def name(self) -> str:
        return "find_user"

    @property
    def description(self) -> str:
        return "Find ServiceNow consumers and contacts by sys_id, email, or partial name."

    @property
    def request_model(self) -> Type[BaseModel]:
        return FindUserInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return FindUserOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: FindUserInput,
    ) -> FindUserOutput:
        users: list[dict] = []

        role_filter = request.role_filter or "any"

        def include_consumers() -> bool:
            return role_filter in ("consumer", "any")

        def include_contacts() -> bool:
            return role_filter in ("contact", "any")

        if request.sys_id:
            if include_consumers():
                consumer = db.get_by_id(CSMConsumer, request.sys_id)
                if consumer:
                    users.append(
                        {
                            "kind": "consumer",
                            "table": "csm_consumer",
                            "sys_id": consumer.sys_id,
                            "name": f"{consumer.first_name} {consumer.last_name}",
                            "email": consumer.email,
                        }
                    )

            if include_contacts():
                contact = db.get_by_id(CustomerContact, request.sys_id)
                if contact:
                    users.append(
                        {
                            "kind": "contact",
                            "table": "customer_contact",
                            "sys_id": contact.sys_id,
                            "name": f"{contact.first_name} {contact.last_name}",
                            "email": contact.email,
                            "account": contact.account,
                            "account_name": contact.account_name,
                        }
                    )

            return FindUserOutput(users=users)

        if request.email:
            email = request.email.lower()

            if include_consumers():
                for consumer in db.get_all(CSMConsumer):
                    if consumer.email.lower() == email:
                        users.append(
                            {
                                "kind": "consumer",
                                "table": "csm_consumer",
                                "sys_id": consumer.sys_id,
                                "name": f"{consumer.first_name} {consumer.last_name}",
                                "email": consumer.email,
                            }
                        )

            if include_contacts():
                for contact in db.get_all(CustomerContact):
                    if contact.email.lower() == email:
                        users.append(
                            {
                                "kind": "contact",
                                "table": "customer_contact",
                                "sys_id": contact.sys_id,
                                "name": f"{contact.first_name} {contact.last_name}",
                                "email": contact.email,
                                "account": contact.account,
                                "account_name": contact.account_name,
                            }
                        )

            return FindUserOutput(users=users)

        if request.name_contains:
            needle = request.name_contains.lower()

            if include_consumers():
                for consumer in db.get_all(CSMConsumer):
                    full_name = f"{consumer.first_name} {consumer.last_name}".lower()
                    if needle in full_name:
                        users.append(
                            {
                                "kind": "consumer",
                                "table": "csm_consumer",
                                "sys_id": consumer.sys_id,
                                "name": f"{consumer.first_name} {consumer.last_name}",
                                "email": consumer.email,
                            }
                        )

            if include_contacts():
                for contact in db.get_all(CustomerContact):
                    full_name = f"{contact.first_name} {contact.last_name}".lower()
                    if needle in full_name:
                        users.append(
                            {
                                "kind": "contact",
                                "table": "customer_contact",
                                "sys_id": contact.sys_id,
                                "name": f"{contact.first_name} {contact.last_name}",
                                "email": contact.email,
                                "account": contact.account,
                                "account_name": contact.account_name,
                            }
                        )

        return FindUserOutput(users=users)
