"""Pydantic models for Word document manipulation."""

from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class WordDocument(BaseModel):
    """Represents a Word document with its content and metadata."""

    model_config = ConfigDict(extra="forbid")

    file_path: str = Field(
        ...,
        description="Full path to the Word document in SharePoint or local storage.",
        examples=["Templates/Account Opening Form Template.docx"],
    )
    content: str = Field(
        ...,
        description="Document content as plain text with placeholders like {{field_name}}.",
        examples=["Client Name: {{Legal Name}}\nDate: {{Date}}"],
    )
    status: Optional[str] = Field(
        default=None,
        description="Processing status of the document (e.g., 'filled', 'saved').",
        examples=["filled"],
    )
    section: Optional[str] = Field(
        default=None,
        description="Section name that was filled (used by Word_template_fill).",
        examples=["Credit Memo Template"],
    )

    def get_id(self) -> str:
        """Return the unique identifier for this document."""
        return self.file_path