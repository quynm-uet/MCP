import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.sandbox_food_store.tools.send_notification import (
    SendNotificationTool,
    SendNotificationInput,
)


@pytest.fixture
def db_with_data():
    base_dir = pathlib.Path(__file__).resolve().parents[2]

    data_dir = (
        base_dir
        / "src"
        / "mcp_tools_library"
        / "sandbox_food_store"
        / "initial_data"
    )

    return InMemoryDatabase(
        data_dir=None,
        additional_sources={
            "sandbox_food_store": (
                str(data_dir),
                "mcp_tools_library.sandbox_food_store.models",
            )
        },
    )


@pytest.mark.anyio
async def test_send_notification_success(db_with_data):
    tool = SendNotificationTool()

    result = await tool.run_with_validation(
        db_with_data,
        SendNotificationInput(
            recipient_id="EMP-00012345",
            channel="email",
            template="case_update",
            parameters={"case_number": "00012345"},
        ),
    )

    assert result["notification_sent"] is True
    assert result["notification_id"].startswith("NTF-")
