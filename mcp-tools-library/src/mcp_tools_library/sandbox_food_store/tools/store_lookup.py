from typing import Type

from pydantic import BaseModel, Field, ConfigDict
from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

from ..models import Account


class StoreLookupInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    store_number: str = Field(
        ...,
        description="Store number.",
        examples=["STR-00001234"],
    )


class StoreLookupOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    store_data: Account = Field(
        ...,
        description="Salesforce Account record representing the store."
    )


class StoreLookupTool(Tool):

    @property
    def name(self) -> str:
        return "store_lookup"

    @property
    def description(self) -> str:
        return "Retrieves complete store information including tier, region, ownership model, management contacts, and assigned vendors."

    @property
    def request_model(self) -> Type[BaseModel]:
        return StoreLookupInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return StoreLookupOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: StoreLookupInput,
    ) -> StoreLookupOutput:

        accounts = db.get_all(Account)

        account = next(
            (a for a in accounts if a.account_number == request.store_number),
            None,
        )

        if account is None:
            raise Tool.ExecutionError(
                f"Store '{request.store_number}' not found."
            )

        return StoreLookupOutput(store_data=account)
