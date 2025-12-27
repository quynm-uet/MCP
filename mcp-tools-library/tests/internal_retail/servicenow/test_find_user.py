import pytest
from mcp_tools_library.internal_retail.servicenow.tools.find_user import FindUser


@pytest.fixture
def tested_tool():
    return FindUser()


@pytest.mark.anyio
class TestFindUser:

    async def test_find_user_by_email(self, tested_tool, real_db):
        """Should find user by email address."""
        request = {
            "by": {"email": "john.doe@example.com"}
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert "users" in result
        assert isinstance(result["users"], list)
        assert len(result["users"]) == 1
        assert result["users"][0]["email"] == "john.doe@example.com"
        assert result["users"][0]["user_name"] == "john.doe"
        assert result["users"][0]["name"] == "John Doe"

    async def test_find_user_by_sys_id(self, tested_tool, real_db):
        """Should find user by sys_id."""
        request = {
            "by": {"sys_id": "a8f98bb0eb32010045e1a5115206fecb"}
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert "users" in result
        assert len(result["users"]) == 1
        assert result["users"][0]["sys_id"] == "a8f98bb0eb32010045e1a5115206fecb"
        assert result["users"][0]["name"] == "John Doe"

    async def test_find_user_by_user_name(self, tested_tool, real_db):
        """Should find user by user_name."""
        request = {
            "by": {"user_name": "jane.smith"}
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert "users" in result
        assert len(result["users"]) == 1
        assert result["users"][0]["user_name"] == "jane.smith"
        assert result["users"][0]["name"] == "Jane Smith"

    async def test_find_user_by_name_contains(self, tested_tool, real_db):
        """Should find users by partial name match."""
        request = {
            "by": {"name_contains": "Doe"}
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert "users" in result
        assert len(result["users"]) >= 1
        assert any("Doe" in user["name"] for user in result["users"])

    async def test_find_user_not_found(self, tested_tool, real_db):
        """Should return empty array when user not found."""
        request = {
            "by": {"email": "nonexistent@example.com"}
        }
        result = await tested_tool.run_with_validation(real_db, request)
        
        assert "users" in result
        assert len(result["users"]) == 0
