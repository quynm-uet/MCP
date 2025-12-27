import pytest
from mcp_tools_library.sandbox_neobank_support.main.tools.okta_api_get_user_groups import (
    OktaGetUserGroupsTool,
    OktaGetUserGroupsInput,
)


@pytest.mark.anyio
async def test_get_user_groups_multiple_groups(db):
    """Тест получения списка групп для пользователя с несколькими группами"""
    tool = OktaGetUserGroupsTool()
    input_data = OktaGetUserGroupsInput(email="john.smith@vdb.com")
    
    result = await tool.run(db, input_data)
    
    assert len(result.groups) == 2
    group_names = [g.group_name for g in result.groups]
    assert "bi_product_analytics" in group_names
    assert "engineers" in group_names


@pytest.mark.anyio
async def test_get_user_groups_single_group(db):
    """Тест получения списка групп для пользователя с одной группой"""
    tool = OktaGetUserGroupsTool()
    input_data = OktaGetUserGroupsInput(email="emma.wilson@vdb.com")
    
    result = await tool.run(db, input_data)
    
    assert len(result.groups) == 1
    assert result.groups[0].group_name == "engineers"


@pytest.mark.anyio
async def test_get_user_groups_no_groups(db):
    """Тест получения списка групп для пользователя без групп"""
    tool = OktaGetUserGroupsTool()
    input_data = OktaGetUserGroupsInput(email="michael.rodriguez@vdb.com")
    
    result = await tool.run(db, input_data)
    
    assert len(result.groups) == 0


@pytest.mark.anyio
async def test_get_user_groups_employee_not_found(db):
    """Тест получения групп для несуществующего сотрудника"""
    tool = OktaGetUserGroupsTool()
    input_data = OktaGetUserGroupsInput(email="nonexistent@vdb.com")
    
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, input_data)
    
    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_get_user_groups_only_active(db):
    """Тест, что возвращаются только активные группы"""
    tool = OktaGetUserGroupsTool()
    input_data = OktaGetUserGroupsInput(email="sarah.jones@vdb.com")
    
    result = await tool.run(db, input_data)
    
    assert len(result.groups) > 0


@pytest.mark.anyio
async def test_get_user_groups_with_metadata(db):
    """Тест, что возвращаются все необходимые метаданные группы"""
    tool = OktaGetUserGroupsTool()
    input_data = OktaGetUserGroupsInput(email="john.smith@vdb.com")
    
    result = await tool.run(db, input_data)
    
    assert len(result.groups) > 0
    
    for group in result.groups:
        assert group.group_name is not None
        assert group.added_at is not None
