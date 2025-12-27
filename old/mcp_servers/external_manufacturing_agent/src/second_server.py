import logging

from mcp.server.fastmcp import FastMCP

from src.common.utils import handle_exceptions
from src.database import database
from src.handlers.exchange import ExchangeHandler, NotificationResponse
from src.handlers.finance import FinancePaymentResult, FinancePaymentsHandler
from src.handlers.internal import (
    InternalLogisticsDisruptionHandler,
    InternalLogisticsDisruptionResult,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

mcp = FastMCP("External Manufacturing Intelligence MCP - Part 2", stateless_http=True, json_response=True)

exchange_handler = ExchangeHandler()
finance_payments_handler = FinancePaymentsHandler(database)
internal_logistics_disruption_handler = InternalLogisticsDisruptionHandler(database)


@mcp.tool()
@handle_exceptions
async def post_send_notification(
    recipients: list[str],
    subject: str,
    body: str,
    attachment: str | None = None,
    type: str = "email",
) -> NotificationResponse:
    """
    Endpoint to send a notification.

    Args:
        recipients (list[str]): list of recipients
        subject (str): subject of the notification
        body (str): body of the notification
        attachment (str): attachment of the notification
        type (str): type of notification

    Returns:
        Notification response information.
    """
    return exchange_handler.send_notification(
        recipients,
        subject,
        attachment,
        body,
        type,
    )


@mcp.tool()
@handle_exceptions
def analyze_internal_logistics_disruption(
    region: str | None = None,
    shipping_mode: str | None = None,
    product_ids: list[str] | None = [],
    urgency_level: str | None = None,
) -> InternalLogisticsDisruptionResult:
    """
    Analyze internal logistics disruption.
    Args:
        region (Optional[str]): region name
        shipping_mode (Optional[str]): shipping mode
        product_ids (Optional[List[str]]): list of product IDs
        urgency_level (Optional[str]): urgency level
    """
    return internal_logistics_disruption_handler.analyze_logistics_disruption(
        region=region,
        shipping_mode=shipping_mode,
        product_ids=product_ids,
        urgency_level=urgency_level,
    )


@mcp.tool()
@handle_exceptions
def query_finance_payment(
    order_id: str,
    customer_id: str | None = None,
) -> FinancePaymentResult:
    return finance_payments_handler.query_finance_payment(
        order_id=order_id,
        customer_id=customer_id,
    )
