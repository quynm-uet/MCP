import pytest
from mcp_tools_library.sandbox_neobank_support.main.tools.okta_api_revoke_access import (
    OktaRevokeAccessTool,
    OktaRevokeAccessInput,
)


@pytest.mark.anyio
async def test_revoke_access_success(db):
    """Тест успешного отзыва доступа"""
    tool = OktaRevokeAccessTool()
    input_data = OktaRevokeAccessInput(
        email="john.smith@vdb.com",
        app_name="Salesforce"
    )
    
    result = await tool.run(db, input_data)
    
    assert result.revoked is True
    assert result.revoked_at is not None


@pytest.mark.anyio
async def test_revoke_access_no_active_access(db):
    """Тест отзыва доступа, когда нет активного доступа"""
    tool = OktaRevokeAccessTool()
    input_data = OktaRevokeAccessInput(
        email="david.kim@vdb.com",
        app_name="Jira"
    )
    
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, input_data)
    
    assert "active access" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_revoke_access_application_not_found(db):
    """Тест отзыва доступа для несуществующего приложения"""
    tool = OktaRevokeAccessTool()
    input_data = OktaRevokeAccessInput(
        email="john.smith@vdb.com",
        app_name="NonexistentApp"
    )
    
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, input_data)
    
    assert "active access" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_revoke_access_employee_not_found(db):
    """Тест отзыва доступа для несуществующего сотрудника"""
    tool = OktaRevokeAccessTool()
    input_data = OktaRevokeAccessInput(
        email="nonexistent@vdb.com",
        app_name="Salesforce"
    )
    
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, input_data)
    
    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_revoke_access_idempotent(db):
    """Тест повторного отзыва доступа"""
    tool = OktaRevokeAccessTool()
    input_data = OktaRevokeAccessInput(
        email="john.smith@vdb.com",
        app_name="Salesforce"
    )
    
    # Первый отзыв
    result1 = await tool.run(db, input_data)
    assert result1.revoked is True
    
    # Попытка повторного отзыва должна выдать ошибку
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, input_data)
    
    assert "active access" in str(exc_info.value).lower()
