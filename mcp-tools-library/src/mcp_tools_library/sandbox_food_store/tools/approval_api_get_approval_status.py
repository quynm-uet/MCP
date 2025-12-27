from typing import Type

from pydantic import BaseModel, Field, ConfigDict

from mcp_core import InMemoryDatabase, Tool
from ..models import ApprovalRequest


class GetApprovalStatusInput(BaseModel):
    """Input model for retrieving approval request status."""

    model_config = ConfigDict(extra="forbid")

    approval_id: str = Field(
        ...,
        description=(
            "Unique identifier of the approval request whose current status is being retrieved."
        ),
        examples=["APR-00012345"],
    )


class GetApprovalStatusOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    approval_data: dict = Field(
        ...,
        description=(
            "Approval record with id, request_type, requester_employee_id, approver_employee_id, "
            "case_id, amount, status, created_date, decision_date."
        ),
    )


class GetApprovalStatusTool(Tool):
    @property
    def name(self) -> str:
        return "approval_api_get_approval_status"

    @property
    def description(self) -> str:
        return (
            "Retrieves the current status of an approval request including approver response "
            "and decision timestamp."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetApprovalStatusInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetApprovalStatusOutput

    async def run(
        self, db: InMemoryDatabase, request: GetApprovalStatusInput
    ) -> GetApprovalStatusOutput:
        approval_request = db.get_by_id(ApprovalRequest, request.approval_id)

        if approval_request is None:
            raise Tool.ExecutionError("Approval request not found.")

        data = approval_request.model_dump(mode="json")

        approval_data = {
            "id": data.get("id"),
            "request_type": data.get("request_type"),
            "requester_employee_id": data.get("requester_employee_id"),
            "approver_employee_id": data.get("approver_employee_id"),
            "case_id": data.get("case_id"),
            "amount": data.get("amount"),
            "status": data.get("status"),
            "created_date": data.get("created_date"),
            "decision_date": data.get("decision_date"),
        }

        return GetApprovalStatusOutput(approval_data=approval_data)
