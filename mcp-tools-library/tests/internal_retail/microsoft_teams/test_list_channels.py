import pytest
from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.internal_retail.microsoft_teams.tools.create_channel import CreateChannelTool
from mcp_tools_library.internal_retail.microsoft_teams.tools.list_channels import ListChannelsTool


class TestListChannelsTool:
    """Test cases for ListChannelsTool"""

    @pytest.fixture
    def mock_db(self):
        """Create a mock database with test data"""
        # Create an in-memory database for testing (not using files)
        from mcp_tools_library.internal_retail.microsoft_teams.models import Channel
        
        db = InMemoryDatabase.__new__(InMemoryDatabase)
        # Initialize the database with empty data
        db._stem_to_model_cls = {"channels": Channel}
        db._model_cls_to_stem = {Channel: "channels"}
        db._store = {Channel: []}
        return db

    @pytest.fixture
    def list_channels_tool(self):
        """Create an instance of ListChannelsTool"""
        return ListChannelsTool()

    @pytest.fixture
    def create_channel_tool(self):
        """Create an instance of CreateChannelTool"""
        return CreateChannelTool()

    @pytest.mark.anyio
    async def test_list_channels_success(self, list_channels_tool, create_channel_tool, mock_db):
        """Test successfully listing multiple channels"""
        # Arrange: create multiple channels
        await create_channel_tool.run_with_validation(
            mock_db,
            {
                "groupId": "TEAM-123",
                "displayName": "Channel 1",
                "description": "First channel.",
            },
        )
        await create_channel_tool.run_with_validation(
            mock_db,
            {
                "groupId": "TEAM-123",
                "displayName": "Channel 2",
                "description": "Second channel.",
            },
        )

        # Act
        list_request = {"groupId": "TEAM-123"}
        result = await list_channels_tool.run_with_validation(mock_db, list_request)

        # Assert response
        assert len(result["value"]) == 2
        assert result["value"][0]["displayName"] == "Channel 1"
        assert result["value"][1]["displayName"] == "Channel 2"

    @pytest.mark.anyio
    async def test_list_channels_empty(self, list_channels_tool, mock_db):
        """Test listing channels when there are none"""
        # Act
        list_request = {"groupId": "TEAM-123"}
        result = await list_channels_tool.run_with_validation(mock_db, list_request)

        # Assert response
        assert len(result["value"]) == 0

    @pytest.mark.anyio
    async def test_list_channels_filter_by_groupId(self, list_channels_tool, create_channel_tool, mock_db):
        """Test filtering channels by groupId"""
        # Arrange: create channels for different teams
        await create_channel_tool.run_with_validation(
            mock_db,
            {"groupId": "TEAM-123", "displayName": "Channel 1", "description": ""},
        )
        await create_channel_tool.run_with_validation(
            mock_db,
            {"groupId": "TEAM-456", "displayName": "Channel 2", "description": ""},
        )
        await create_channel_tool.run_with_validation(
            mock_db,
            {"groupId": "TEAM-123", "displayName": "Channel 3", "description": ""},
        )

        # Act
        list_request = {"groupId": "TEAM-123"}
        result = await list_channels_tool.run_with_validation(mock_db, list_request)

        # Assert response
        assert len(result["value"]) == 2
        assert result["value"][0]["displayName"] == "Channel 1"
        assert result["value"][1]["displayName"] == "Channel 3"
