"""Implementation of the create_file tool for SharePoint MCP server."""

import os
from datetime import datetime
from typing import Type

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase
from pydantic import BaseModel, ConfigDict, Field

from mcp_tools_library.internal_retail.sharepoint.db_operations import add_file, get_folder_by_path, get_site_by_url
from mcp_tools_library.internal_retail.sharepoint.models import File, SPBlobMetadataResponse
from mcp_tools_library.internal_retail.sharepoint.utils import generate_etag, generate_file_id


class CreateFileInput(BaseModel):
    """Input model for create_file tool."""

    model_config = ConfigDict(extra="forbid")

    dataset: str = Field(
        ...,
        description="The SharePoint site address where the file will be uploaded.",
        examples=["https://contoso.sharepoint.com/sites/documents"],
    )
    folderPath: str = Field(
        ...,
        description="Must start with an existing library. Specifies the folder path within the site.",
        examples=["Shared Documents/HR"],
    )
    name: str = Field(
        ..., description="The name of the file to upload.", examples=["Resume.pdf"]
    )
    body: str = Field(
        ...,
        description="Content of the file. Should be base64 encoded string representing file binary.",
        examples=["UEsDBBQABgAIAAAAIQC..."],
    )


class CreateFileTool(Tool):
    """Tool for uploading a new file to a SharePoint site library."""

    @property
    def name(self) -> str:
        return "create_file"

    @property
    def description(self) -> str:
        return "Uploads a new file to a SharePoint site library."

    @property
    def request_model(self) -> Type[BaseModel]:
        return CreateFileInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return SPBlobMetadataResponse

    async def run(
        self, db: InMemoryDatabase, request: CreateFileInput
    ) -> SPBlobMetadataResponse:
        """
        Execute the create_file tool to upload a new file to SharePoint.

        Args:
            db: The in-memory database instance
            request: The input parameters containing file data

        Returns:
            An SPBlobMetadataResponse object with the created file metadata

        Raises:
            Exception: If the site does not exist, the folder path is invalid, or file creation fails
        """
        # Validate site exists
        site = get_site_by_url(db, request.dataset)
        if not site:
            raise Tool.ExecutionError(f"Site not found: {request.dataset}")

        # Parse folder path
        path_parts = request.folderPath.strip("/").split("/")
        if not path_parts:
            raise Tool.ExecutionError("Invalid folder path")

        # Check if the folder path exists
        folder = get_folder_by_path(db, request.dataset, request.folderPath)
        if not folder:
            raise Tool.ExecutionError(f"Folder path not found: {request.folderPath}")

        # Check if a file with the same name already exists in this folder
        from mcp_tools_library.internal_retail.sharepoint.models import File as SPFile
        files = db.get_all(SPFile)
        file_path = f"{request.folderPath}/{request.name}"

        existing_file = next(
            (
                file_item
                for file_item in files
                if file_item.site_id == site.id and file_item.Path == file_path
            ),
            None,
        )

        if existing_file:
            raise Tool.ExecutionError(
                f"File with name '{request.name}' already exists in folder '{request.folderPath}'"
            )

        # Generate a sequential file ID and metadata
        existing_files = {f.Id: f for f in files}
        file_id = generate_file_id(existing_files)
        now = datetime.now().isoformat()

        # Determine media type based on file extension
        _, file_ext = os.path.splitext(request.name)
        media_type = self._get_media_type(file_ext)

        # Calculate file size (approximation based on base64 content)
        # In a real implementation, we would decode and get actual size
        content_size = len(request.body) * 3 // 4  # Rough estimate for base64

        # Create the new file object
        new_file = File(
            Id=file_id,
            ItemId=self._get_next_item_id(db),
            Name=request.name,
            DisplayName=os.path.splitext(request.name)[0],  # Remove extension for display name
            Path=file_path,
            LastModified=now,
            Size=content_size,
            MediaType=media_type,
            IsFolder=False,
            ETag=generate_etag(),
            FileLocator=None,
            site_id=site.id,
            folder_id=folder.Id,
            Content=request.body,
        )

        # Add the file to the database
        added_file = add_file(db, new_file)

        # Convert to output model
        return SPBlobMetadataResponse(
            ItemId=added_file.ItemId,
            Id=added_file.Id,
            Name=added_file.Name,
            DisplayName=added_file.DisplayName,
            Path=added_file.Path,
            LastModified=added_file.LastModified,
            Size=added_file.Size,
            MediaType=added_file.MediaType,
            IsFolder=added_file.IsFolder,
            ETag=added_file.ETag,
            FileLocator=added_file.FileLocator,
        )

    def _get_media_type(self, file_ext: str) -> str:
        """Get the media type based on file extension."""
        media_types = {
            ".pdf": "application/pdf",
            ".doc": "application/msword",
            ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            ".xls": "application/vnd.ms-excel",
            ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            ".ppt": "application/vnd.ms-powerpoint",
            ".pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
            ".txt": "text/plain",
            ".html": "text/html",
            ".htm": "text/html",
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".png": "image/png",
            ".gif": "image/gif",
            ".zip": "application/zip",
        }

        return media_types.get(file_ext.lower(), "application/octet-stream")

    def _get_next_item_id(self, db: InMemoryDatabase) -> int:
        """Get the next available item ID."""
        from mcp_tools_library.internal_retail.sharepoint.models import File as SPFile
        files = db.get_all(SPFile)
        if not files:
            return 1

        item_ids = [
            file_item.ItemId or 0
            for file_item in files
            if file_item.ItemId is not None
        ]
        return max(item_ids, default=0) + 1
