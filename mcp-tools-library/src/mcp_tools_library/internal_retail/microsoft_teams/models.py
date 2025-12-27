"""Pydantic models for the Microsoft Teams server."""

from typing import List, Optional

from pydantic import BaseModel, Field


class Channel(BaseModel):
    """Represents a channel within a Microsoft Team."""

    id: str = Field(..., description="The channel's unique identifier")
    groupId: str = Field(..., description="The ID of the team the channel belongs to")
    displayName: str = Field(..., description="Channel name as it appears in Microsoft Teams")
    description: Optional[str] = Field(None, description="Optional textual description for the channel")
    
    def get_id(self) -> str:
        """Return the unique identifier for this channel"""
        return self.id


class ChannelSummary(BaseModel):
    """Summary of a channel within a Microsoft Team."""

    id: str = Field(..., description="The channel's unique identifier")
    groupId: str = Field(..., description="The ID of the team the channel belongs to")
    displayName: str = Field(..., description="Channel name as it appears in Microsoft Teams")
    description: Optional[str] = Field(None, description="Optional textual description for the channel")


class NewChatResponse(BaseModel):
    """Response for new chat that was created"""

    id: str = Field(..., description="The chat's unique identifier")


class Chat(BaseModel):
    """Represents a chat conversation."""

    id: str = Field(..., description="The chat's unique identifier")
    topic: Optional[str] = Field(None, description="Subject or topic for the chat")
    members: List[str] = Field(..., description="List of user IDs in the chat")
    createdDateTime: str = Field(..., description="Date and time when the chat was created")
    lastUpdatedDateTime: str = Field(..., description="Date and time of when the chat was last updated")
    
    def get_id(self) -> str:
        """Return the unique identifier for this chat"""
        return self.id


class ChatSummary(BaseModel):
    """Summary of a chat session."""

    id: str = Field(..., description="The chat's unique identifier")
    topic: Optional[str] = Field(None, description="Subject or topic for the chat")
    createdDateTime: str = Field(..., description="Date and time when the chat was created")
    lastUpdatedDateTime: str = Field(..., description="Date and time of when the chat was last updated")
