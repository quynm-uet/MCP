"""
Tool: list_chats

Lists recent chats the user is a part of.
"""

from enum import Enum
from typing import Any, Dict, List, Type

from mcp_core import InMemoryDatabase, Tool, get_schema_without_refs
from pydantic import BaseModel, Field

from mcp_tools_library.internal_retail.microsoft_teams.models import Chat, ChatSummary


class ChatType(str, Enum):
    ALL = "all"
    GROUP = "group"
    MEETING = "meeting"
    ONE_ON_ONE = "oneOnOne"


class TopicFilter(str, Enum):
    """
    Filter for topics in chats.
    """

    ALL = "all"
    IS_DEFINED = "isDefined"
    NOT_DEFINED = "notDefined"


class ListChatsInput(BaseModel):
    chatType: ChatType = Field(
        ChatType.ALL,
        description="Filter by type of chat.",
        examples=["all"],
    )
    topic: TopicFilter = Field(
        TopicFilter.ALL,
        description="Filter by whether or not the topic name is defined.",
        examples=["all"],
    )


class ListChatsOutput(BaseModel):
    value: List[ChatSummary] = Field(
        ...,
        description="Array of recent chats the user is a part of.",
    )


class ListChatsTool(Tool):
    """
    Tool implementation for listing recent chats.
    """

    @property
    def name(self) -> str:
        return "list_chats"

    @property
    def description(self) -> str:
        return "Lists recent chats the user is a part of."

    @property
    def input_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(ListChatsInput)

    @property
    def output_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(ListChatsOutput)

    @property
    def request_model(self) -> Type[BaseModel]:
        return ListChatsInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return ListChatsOutput

    async def run(self, db: InMemoryDatabase, request: ListChatsInput) -> ListChatsOutput:
        chats = db.get_all(Chat)

        filtered_chats = []
        for chat in chats:
            # Filter by chatType
            if request.chatType != ChatType.ALL:
                is_group_chat = len(chat.members) > 2

                # Skip if filtering for group chats but this is not a group chat
                if request.chatType == ChatType.GROUP and not is_group_chat:
                    continue

                # Skip if filtering for oneOnOne chats but this is a group chat
                if request.chatType == ChatType.ONE_ON_ONE and is_group_chat:
                    continue

                # Meeting chats are not implemented in this mock, so we'll just
                # filter them out when specifically requesting meeting chats
                if request.chatType == ChatType.MEETING:
                    continue

            # Filter by topic
            if request.topic != TopicFilter.ALL:
                has_topic = chat.topic is not None
                if request.topic == TopicFilter.IS_DEFINED and not has_topic:
                    continue
                if request.topic == TopicFilter.NOT_DEFINED and has_topic:
                    continue
                # "all" means no filtering

            filtered_chats.append(chat)

        chat_summaries = [
            ChatSummary(
                id=c.id,
                topic=c.topic,
                createdDateTime=c.createdDateTime,
                lastUpdatedDateTime=c.lastUpdatedDateTime,
            )
            for c in filtered_chats
        ]

        return ListChatsOutput(value=chat_summaries)
