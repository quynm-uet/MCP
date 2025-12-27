import logging
import random
from datetime import datetime
from typing import Literal

from pydantic import BaseModel

logger = logging.getLogger(__name__)


class NotificationResponse(BaseModel):
    message_id: str
    sent: str
    delivery_status: str
    read_receipt: bool


class ExchangeHandler:
    def generate_message_id(self) -> str:
        return f"NTF-{random.randint(10000, 99999)}"

    def send_notification(
        self,
        recipients: list[str],
        subject: str,
        body: str,
        attachment: str | None = None,
        type: Literal["email", "sms", "push"] = "email",
    ) -> NotificationResponse:
        for r in recipients:
            logger.info(f"Sending notification to {r} with subject '{subject}' and attachment '{attachment}'.")

        return NotificationResponse(
            message_id=self.generate_message_id(),
            sent=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            delivery_status="delivered",
            read_receipt=True,
        )
