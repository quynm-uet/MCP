"""
Tool: create_chat

Creates a one on one or group chat.
"""

from typing import Any, Dict, Optional, Type

from mcp_core import InMemoryDatabase, Tool, get_schema_without_refs
from pydantic import BaseModel, Field

from mcp_tools_library.internal_retail.microsoft_teams.models import Chat


class CreateChatInput(BaseModel):
    topic: Optional[str] = Field(
        None,
        description="Title of the chat, displayed only in group chats.",
        examples=["Project Alpha"],
    )
    members: str = Field(
        ...,
        description="User's IDs to include in the chat, separated by semicolons.",
        examples=["550e8400-e29b-41d4-a716-446655440000;990e8400-e29b-41d4-a716-446655440991"],
    )


class CreateChatTool(Tool):
    """
    Tool implementation for creating a new chat.
    """

    @property
    def name(self) -> str:
        return "create_chat"

    @property
    def description(self) -> str:
        return "Create a one on one or group chat."

    @property
    def input_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(CreateChatInput)

    @property
    def output_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(Chat)

    @property
    def request_model(self) -> Type[BaseModel]:
        return CreateChatInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return Chat

    async def run(self, db: InMemoryDatabase, request: CreateChatInput) -> Chat:
        member_ids = request.members.split(";")
        if not member_ids or not all(member_ids):
            raise self.ExecutionError("Member IDs cannot be empty.")

        new_chat_id = self._generate_chat_id(db)

        # Deterministic datetime for testing
        now = self._get_deterministic_datetime(db)

        new_chat = Chat(
            id=new_chat_id,
            topic=request.topic,
            members=member_ids,
            createdDateTime=now,
            lastUpdatedDateTime=now,
        )

        # Use the new create method which validates ID uniqueness
        created_chat = db.create(new_chat)
        return created_chat

    def _generate_chat_id(self, db: InMemoryDatabase) -> str:
        """Generate a deterministic chat ID."""
        chats = db.get_all(Chat)
        count = len([c for c in chats if c.id.startswith("CHAT-")])
        return f"CHAT-{count:06d}"

    def _get_deterministic_datetime(self, db: InMemoryDatabase) -> str:
        """Generate a deterministic ISO 8601 datetime string."""
        # Base datetime + number of chats to ensure uniqueness
        from datetime import datetime, timedelta

        count = len(db.get_all(Chat))
        new_date = datetime.today() + timedelta(minutes=count)
        return new_date.isoformat() + "Z"
