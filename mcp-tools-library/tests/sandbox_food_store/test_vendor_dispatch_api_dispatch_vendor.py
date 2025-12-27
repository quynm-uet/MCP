import os
import re
import pytest

from mcp_core import InMemoryDatabase
from mcp_tools_library.sandbox_food_store.models import (
    WorkOrder,
    WorkOrderStatus,
    VendorServiceType,
    WorkOrderPriority,
)
from mcp_tools_library.sandbox_food_store.tools.vendor_dispatch_api_dispatch_vendor import DispatchVendorTool


@pytest.fixture
def db_with_data():
    """Load database from initial_data files."""
    data_dir = os.path.join(
        os.path.dirname(__file__),
        "../../src/mcp_tools_library/sandbox_food_store/initial_data",
    )
    return InMemoryDatabase(
        data_dir=None,
        additional_sources={
            "sandbox_food_store": (data_dir, "mcp_tools_library.sandbox_food_store.models")
        },
    )


@pytest.mark.anyio
async def test_dispatch_vendor_success_creates_work_order(db_with_data):
    tool = DispatchVendorTool()

    # Using actual data from accounts.json, vendors.json, cases.json, assets.json
    result = await tool.run_with_validation(
        db_with_data,
        {
            "store_number": "STR-00001234",
            "store_id": "ACC-00001234",
            "vendor_id": "VND-00010001",
            "case_id": "500Xx000004ABC1",
            "asset_id": "AST-00012345",
            "service_type": VendorServiceType.ESPRESSO_SERVICE.value,
            "priority": WorkOrderPriority.URGENT.value,
            "problem_description": "E3 error on Mastrena - grinder blockage suspected",
        },
    )

    assert "work_order_id" in result
    assert "eta_hours" in result

    assert isinstance(result["work_order_id"], str)
    assert re.fullmatch(r"WO-\d{8}", result["work_order_id"])
    # scheduled_date is optional (can be absent if None)
    if "scheduled_date" in result:
        assert result["scheduled_date"] is None or isinstance(result["scheduled_date"], str)
    assert isinstance(result["eta_hours"], int)

    # verify side effect: work order created with Dispatched status
    all_wos = db_with_data.get_all(WorkOrder)
    created = next((wo for wo in all_wos if wo.id == result["work_order_id"]), None)
    assert created is not None
    assert created.status == WorkOrderStatus.DISPATCHED
    assert created.store_number == "STR-00001234"
    assert created.vendor_id == "VND-00010001"
    assert created.case_id == "500Xx000004ABC1"
    assert created.asset_id == "AST-00012345"


@pytest.mark.anyio
async def test_dispatch_vendor_asset_optional(db_with_data):
    tool = DispatchVendorTool()

    # Using actual data from accounts.json, vendors.json, cases.json
    result = await tool.run_with_validation(
        db_with_data,
        {
            "store_number": "STR-00001234",
            "store_id": "ACC-00001234",
            "vendor_id": "VND-00010001",
            "case_id": "500Xx000004ABC1",
            "asset_id": None,
            "service_type": VendorServiceType.ESPRESSO_SERVICE.value,
            "priority": WorkOrderPriority.STANDARD.value,
            "problem_description": "General repair request",
        },
    )

    assert re.fullmatch(r"WO-\d{8}", result["work_order_id"])


@pytest.mark.anyio
async def test_dispatch_vendor_store_not_found(db_with_data):
    tool = DispatchVendorTool()

    with pytest.raises(Exception):
        await tool.run_with_validation(
            db_with_data,
            {
                "store_number": "STR-00001234",
                "store_id": "ACC-NOTEXIST",
                "vendor_id": "VND-00010001",
                "case_id": "500Xx000004ABC1",
                "asset_id": None,
                "service_type": VendorServiceType.ESPRESSO_SERVICE.value,
                "priority": WorkOrderPriority.URGENT.value,
                "problem_description": "test",
            },
        )


@pytest.mark.anyio
async def test_dispatch_vendor_vendor_not_found(db_with_data):
    tool = DispatchVendorTool()

    with pytest.raises(Exception):
        await tool.run_with_validation(
            db_with_data,
            {
                "store_number": "STR-00001234",
                "store_id": "ACC-00001234",
                "vendor_id": "VND-NOT-EXIST",
                "case_id": "500Xx000004ABC1",
                "asset_id": None,
                "service_type": VendorServiceType.ESPRESSO_SERVICE.value,
                "priority": WorkOrderPriority.URGENT.value,
                "problem_description": "test",
            },
        )


@pytest.mark.anyio
async def test_dispatch_vendor_case_not_found(db_with_data):
    tool = DispatchVendorTool()

    with pytest.raises(Exception):
        await tool.run_with_validation(
            db_with_data,
            {
                "store_number": "STR-00001234",
                "store_id": "ACC-00001234",
                "vendor_id": "VND-00010001",
                "case_id": "500NOTEXIST",
                "asset_id": None,
                "service_type": VendorServiceType.ESPRESSO_SERVICE.value,
                "priority": WorkOrderPriority.URGENT.value,
                "problem_description": "test",
            },
        )


@pytest.mark.anyio
async def test_dispatch_vendor_asset_not_found(db_with_data):
    tool = DispatchVendorTool()

    with pytest.raises(Exception):
        await tool.run_with_validation(
            db_with_data,
            {
                "store_number": "STR-00001234",
                "store_id": "ACC-00001234",
                "vendor_id": "VND-00010001",
                "case_id": "500Xx000004ABC1",
                "asset_id": "AST-NOT-EXIST",
                "service_type": VendorServiceType.ESPRESSO_SERVICE.value,
                "priority": WorkOrderPriority.URGENT.value,
                "problem_description": "test",
            },
        )


@pytest.mark.anyio
async def test_dispatch_vendor_missing_required_field(db_with_data):
    tool = DispatchVendorTool()

    with pytest.raises(Exception):
        await tool.run_with_validation(
            db_with_data,
            {
                "store_number": "STR-00001234",
                "store_id": "ACC-00001234",
                "case_id": "500Xx000004ABC1",
                "service_type": VendorServiceType.ESPRESSO_SERVICE.value,
                "priority": WorkOrderPriority.URGENT.value,
                "problem_description": "test",
            },
        )
