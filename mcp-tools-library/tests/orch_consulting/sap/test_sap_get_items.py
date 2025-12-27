import pathlib
import pytest

from mcp_tools_library.orch_consulting.sap.tools.sap_get_items import (
    SapGetItemsTool,
    SapGetItemsInput,
)
from mcp_core.db.database import InMemoryDatabase


@pytest.fixture
def db_with_data():
    """Load SAP initial data."""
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
    return SapGetItemsTool()


@pytest.mark.anyio
async def test_sap_get_items_project_codes_with_filters(db_with_data, tool):
    """Filter with OData syntax using eq AND eq."""

    request = SapGetItemsInput(
        table="ProjectCodes",
        filter="project_status eq 'Active' and project_partner_id eq 'EMP-00555'",
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert len(result["items"]) == 2

    for item in result["items"]:
        assert item["project_status"] == "Active"
        assert item["project_partner_id"] == "EMP-00555"


@pytest.mark.anyio
async def test_sap_get_items_project_codes_no_filter(db_with_data, tool):
    """No filter → returns first N rows."""

    request = SapGetItemsInput(
        table="ProjectCodes",
        top=3
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert len(result["items"]) == 3
    for item in result["items"]:
        assert "project_code" in item
        assert "project_name" in item
        assert "project_status" in item


@pytest.mark.anyio
async def test_sap_get_items_project_codes_completed(db_with_data, tool):
    """Retrieve completed projects."""

    request = SapGetItemsInput(
        table="ProjectCodes",
        filter="project_status eq 'Completed'",
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert len(result["items"]) == 1

    item = result["items"][0]

    assert item["project_status"] == "Completed"
    assert item["project_code"] == "PRJ-2024-099"
    assert item["project_end_date"] == "2024-12-15"


@pytest.mark.anyio
async def test_sap_get_items_project_codes_default_limit(db_with_data, tool):
    """Default top=1000 → returns all 5 records."""

    request = SapGetItemsInput(
        table="ProjectCodes"
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert len(result["items"]) == 5


@pytest.mark.anyio
async def test_sap_get_items_project_codes_with_limit(db_with_data, tool):
    """limit → top in OData terms"""

    request = SapGetItemsInput(
        table="ProjectCodes",
        top=2
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert len(result["items"]) == 2


@pytest.mark.anyio
async def test_sap_get_items_project_codes_empty_result(db_with_data, tool):
    """OData filter excludes all rows."""

    request = SapGetItemsInput(
        table="ProjectCodes",
        filter="project_code eq 'NON-EXISTENT'"
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["items"] == []


@pytest.mark.anyio
async def test_sap_get_items_client_contracts_with_filter(db_with_data, tool):
    request = SapGetItemsInput(
        table="ClientContracts",
        filter="client_id eq 'CLIENT-1001'"
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert len(result["items"]) == 1
    item = result["items"][0]

    assert item["contract_id"] == "CONT-2025-001"
    assert item["client_id"] == "CLIENT-1001"
    assert item["client_name"] == "TechCorp Industries"
    assert item["project_codes"] == ["PRJ-2025-001", "PRJ-2025-007"]


@pytest.mark.anyio
async def test_sap_get_items_client_contracts_with_null_project_codes(db_with_data, tool):
    request = SapGetItemsInput(
        table="ClientContracts",
        filter="contract_id eq 'CONT-2025-099'"
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert len(result["items"]) == 1
    item = result["items"][0]

    assert item["contract_id"] == "CONT-2025-099"
    assert item["client_id"] == "CLIENT-5005"
    assert item["client_name"] == "Retail Innovations Corp"
    assert item["project_codes"] is None


@pytest.mark.anyio
async def test_sap_get_items_client_contracts_no_filter(db_with_data, tool):
    request = SapGetItemsInput(
        table="ClientContracts",
        top=3
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert len(result["items"]) == 3

    for item in result["items"]:
        assert "contract_id" in item
        assert "client_id" in item
        assert "client_name" in item
        assert "project_codes" in item


@pytest.mark.anyio
async def test_sap_get_items_client_contracts_empty_result(db_with_data, tool):
    request = SapGetItemsInput(
        table="ClientContracts",
        filter="client_id eq 'NON-EXISTENT'"
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["items"] == []


@pytest.mark.anyio
async def test_sap_get_items_unsupported_table(db_with_data, tool):
    request = SapGetItemsInput(table="BadTable")

    with pytest.raises(tool.ExecutionError, match="is not supported"):
        await tool.run_with_validation(db_with_data, request)
