import pytest
from mcp_tools_library.sandbox_neobank_support.main.tools.okta_api_provision_access import (
    OktaProvisionAccessTool,
    OktaProvisionAccessInput,
)
from mcp_tools_library.sandbox_neobank_support.main.models import GenericAccessLevel


@pytest.mark.anyio
async def test_provision_access_success(db):
    """Тест успешного предоставления доступа"""
    tool = OktaProvisionAccessTool()
    input_data = OktaProvisionAccessInput(
        email="robert.anderson@vdb.com",
        app_name="Slack",
        access_level=GenericAccessLevel.READ_WRITE
    )
    
    result = await tool.run(db, input_data)
    
    assert result.app_access_id.startswith("OAA-")
    assert result.granted_at is not None


@pytest.mark.anyio
async def test_provision_access_already_exists(db):
    """Тест предоставления доступа, когда доступ уже существует"""
    tool = OktaProvisionAccessTool()
    input_data = OktaProvisionAccessInput(
        email="john.smith@vdb.com",
        app_name="Salesforce",
        access_level=GenericAccessLevel.ADMIN
    )
    
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, input_data)
    
    assert "already has access" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_provision_access_employee_not_found(db):
    """Тест предоставления доступа для несуществующего сотрудника"""
    tool = OktaProvisionAccessTool()
    input_data = OktaProvisionAccessInput(
        email="nonexistent@vdb.com",
        app_name="Slack",
        access_level=GenericAccessLevel.READ_ONLY
    )
    
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, input_data)
    
    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_provision_access_with_read_only(db):
    """Тест предоставления доступа с уровнем read_only"""
    tool = OktaProvisionAccessTool()
    input_data = OktaProvisionAccessInput(
        email="maria.garcia@vdb.com",
        app_name="Jira",
        access_level=GenericAccessLevel.READ_ONLY
    )
    
    result = await tool.run(db, input_data)
    
    assert result.app_access_id.startswith("OAA-")
    assert result.granted_at is not None


@pytest.mark.anyio
async def test_provision_access_creates_valid_record(db):
    """Тест что provision_access создает корректную запись в БД"""
    tool = OktaProvisionAccessTool()
    input_data = OktaProvisionAccessInput(
        email="amanda.lee@vdb.com",
        app_name="Confluence",
        access_level=GenericAccessLevel.READ_WRITE
    )
    
    result = await tool.run(db, input_data)
    
    # Verify the record was created
    from mcp_tools_library.sandbox_neobank_support.main.models import OktaAppAccess
    all_accesses = db.get_all(OktaAppAccess)
    new_access = [a for a in all_accesses if a.id == result.app_access_id]
    
    assert len(new_access) == 1
    assert new_access[0].is_active is True
    assert new_access[0].app_name == "Confluence"
