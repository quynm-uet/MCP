import pathlib
import pytest
from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.external_booking.crm_api.tools.get_customer_preferences import (
    CrmApiGetCustomerPreferencesTool,
)


@pytest.fixture
def tool():
    return CrmApiGetCustomerPreferencesTool()


@pytest.fixture
def db():
    """Load CRM API mock customer profile data."""
    base_dir = pathlib.Path(__file__).parents[3]
    data_dir = (
        base_dir
        / "src"
        / "mcp_tools_library"
        / "external_booking"
        / "crm_api"
        / "initial_data"
    )

    return InMemoryDatabase(
        additional_sources={
            "crm_api": (
                str(data_dir),
                "mcp_tools_library.external_booking.crm_api.models",
            )
        }
    )


@pytest.mark.anyio
async def test_get_customer_preferences_success(tool, db):
    request = {"customer_id": "CUS-00000001"}

    result = await tool.run_with_validation(db, request)

    assert isinstance(result, dict)
    assert "preferences" in result
    assert "special_notes" in result

    assert result["preferences"] == ["high floor", "late checkout"]
    assert result["special_notes"] == ["requested quiet rooms in past stays"]


@pytest.mark.anyio
async def test_get_customer_preferences_no_notes(tool, db):
    """Customer exists but has empty arrays (CUS-00000004)."""
    request = {"customer_id": "CUS-00000004"}

    result = await tool.run_with_validation(db, request)

    assert isinstance(result, dict)
    assert result["preferences"] == []
    assert result["special_notes"] == []


@pytest.mark.anyio
async def test_get_customer_preferences_not_found(tool, db):
    with pytest.raises(tool.ExecutionError, match="Customer not found"):
        await tool.run_with_validation(db, {"customer_id": "CUS-XXXXXXXX"})


@pytest.mark.anyio
async def test_get_customer_preferences_invalid_id(tool, db):
    with pytest.raises(tool.ExecutionError, match="Invalid customer_id"):
        await tool.run_with_validation(db, {"customer_id": ""})
