from datetime import datetime
from typing import List, Optional, Type

from pydantic import BaseModel, Field
from mcp_core import Tool, InMemoryDatabase

from ..models import CustomerServiceCase, CaseState


class GetCasesInput(BaseModel):
    number: Optional[str] = Field(
        None,
        description="Exact case number to fetch a single case.",
        examples=["CS0000001"],
    )
    sys_id: Optional[str] = Field(
        None,
        description="Exact sys_id to fetch a single case.",
        examples=["a1b2c3d4e5f67890abcdef1234567890"],
    )

    consumer: Optional[str] = Field(
        None,
        description="Filter cases by consumer sys_id.",
        examples=["consumer-0001"],
    )
    account: Optional[str] = Field(
        None,
        description="Filter cases by account ID.",
        examples=["ACME-CORP"],
    )
    contact: Optional[str] = Field(
        None,
        description="Filter cases by contact sys_id.",
        examples=["contact-0003"],
    )

    state: Optional[List[CaseState]] = Field(
        None,
        description="Include only cases in these states.",
        examples=[[CaseState.NEW, CaseState.OPEN]],
    )
    exclude_state: Optional[List[CaseState]] = Field(
        None,
        description="Exclude cases in these states.",
        examples=[[CaseState.CLOSED]],
    )

    opened_at_from: Optional[str] = Field(
        None,
        description="Filter cases opened at or after this timestamp (ISO-8601).",
        examples=["2025-10-01T00:00:00Z"],
    )
    opened_at_to: Optional[str] = Field(
        None,
        description="Filter cases opened at or before this timestamp (ISO-8601).",
        examples=["2025-10-02T00:00:00Z"],
    )

    limit: Optional[int] = Field(
        100,
        description="Maximum number of cases to return.",
        examples=[50],
    )


class GetCasesOutput(BaseModel):
    cases: List[dict] = Field(
        ...,
        description="List of matching customer service cases.",
    )


class GetCasesTool(Tool):
    @property
    def name(self) -> str:
        return "get_cases"

    @property
    def description(self) -> str:
        return "Retrieve ServiceNow Customer Service Management cases by ID or search filters."

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetCasesInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetCasesOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: GetCasesInput,
    ) -> GetCasesOutput:
        cases = db.get_all(CustomerServiceCase)

        if request.sys_id:
            case = db.get_by_id(CustomerServiceCase, request.sys_id)
            return GetCasesOutput(
                cases=[case.model_dump(mode="json")] if case else []
            )

        if request.number:
            case = next((c for c in cases if c.number == request.number), None)
            return GetCasesOutput(
                cases=[case.model_dump(mode="json")] if case else []
            )

        results: List[CustomerServiceCase] = []

        for case in cases:
            if request.consumer is not None and case.consumer != request.consumer:
                continue
            if request.account is not None and case.account != request.account:
                continue
            if request.contact is not None and case.contact != request.contact:
                continue

            if request.state is not None and case.state not in request.state:
                continue
            if request.exclude_state is not None and case.state in request.exclude_state:
                continue

            if request.opened_at_from is not None:
                opened_from = datetime.fromisoformat(
                    request.opened_at_from.replace("Z", "+00:00")
                )
                if case.opened_at < opened_from:
                    continue

            if request.opened_at_to is not None:
                opened_to = datetime.fromisoformat(
                    request.opened_at_to.replace("Z", "+00:00")
                )
                if case.opened_at > opened_to:
                    continue

            results.append(case)

        results.sort(key=lambda c: c.opened_at, reverse=True)

        limit = request.limit or 100
        results = results[:limit]

        return GetCasesOutput(
            cases=[c.model_dump(mode="json") for c in results]
        )
