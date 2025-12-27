import hashlib
from typing import Dict, Type

from pydantic import BaseModel, ConfigDict, Field
from mcp_core import Tool, InMemoryDatabase
from ..models import Employee


class SendNotificationInput(BaseModel):
    """Input model for sending notifications."""

    model_config = ConfigDict(extra="forbid")

    recipient_id: str = Field(
        ...,
        description="Recipient employee ID.",
        examples=["EMP-00012345"],
    )

    channel: str = Field(
        ...,
        description="Notification channel.",
        examples=[
            "email",
            "sms",
            "push",
        ],
    )

    template: str = Field(
        ...,
        description="Notification template identifier.",
        examples=[
            "case_update",
            "vendor_dispatched",
            "approval_required",
            "sla_warning",
            "case_resolved",
        ],
    )

    parameters: Dict[str, str] = Field(
        ...,
        description="Template parameters used for rendering the notification.",
        examples=[
            {
                "case_number": "00012345",
                "status": "In Progress",
            }
        ],
    )


class SendNotificationOutput(BaseModel):
    """Output model for notification sending."""

    model_config = ConfigDict(extra="forbid")

    notification_sent: bool = Field(
        ...,
        description="Indicates whether the notification was sent successfully.",
        examples=[True],
    )

    notification_id: str = Field(
        ...,
        description="Generated notification reference ID.",
        examples=["NTF-a1b2c3d4"],
    )


class SendNotificationTool(Tool):
    """Send notification via internal messaging service."""

    @property
    def name(self) -> str:
        return "send_notification"

    @property
    def description(self) -> str:
        return "Sends a notification via specified channel (email, SMS, or push) using predefined templates with dynamic parameters."

    @property
    def request_model(self) -> Type[BaseModel]:
        return SendNotificationInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return SendNotificationOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: SendNotificationInput,
    ) -> SendNotificationOutput:
        # Validate recipient exists
        recipient = db.get_by_id(Employee, request.recipient_id)
        if recipient is None:
            raise Tool.ExecutionError(
                f"Recipient not found: recipient_id='{request.recipient_id}'"
            )

        # Validate channel
        valid_channels = {"email", "sms", "push"}
        if request.channel not in valid_channels:
            raise Tool.ExecutionError(
                f"Invalid channel or template: channel='{request.channel}'"
            )

        # Validate template
        valid_templates = {
            "case_update",
            "vendor_dispatched",
            "approval_required",
            "sla_warning",
            "case_resolved",
        }
        if request.template not in valid_templates:
            raise Tool.ExecutionError(
                f"Invalid channel or template: template='{request.template}'"
            )

        notification_id = self._generate_notification_id(request)

        return SendNotificationOutput(
            notification_sent=True,
            notification_id=notification_id,
        )

    def _generate_notification_id(self, request: SendNotificationInput) -> str:
        raw = f"{request.recipient_id}:{request.channel}:{request.template}:{sorted(request.parameters.items())}"
        digest = hashlib.sha256(raw.encode()).hexdigest()[:8]
        return f"NTF-{digest.upper()}"
