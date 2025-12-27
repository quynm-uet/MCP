from datetime import datetime
from typing import Optional, Type

from pydantic import BaseModel, Field, ConfigDict
from mcp_core import Tool, InMemoryDatabase

from ..models import (
    CustomerServiceCase,
    CaseState,
    CaseCategory,
    Priority,
    Impact,
    Urgency,
)


RESOLVED_AT = datetime.fromisoformat("2025-10-01T13:00:15+00:00")
CLOSED_AT = datetime.fromisoformat("2025-10-01T13:00:20+00:00")


def calculate_priority(impact: Impact, urgency: Urgency) -> Priority:
    matrix = {
        (Impact.HIGH, Urgency.HIGH): Priority.CRITICAL,
        (Impact.HIGH, Urgency.MEDIUM): Priority.HIGH,
        (Impact.HIGH, Urgency.LOW): Priority.MODERATE,
        (Impact.MEDIUM, Urgency.HIGH): Priority.HIGH,
        (Impact.MEDIUM, Urgency.MEDIUM): Priority.MODERATE,
        (Impact.MEDIUM, Urgency.LOW): Priority.LOW,
        (Impact.LOW, Urgency.HIGH): Priority.MODERATE,
        (Impact.LOW, Urgency.MEDIUM): Priority.LOW,
        (Impact.LOW, Urgency.LOW): Priority.LOW,
    }
    return matrix[(impact, urgency)]


class UpdateCaseInput(BaseModel):
    model_config = ConfigDict(extra="allow")
    
    number: Optional[str] = Field(
        None,
        description="Case number to update. Either number or sys_id must be provided.",
        examples=["CS0000001"],
    )
    sys_id: Optional[str] = Field(
        None,
        description="Internal ServiceNow sys_id of the case. Either sys_id or number must be provided.",
        examples=["a1b2c3d4e5f67890abcdef1234567890"],
    )

    state: Optional[CaseState] = Field(
        None,
        description="New case state.",
        examples=[CaseState.RESOLVED],
    )
    category: Optional[CaseCategory] = Field(
        None,
        description="Updated case category.",
        examples=[CaseCategory.ISSUE],
    )

    priority: Optional[Priority] = Field(
        None,
        description="Explicit case priority. If provided, priority will NOT be recalculated.",
        examples=[Priority.HIGH],
    )
    impact: Optional[Impact] = Field(
        None,
        description="Business impact level of the issue.",
        examples=[Impact.HIGH],
    )
    urgency: Optional[Urgency] = Field(
        None,
        description="Urgency level of the issue.",
        examples=[Urgency.MEDIUM],
    )

    assignment_group: Optional[str] = Field(
        None,
        description="Assignment group ID responsible for the case.",
        examples=["NETOPS-GROUP-01"],
    )
    assigned_to: Optional[str] = Field(
        None,
        description="Agent ID the case is assigned to.",
        examples=["AGENT-00042"],
    )

    close_notes: Optional[str] = Field(
        None,
        description="Resolution or closure notes. Required when resolving or closing a case.",
        examples=["VPN configuration corrected and verified with customer"],
    )
    close_code: Optional[str] = Field(
        None,
        description="Optional free-form resolution code.",
        examples=["CONFIG_FIX"],
    )

    comment: Optional[str] = Field(
        None,
        description="Public comment appended to the case comments journal.",
        examples=["Customer confirmed the fix works"],
    )
    work_note: Optional[str] = Field(
        None,
        description="Internal work note appended to the case work notes journal.",
        examples=["Restarted VPN gateway on node eu-central-1"],
    )


class UpdateCaseOutput(BaseModel):
    case: dict = Field(
        ...,
        description="Full updated case record including all standard and custom fields.",
    )


class UpdateCaseTool(Tool):
    @property
    def name(self) -> str:
        return "update_case"

    @property
    def description(self) -> str:
        return "Update an existing ServiceNow Customer Service Management case."

    @property
    def request_model(self) -> Type[BaseModel]:
        return UpdateCaseInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return UpdateCaseOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: UpdateCaseInput,
    ) -> UpdateCaseOutput:
        case: CustomerServiceCase | None = None

        if request.sys_id:
            case = db.get_by_id(CustomerServiceCase, request.sys_id)
        elif request.number:
            case = next(
                (c for c in db.get_all(CustomerServiceCase) if c.number == request.number),
                None,
            )

        if case is None:
            raise Tool.ExecutionError("case_not_found")

        if request.state in (CaseState.RESOLVED, CaseState.CLOSED):
            if not request.close_notes:
                raise Tool.ExecutionError("missing_close_notes")

        updated = case.model_copy(deep=True)

        for field_name in (
            "state",
            "category",
            "assignment_group",
            "assigned_to",
            "close_notes",
            "close_code",
        ):
            value = getattr(request, field_name)
            if value is not None:
                setattr(updated, field_name, value)

        if request.priority is not None:
            updated.priority = request.priority
        else:
            impact = request.impact if request.impact is not None else updated.impact
            urgency = request.urgency if request.urgency is not None else updated.urgency
            if impact is not None and urgency is not None:
                updated.priority = calculate_priority(impact, urgency)

        if request.impact is not None:
            updated.impact = request.impact
        if request.urgency is not None:
            updated.urgency = request.urgency

        if request.state == CaseState.RESOLVED:
            updated.resolved_at = RESOLVED_AT
        elif request.state == CaseState.CLOSED:
            updated.closed_at = CLOSED_AT

        if request.comment:
            updated.comments.append(request.comment)
        if request.work_note:
            updated.work_notes.append(request.work_note)

        # Update custom fields (u_*) from request if provided
        request_dict = request.model_dump(exclude_unset=True)
        for key, value in request_dict.items():
            if key.startswith("u_") and value is not None:
                setattr(updated, key, value)

        db.update(updated)

        return UpdateCaseOutput(
            case=updated.model_dump(mode="json")
        )
