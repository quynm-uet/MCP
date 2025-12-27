"""
Tool: list_channels

Lists all channels for a specific team.
"""

from typing import Any, Dict, List, Type

from mcp_core import InMemoryDatabase, Tool, get_schema_without_refs
from pydantic import BaseModel, Field

from mcp_tools_library.internal_retail.microsoft_teams.models import Channel, ChannelSummary


class ListChannelsInput(BaseModel):
    groupId: str = Field(
        ...,
        description="Unique identifier of the Microsoft Team to list channels for.",
        examples=["4e4b4e0e-1234-5678-9123-123456789123"],
    )


class ListChannelsOutput(BaseModel):
    value: List[ChannelSummary] = Field(
        ...,
        description="Array of channels for the specified team.",
    )


class ListChannelsTool(Tool):
    """
    Tool implementation for listing all channels for a specific team.
    """

    @property
    def name(self) -> str:
        return "list_channels"

    @property
    def description(self) -> str:
        return "Lists all channels for a specific team."

    @property
    def input_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(ListChannelsInput)

    @property
    def output_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(ListChannelsOutput)

    @property
    def request_model(self) -> Type[BaseModel]:
        return ListChannelsInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return ListChannelsOutput

    async def run(self, db: InMemoryDatabase, request: ListChannelsInput) -> ListChannelsOutput:
        channels = db.get_all(Channel)

        filtered_channels = [c for c in channels if c.groupId == request.groupId]

        channel_summaries = [
            ChannelSummary(
                id=c.id,
                groupId=c.groupId,
                displayName=c.displayName,
                description=c.description,
            )
            for c in filtered_channels
        ]

        return ListChannelsOutput(value=channel_summaries)
