"""Pydantic models for ASPX pages."""

from pydantic import BaseModel, ConfigDict, Field


class AspxPageContent(BaseModel):
    """Content entry on an ASPX/SharePoint page."""

    model_config = ConfigDict(extra="forbid")

    file_path: str = Field(
        ...,
        description="Path to the ASPX page in SharePoint (e.g., '/Risk and Compliance/Regulatory Updates.aspx').",
    )
    content: str = Field(
        ...,
        description="Text content to add or update on the page (supports plain text with newlines).",
    )
    position: str = Field(
        default="bottom",
        description="Where to insert content: 'top' (prepend), 'bottom' (append), or 'replace'.",
    )

    def get_id(self) -> str:
        """Return the unique identifier for this page content."""
        return self.file_path
