"""Implementation of the delete_file tool for SharePoint MCP server."""

from typing import Type

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase
from pydantic import BaseModel, ConfigDict, Field

from mcp_tools_library.orch_corporate_bank.sharepoint.db_operations import delete_file, get_file_by_id, get_site_by_url


class DeleteFileInput(BaseModel):
    """Input model for delete_file tool."""

    model_config = ConfigDict(extra="forbid")

    dataset: str = Field(
        ...,
        description="The SharePoint site address where the file resides.",
        examples=["https://hearthlinegoods.sharepoint.com/sites/documents"],
    )
    id: str = Field(
        ...,
        description="Unique file identifier of the file to delete.",
        examples=["01GHJ1234QRSTU"],
    )


class DeleteFileOutput(BaseModel):
    """Output model for delete_file tool."""

    model_config = ConfigDict(extra="forbid")

    # This tool has no output fields according to the spec


class DeleteFileTool(Tool):
    """Tool for deleting a specified file from a SharePoint site."""

    @property
    def name(self) -> str:
        return "delete_file"

    @property
    def description(self) -> str:
        return "Deletes a specified file from a SharePoint site."

    @property
    def request_model(self) -> Type[BaseModel]:
        return DeleteFileInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return DeleteFileOutput

    async def run(
        self, db: InMemoryDatabase, request: DeleteFileInput
    ) -> DeleteFileOutput:
        """
        Execute the delete_file tool to delete a file from SharePoint.

        Args:
            db: The in-memory database instance
            request: The input parameters containing the site URL and file ID

        Returns:
            An empty DeleteFileOutput object

        Raises:
            ExecutionError: If the site does not exist, the file does not exist,
                          or the file belongs to a different site
        """
        # Validate site exists
        site = get_site_by_url(db, request.dataset)
        if not site:
            raise Tool.ExecutionError(f"Site not found: {request.dataset}")

        # Validate file exists
        file = get_file_by_id(db, request.id)
        if not file:
            raise Tool.ExecutionError(f"File with ID {request.id} not found")

        # Verify it's a file, not a folder
        if file.IsFolder:
            raise Tool.ExecutionError(
                f"Item with ID {request.id} is a folder, not a file"
            )

        # Verify the file belongs to the specified site
        if file.site_id != site.id:
            raise Tool.ExecutionError(
                f"File with ID {request.id} does not belong to site {request.dataset}"
            )

        # Delete the file
        success = delete_file(db, request.id)
        if not success:
            raise Tool.ExecutionError(f"Failed to delete file with ID {request.id}")

        # Return an empty output as per spec
        return DeleteFileOutput()