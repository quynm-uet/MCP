import pytest

from mcp_tools_library.sandbox_food_store.tools.get_sla_target import (
    GetSlaTargetTool,
    GetSlaTargetInput,
)
from mcp_tools_library.sandbox_food_store.models import CasePriority, StoreTier


@pytest.mark.anyio
async def test_get_sla_target_flagship_critical():
    tool = GetSlaTargetTool()

    result = await tool.run_with_validation(
        None,
        GetSlaTargetInput(
            priority=CasePriority.CRITICAL,
            store_tier=StoreTier.FLAGSHIP,
        ),
    )

    assert result["sla_hours"] == 2
    assert result["escalation_threshold_hours"] == 1
