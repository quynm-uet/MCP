import pathlib
import pytest

from mcp_tools_library.orch_consulting.sap.tools.sap_get_item import (
    SapGetItemTool,
    SapGetItemInput,
)
from mcp_core.db.database import InMemoryDatabase


@pytest.fixture
def db_with_data():

    base_dir = pathlib.Path(__file__).parents[3]
    data_dir = (
        base_dir
        / "src"
        / "mcp_tools_library"
        / "orch_consulting"
        / "sap"
        / "initial_data"
    )

    return InMemoryDatabase(
        additional_sources={
            "sap": (
                str(data_dir),
                "mcp_tools_library.orch_consulting.sap.models",
            )
        }
    )


@pytest.fixture
def tool():
    return SapGetItemTool()


@pytest.mark.anyio
async def test_sap_get_item_success(db_with_data, tool):
    """Tool returns full project code details."""

    request = SapGetItemInput(table="ProjectCodes", id="PRJ-2025-001")
    result = await tool.run_with_validation(db_with_data, request)

    item = result["item"]

    assert item["project_code"] == "PRJ-2025-001"
    assert item["project_name"] == "TechCorp Digital Transformation"
    assert item["project_status"] == "Active"
    assert item["project_partner_id"] == "EMP-00555"
    assert item["project_end_date"] == "2026-03-31"
    assert item["azure_ad_group"] == "GRP-PRJ-2025-001"


@pytest.mark.anyio
async def test_sap_get_item_with_optional_fields_null(db_with_data, tool):
    """Optional fields must be None in the returned dict."""

    request = SapGetItemInput(table="ProjectCodes", id="PRJ-2025-015")
    result = await tool.run_with_validation(db_with_data, request)

    item = result["item"]

    assert item["project_code"] == "PRJ-2025-015"
    assert item["project_name"] == "Healthcare Analytics Platform"
    assert item["project_status"] == "Proposal"
    assert item.get("project_partner_id") is None
    assert item.get("project_end_date") is None
    assert item.get("azure_ad_group") is None


@pytest.mark.anyio
async def test_sap_get_item_not_found(db_with_data, tool):
    request = SapGetItemInput(table="ProjectCodes", id="PRJ-NOT-EXIST")

    with pytest.raises(tool.ExecutionError, match="not found"):
        await tool.run_with_validation(db_with_data, request)


@pytest.mark.anyio
async def test_sap_get_item_client_contract_success(db_with_data, tool):
    request = SapGetItemInput(table="ClientContracts", id="CONT-2025-001")
    result = await tool.run_with_validation(db_with_data, request)

    item = result["item"]

    assert item["contract_id"] == "CONT-2025-001"
    assert item["client_id"] == "CLIENT-1001"
    assert item["client_name"] == "TechCorp Industries"
    assert item["project_codes"] == ["PRJ-2025-001", "PRJ-2025-007"]


@pytest.mark.anyio
async def test_sap_get_item_client_contract_with_null_project_codes(db_with_data, tool):
    request = SapGetItemInput(table="ClientContracts", id="CONT-2025-099")
    result = await tool.run_with_validation(db_with_data, request)

    item = result["item"]

    assert item["contract_id"] == "CONT-2025-099"
    assert item["client_id"] == "CLIENT-5005"
    assert item["client_name"] == "Retail Innovations Corp"
    assert item.get("project_codes") is None


@pytest.mark.anyio
async def test_sap_get_item_client_contract_not_found(db_with_data, tool):
    request = SapGetItemInput(table="ClientContracts", id="CONT-NOT-EXIST")

    with pytest.raises(tool.ExecutionError, match="not found"):
        await tool.run_with_validation(db_with_data, request)


@pytest.mark.anyio
async def test_sap_get_item_unsupported_table(db_with_data, tool):
    request = SapGetItemInput(table="Unknown", id="123")

    with pytest.raises(tool.ExecutionError, match="is not supported"):
        await tool.run_with_validation(db_with_data, request)
