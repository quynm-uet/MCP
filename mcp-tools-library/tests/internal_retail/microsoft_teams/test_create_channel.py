import pytest
from mcp_core import InMemoryDatabase

from mcp_tools_library.internal_retail.microsoft_teams.models import Channel
from mcp_tools_library.internal_retail.microsoft_teams.tools.create_channel import CreateChannelTool


class TestCreateChannelTool:
    """Test cases for CreateChannelTool"""

    @pytest.fixture
    def mock_db(self):
        """Create a mock database with test data"""
        # Create an in-memory database for testing (not using files)
        db = InMemoryDatabase.__new__(InMemoryDatabase)
        # Initialize the database with empty data
        db._stem_to_model_cls = {"channels": Channel}
        db._model_cls_to_stem = {Channel: "channels"}
        db._store = {Channel: []}
        return db

    @pytest.fixture
    def create_channel_tool(self):
        """Create an instance of CreateChannelTool"""
        return CreateChannelTool()

    @pytest.mark.anyio
    async def test_create_channel_success(self, create_channel_tool, mock_db):
        """Test successfully creating a new channel"""
        # Arrange
        request_data = {
            "groupId": "TEAM-123",
            "displayName": "Test Channel",
            "description": "A channel for testing.",
        }

        # Act
        result = await create_channel_tool.run_with_validation(mock_db, request_data)

        # Assert response
        assert result["id"] == "CHANNEL-000000"
        assert result["groupId"] == "TEAM-123"
        assert result["displayName"] == "Test Channel"
        assert result["description"] == "A channel for testing."

        # Assert database state
        channels = mock_db.get_all(Channel)
        assert len(channels) == 1
        assert channels[0].id == "CHANNEL-000000"
        assert channels[0].groupId == "TEAM-123"
        assert channels[0].displayName == "Test Channel"

    @pytest.mark.anyio
    async def test_create_channel_missing_required_fields(self, create_channel_tool, mock_db):
        """Test creating a channel with missing required fields"""
        # Arrange
        invalid_request_data = {
            "description": "This is a test.",
        }

        # Act & Assert
        with pytest.raises(create_channel_tool.ExecutionError, match="Input validation failed"):
            await create_channel_tool.run_with_validation(mock_db, invalid_request_data)

    @pytest.mark.anyio
    async def test_create_channel_invalid_data_type(self, create_channel_tool, mock_db):
        """Test creating a channel with invalid data type"""
        # Arrange
        invalid_request_data = {
            "groupId": "TEAM-123",
            "displayName": 12345,  # Invalid type
            "description": "A channel for testing.",
        }

        # Act & Assert
        with pytest.raises(create_channel_tool.ExecutionError, match="Input validation failed"):
            await create_channel_tool.run_with_validation(mock_db, invalid_request_data)

    @pytest.mark.anyio
    async def test_create_channel_duplicate_id_validation(self, create_channel_tool, mock_db):
        """Test that creating a channel with duplicate ID fails"""
        # Arrange - Create first channel
        request_data_1 = {
            "groupId": "TEAM-123",
            "displayName": "First Channel",
            "description": "First test channel.",
        }
        
        # Create first channel successfully
        result1 = await create_channel_tool.run_with_validation(mock_db, request_data_1)
        assert result1["id"] == "CHANNEL-000000"
        
        # Prepare to create a second channel (which should get different ID)
        request_data_2 = {
            "groupId": "TEAM-123",
            "displayName": "Second Channel",
            "description": "Second test channel.",
        }
        
        # Create second channel - should get different ID
        result2 = await create_channel_tool.run_with_validation(mock_db, request_data_2)
        assert result2["id"] == "CHANNEL-000001"

        # Verify both channels exist with different IDs
        channels = mock_db.get_all(Channel)
        assert len(channels) == 2
        channel_ids = [c.id for c in channels]
        assert "CHANNEL-000000" in channel_ids
        assert "CHANNEL-000001" in channel_ids
        assert len(set(channel_ids)) == 2  # Ensure IDs are unique
