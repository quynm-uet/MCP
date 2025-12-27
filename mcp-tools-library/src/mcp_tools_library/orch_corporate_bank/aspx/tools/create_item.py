"""Implementation of the aspx_create_item tool."""

from typing import Type

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase
from pydantic import BaseModel, ConfigDict, Field

from ..db_operations import update_aspx_page_content


class AspxCreateItemInput(BaseModel):
    """Input model for aspx_create_item tool."""

    model_config = ConfigDict(extra="forbid")

    file_path: str = Field(
        ...,
        description="Path to the ASPX page in SharePoint (e.g., '/Risk and Compliance/Regulatory Updates.aspx').",
        examples=["/Risk and Compliance/Regulatory Updates.aspx"],
    )
    position: str = Field(
        default="bottom",
        description="Where to insert content: 'top' (prepend - newest first), 'bottom' (append - chronological). Defaults to 'bottom'.",
        examples=["top"],
    )
    content: str = Field(
        ...,
        description="Text content to add to the page. Use \\n for line breaks. Typically includes: date, title, effective date, regulation details, authority, source, key changes, status, and action required. End with '---' separator for regulatory updates.",
        examples=[
            "[December 22, 2025]\nFCA KYC REFRESH REQUIREMENTS - UBO OWNERSHIP THRESHOLD\nEffective Date: Q2 2026\n\nRegulation: Ultimate Beneficial Owner (UBO) Verification Update\nAuthority: FCA (Financial Conduct Authority)\nSource: Banking Compliance Conference (Dec 22)\n\nKey Change: UBO ownership threshold reduced from 25% → 10%\n\nStatus: Early intelligence captured; pending internal policy review\nAction Required: Compliance team to verify\n\n---\n\n"
        ],
    )


class AspxCreateItemOutput(BaseModel):
    """Output model for aspx_create_item tool."""

    model_config = ConfigDict(extra="forbid")

    success: bool = Field(
        ...,
        description="Whether the content was successfully added.",
        examples=[True],
    )
    file_path: str = Field(
        ...,
        description="Path to the updated ASPX page.",
        examples=["/Risk and Compliance/Regulatory Updates.aspx"],
    )


class AspxCreateItemTool(Tool):
    """Tool for adding new content entry to an ASPX/SharePoint page."""

    @property
    def name(self) -> str:
        return "create_item"

    @property
    def description(self) -> str:
        return (
            "Appends or prepends a new content entry to a SharePoint ASPX page. "
            "Commonly used to add regulatory updates, compliance notices, or policy "
            "change announcements to centralized information pages. Supports inserting "
            "at 'top' (newest first) or 'bottom' (chronological order) of the page."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return AspxCreateItemInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return AspxCreateItemOutput

    async def run(
        self, db: InMemoryDatabase, request: AspxCreateItemInput
    ) -> AspxCreateItemOutput:
        """
        Execute the aspx_create_item tool to add content to an ASPX page.

        Args:
            db: The in-memory database instance
            request: The input parameters containing content data

        Returns:
            An AspxCreateItemOutput object with success status and file path

        Raises:
            ExecutionError: If the page does not exist or update fails
        """
        try:
            # Validate position
            if request.position not in ["top", "bottom", "replace"]:
                raise Tool.ExecutionError(
                    f"Invalid position: {request.position}. Must be 'top', 'bottom', or 'replace'"
                )

            # Update the ASPX page content
            update_aspx_page_content(
                db=db,
                file_path=request.file_path,
                new_content=request.content,
                position=request.position,
            )

            return AspxCreateItemOutput(
                success=True,
                file_path=request.file_path,
            )

        except ValueError as e:
            raise Tool.ExecutionError(str(e))
        except Exception as e:
            raise Tool.ExecutionError(f"Failed to update ASPX page: {str(e)}")
