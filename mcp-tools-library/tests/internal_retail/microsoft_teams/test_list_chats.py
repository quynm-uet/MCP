import pytest
from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.internal_retail.microsoft_teams.tools.create_chat import CreateChatTool
from mcp_tools_library.internal_retail.microsoft_teams.tools.list_chats import ListChatsTool


class TestListChatsTool:
    """Test cases for ListChatsTool"""

    @pytest.fixture
    def mock_db(self):
        """Create a mock database with test data"""
        # Create an in-memory database for testing (not using files)
        from mcp_tools_library.internal_retail.microsoft_teams.models import Chat
        
        db = InMemoryDatabase.__new__(InMemoryDatabase)
        # Initialize the database with empty data
        db._stem_to_model_cls = {"chats": Chat}
        db._model_cls_to_stem = {Chat: "chats"}
        db._store = {Chat: []}
        return db

    @pytest.fixture
    def list_chats_tool(self):
        return ListChatsTool()

    @pytest.fixture
    def create_chat_tool(self):
        return CreateChatTool()

    async def setup_test_data(self, create_chat_tool, mock_db):
        # Chat 1: Group chat with topic
        await create_chat_tool.run_with_validation(mock_db, {"topic": "Group Chat 1", "members": "user1;user2;user3"})
        # Chat 2: Group chat without topic
        await create_chat_tool.run_with_validation(mock_db, {"members": "user1;user2;user4"})
        # Chat 3: OneOnOne chat
        await create_chat_tool.run_with_validation(mock_db, {"members": "user1;user5"})

    @pytest.mark.anyio
    async def test_list_chats_no_filters(self, list_chats_tool, create_chat_tool, mock_db):
        """Test listing all chats without any filters"""
        await self.setup_test_data(create_chat_tool, mock_db)
        result = await list_chats_tool.run_with_validation(mock_db, {})
        assert len(result["value"]) == 3

    @pytest.mark.anyio
    async def test_list_chats_filter_by_group(self, list_chats_tool, create_chat_tool, mock_db):
        """Test filtering chats by type 'group'"""
        await self.setup_test_data(create_chat_tool, mock_db)
        result = await list_chats_tool.run_with_validation(mock_db, {"chatType": "group"})
        assert len(result["value"]) == 2

    @pytest.mark.anyio
    async def test_list_chats_filter_by_one_on_one(self, list_chats_tool, create_chat_tool, mock_db):
        """Test filtering chats by type 'oneOnOne'"""
        await self.setup_test_data(create_chat_tool, mock_db)
        result = await list_chats_tool.run_with_validation(mock_db, {"chatType": "oneOnOne"})
        assert len(result["value"]) == 1
        assert result["value"][0]["id"] == "CHAT-000002"

    @pytest.mark.anyio
    async def test_list_chats_filter_by_topic_exists(self, list_chats_tool, create_chat_tool, mock_db):
        """Test filtering chats by topic existence"""
        await self.setup_test_data(create_chat_tool, mock_db)
        result = await list_chats_tool.run_with_validation(mock_db, {"topic": "isDefined"})
        assert len(result["value"]) == 1
        assert result["value"][0]["topic"] == "Group Chat 1"

    @pytest.mark.anyio
    async def test_list_chats_filter_by_topic_not_exists(self, list_chats_tool, create_chat_tool, mock_db):
        """Test filtering chats by topic non-existence"""
        await self.setup_test_data(create_chat_tool, mock_db)
        result = await list_chats_tool.run_with_validation(mock_db, {"topic": "notDefined"})
        assert len(result["value"]) == 2

    @pytest.mark.anyio
    async def test_list_chats_combined_filters(self, list_chats_tool, create_chat_tool, mock_db):
        """Test filtering chats with combined filters"""
        await self.setup_test_data(create_chat_tool, mock_db)
        result = await list_chats_tool.run_with_validation(mock_db, {"chatType": "group", "topic": "isDefined"})
        assert len(result["value"]) == 1
        assert result["value"][0]["topic"] == "Group Chat 1"

    @pytest.mark.anyio
    async def test_list_chats_empty(self, list_chats_tool, mock_db):
        """Test listing chats when there are none"""
        result = await list_chats_tool.run_with_validation(mock_db, {})
        assert len(result["value"]) == 0
