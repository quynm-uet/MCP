import pytest
from mcp_tools_library.sandbox_neobank_support.main.tools.okta_api_add_to_group import (
    OktaAddToGroupTool,
    OktaAddToGroupInput,
)


@pytest.mark.anyio
async def test_add_to_group_success(db):
    """Тест успешного добавления пользователя в группу"""
    tool = OktaAddToGroupTool()
    input_data = OktaAddToGroupInput(
        email="michael.rodriguez@vdb.com",
        group_name="managers"
    )
    
    result = await tool.run(db, input_data)
    
    assert result.membership_id.startswith("OGM-")
    assert result.added_at is not None


@pytest.mark.anyio
async def test_add_to_group_already_member(db):
    """Тест добавления пользователя в группу, в которой он уже состоит"""
    tool = OktaAddToGroupTool()
    input_data = OktaAddToGroupInput(
        email="john.smith@vdb.com",
        group_name="engineers"
    )
    
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, input_data)
    
    assert "already" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_add_to_group_employee_not_found(db):
    """Тест добавления несуществующего сотрудника в группу"""
    tool = OktaAddToGroupTool()
    input_data = OktaAddToGroupInput(
        email="nonexistent@vdb.com",
        group_name="engineers"
    )
    
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, input_data)
    
    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_add_to_group_contractor(db):
    """Тест добавления подрядчика в группу"""
    tool = OktaAddToGroupTool()
    input_data = OktaAddToGroupInput(
        email="olivia.moore@vdb.com",  # Olivia Moore - contractor
        group_name="engineers"
    )
    
    # Подрядчики могут быть добавлены в группы
    result = await tool.run(db, input_data)
    
    assert result.membership_id.startswith("OGM-")
    assert result.added_at is not None


@pytest.mark.anyio
async def test_add_to_group_creates_valid_membership(db):
    """Тест, что создается валидная запись о членстве в группе"""
    tool = OktaAddToGroupTool()
    input_data = OktaAddToGroupInput(
        email="david.kim@vdb.com",
        group_name="support_team"
    )
    
    result = await tool.run(db, input_data)
    
    assert result.membership_id.startswith("OGM-")
    assert result.added_at is not None
    
    # Проверяем, что теперь пользователь может получить свои группы
    from mcp_tools_library.sandbox_neobank_support.main.tools.okta_api_get_user_groups import (
        OktaGetUserGroupsTool,
        OktaGetUserGroupsInput,
    )
    
    get_groups_tool = OktaGetUserGroupsTool()
    get_groups_input = OktaGetUserGroupsInput(email="david.kim@vdb.com")
    groups_result = await get_groups_tool.run(db, get_groups_input)
    
    group_names = [g.group_name for g in groups_result.groups]
    assert "support_team" in group_names
