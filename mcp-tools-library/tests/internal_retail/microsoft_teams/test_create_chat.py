import pytest
from mcp_core import InMemoryDatabase

from mcp_tools_library.internal_retail.microsoft_teams.models import Chat
from mcp_tools_library.internal_retail.microsoft_teams.tools.create_chat import CreateChatTool


class TestCreateChatTool:
    """Test cases for CreateChatTool"""

    @pytest.fixture
    def mock_db(self):
        """Create a mock database with test data"""
        # Create an in-memory database for testing (not using files)
        db = InMemoryDatabase.__new__(InMemoryDatabase)
        # Initialize the database with empty data
        db._stem_to_model_cls = {"chats": Chat}
        db._model_cls_to_stem = {Chat: "chats"}
        db._store = {Chat: []}
        return db

    @pytest.fixture
    def create_chat_tool(self):
        """Create an instance of CreateChatTool"""
        return CreateChatTool()

    @pytest.mark.anyio
    async def test_create_chat_success(self, create_chat_tool, mock_db):
        """Test successfully creating a new chat"""
        # Arrange
        request_data = {
            "topic": "Test Chat",
            "members": "user1;user2",
        }

        # Act
        result = await create_chat_tool.run_with_validation(mock_db, request_data)

        # Assert response
        assert result["id"] == "CHAT-000000"
        assert result["topic"] == "Test Chat"
        assert result["members"] == ["user1", "user2"]

        # Assert database state
        chats = mock_db.get_all(Chat)
        assert len(chats) == 1
        assert chats[0].id == "CHAT-000000"
        assert chats[0].topic == "Test Chat"
        assert chats[0].members == ["user1", "user2"]

    @pytest.mark.anyio
    async def test_create_chat_no_members(self, create_chat_tool, mock_db):
        """Test creating a chat with no members fails"""
        # Arrange
        request_data = {
            "topic": "Test Chat",
            "members": "",
        }

        # Act & Assert
        with pytest.raises(create_chat_tool.ExecutionError, match="Member IDs cannot be empty"):
            await create_chat_tool.run_with_validation(mock_db, request_data)

    @pytest.mark.anyio
    async def test_create_chat_missing_required_fields(self, create_chat_tool, mock_db):
        """Test creating a chat with missing required fields"""
        # Arrange
        invalid_request_data = {
            "topic": "This is a test.",
        }

        # Act & Assert
        with pytest.raises(create_chat_tool.ExecutionError, match="Input validation failed"):
            await create_chat_tool.run_with_validation(mock_db, invalid_request_data)

    @pytest.mark.anyio
    async def test_create_chat_invalid_data_type(self, create_chat_tool, mock_db):
        """Test creating a chat with invalid data type"""
        # Arrange
        invalid_request_data = {
            "topic": "Test Chat",
            "members": ["user1", "user2"],  # Invalid type, should be a string
        }

        # Act & Assert
        with pytest.raises(create_chat_tool.ExecutionError, match="Input validation failed"):
            await create_chat_tool.run_with_validation(mock_db, invalid_request_data)

    @pytest.mark.anyio
    async def test_create_chat_duplicate_id_validation(self, create_chat_tool, mock_db):
        """Test that multiple chats are created with unique sequential IDs"""
        # Arrange
        request_data_1 = {
            "topic": "First Chat",
            "members": "user1;user2",
        }
        
        request_data_2 = {
            "topic": "Second Chat",
            "members": "user3;user4",
        }

        # Act - Create first chat
        result_1 = await create_chat_tool.run_with_validation(mock_db, request_data_1)

        # Act - Create second chat
        result_2 = await create_chat_tool.run_with_validation(mock_db, request_data_2)

        # Assert - Both chats have unique IDs
        assert result_1["id"] == "CHAT-000000"
        assert result_2["id"] == "CHAT-000001"
        assert result_1["id"] != result_2["id"]

        # Assert database state - Two separate chats exist
        chats = mock_db.get_all(Chat)
        assert len(chats) == 2
        
        # Verify first chat
        chat_1 = next((c for c in chats if c.id == "CHAT-000000"), None)
        assert chat_1 is not None
        assert chat_1.topic == "First Chat"
        assert chat_1.members == ["user1", "user2"]
        
        # Verify second chat
        chat_2 = next((c for c in chats if c.id == "CHAT-000001"), None)
        assert chat_2 is not None
        assert chat_2.topic == "Second Chat"
        assert chat_2.members == ["user3", "user4"]
        
        # Verify both chats are unique records
        assert chat_1.id != chat_2.id
        assert chat_1.topic != chat_2.topic
        assert chat_1.members != chat_2.members
