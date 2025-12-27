"""Implementation of the list_folder tool for SharePoint MCP server."""

from typing import List, Type

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase
from pydantic import BaseModel, ConfigDict, Field

from mcp_tools_library.orch_corporate_bank.sharepoint.db_operations import get_files_in_folder, get_folder_by_id, get_subfolders
from mcp_tools_library.orch_corporate_bank.sharepoint.models import BlobMetadata


class ListFolderInput(BaseModel):
    """Input model for list_folder tool."""

    model_config = ConfigDict(extra="forbid")

    dataset: str = Field(
        ...,
        description="SharePoint site address.",
        examples=["https://hearthlinegoods.sharepoint.com/sites/documents"],
    )
    id: str = Field(
        ...,
        description="Unique identifier of the folder to list.",
        examples=["01FOLDERZYX321"],
    )


class ListFolderOutput(BaseModel):
    """Output model for list_folder tool."""

    model_config = ConfigDict(extra="forbid")

    response: List[BlobMetadata] = Field(
        ...,
        description="Array of BlobMetadata objects representing each file/folder in the target folder.",
    )


class ListFolderTool(Tool):
    """Tool for listing files contained in a SharePoint folder."""

    @property
    def name(self) -> str:
        return "list_folder"

    @property
    def description(self) -> str:
        return "Retrieves all files and subfolders contained within a specified SharePoint folder using its identifier."

    @property
    def request_model(self) -> Type[BaseModel]:
        return ListFolderInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return ListFolderOutput

    async def run(
        self, db: InMemoryDatabase, request: ListFolderInput
    ) -> ListFolderOutput:
        """
        Execute the list_folder tool to retrieve all files and subfolders in a specified folder.

        Args:
            db: The in-memory database instance
            request: The input parameters containing the site URL and folder ID

        Returns:
            A ListFolderOutput object containing the list of files and subfolders as BlobMetadata objects

        Raises:
            ExecutionError: If the folder does not exist
        """
        # Validate folder exists
        folder = get_folder_by_id(db, request.id)
        if not folder:
            raise Tool.ExecutionError(f"Folder not found: {request.id}")

        # Get files in the folder
        files = get_files_in_folder(db, request.id)

        # Get subfolders in the folder
        subfolders = get_subfolders(db, request.id)

        # Combine files and subfolders into a single list
        folder_contents = []

        # Add subfolders to the result
        for subfolder in subfolders:
            # Convert to BlobMetadata
            folder_contents.append(
                BlobMetadata(
                    Id=subfolder.Id,
                    Name=subfolder.Name,
                    DisplayName=subfolder.DisplayName,
                    Path=subfolder.Path,
                    LastModified=subfolder.LastModified,
                    Size=subfolder.Size,
                    MediaType=subfolder.MediaType,
                    IsFolder=True,
                    ETag=subfolder.ETag,
                    FileLocator=subfolder.FileLocator,
                )
            )

        # Add files to the result
        for file in files:
            # Convert to BlobMetadata
            folder_contents.append(
                BlobMetadata(
                    Id=file.Id,
                    Name=file.Name,
                    DisplayName=file.DisplayName,
                    Path=file.Path,
                    LastModified=file.LastModified,
                    Size=file.Size,
                    MediaType=file.MediaType,
                    IsFolder=False,
                    ETag=file.ETag,
                    FileLocator=file.FileLocator,
                )
            )

        return ListFolderOutput(response=folder_contents)