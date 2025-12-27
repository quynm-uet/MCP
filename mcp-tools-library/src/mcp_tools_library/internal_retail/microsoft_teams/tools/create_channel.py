"""
Tool: create_channel

Creates a new channel within a specified team.
"""

from typing import Any, Dict, Optional, Type

from mcp_core import InMemoryDatabase, Tool, get_schema_without_refs
from pydantic import BaseModel, Field

from mcp_tools_library.internal_retail.microsoft_teams.models import Channel


class CreateChannelInput(BaseModel):
    groupId: str = Field(
        ...,
        description="Unique identifier of the Microsoft Team where the channel is to be created.",
        examples=["4e4b4e0e-1234-5678-9123-123456789123"],
    )
    displayName: str = Field(
        ...,
        description="Channel name as it appears in Microsoft Teams.",
        examples=["General"],
    )
    description: Optional[str] = Field(
        None,
        description="Optional textual description for the channel.",
        examples=["General discussions and announcements"],
    )


class CreateChannelTool(Tool):
    """
    Tool implementation for creating a new channel.
    """

    @property
    def name(self) -> str:
        return "create_channel"

    @property
    def description(self) -> str:
        return "Create a new channel within a specified team."

    @property
    def input_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(CreateChannelInput)

    @property
    def output_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(Channel)

    @property
    def request_model(self) -> Type[BaseModel]:
        return CreateChannelInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return Channel

    async def run(self, db: InMemoryDatabase, request: CreateChannelInput) -> Channel:
        # A real implementation would validate the groupId against a list of teams.
        # For this mock server, we will just create the channel.

        new_channel_id = self._generate_channel_id(db)
        new_channel = Channel(
            id=new_channel_id,
            groupId=request.groupId,
            displayName=request.displayName,
            description=request.description,
        )

        # Use the new create method which validates ID uniqueness
        created_channel = db.create(new_channel)
        return created_channel

    def _generate_channel_id(self, db: InMemoryDatabase) -> str:
        """Generate a deterministic channel ID."""
        channels = db.get_all(Channel)
        count = len([c for c in channels if c.id.startswith("CHANNEL-")])
        return f"CHANNEL-{count:06d}"
