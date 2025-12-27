"""Implementation of the update_file tool for SharePoint MCP server."""

from datetime import datetime
from typing import Type

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase
from pydantic import BaseModel, ConfigDict, Field

from mcp_tools_library.internal_retail.sharepoint.db_operations import get_file_by_id, get_site_by_url, update_file
from mcp_tools_library.internal_retail.sharepoint.models import BlobMetadataResponse
from mcp_tools_library.internal_retail.sharepoint.utils import generate_etag


class UpdateFileInput(BaseModel):
    """Input model for update_file tool."""

    model_config = ConfigDict(extra="forbid")

    dataset: str = Field(
        ...,
        description="The SharePoint site address.",
        examples=["https://contoso.sharepoint.com/sites/documents"],
    )
    id: str = Field(
        ...,
        description="Unique identifier of the file to update.",
        examples=["01ZXY123456789"],
    )
    body: str = Field(
        ...,
        description="The base64 encoded content of the file to upload. Must be encoded to base64 before calling.",
        examples=["UEsDBBQABgAIAAAAIQ..."],
    )


class UpdateFileTool(Tool):
    """Tool for updating the contents of an existing file in SharePoint."""

    @property
    def name(self) -> str:
        return "update_file"

    @property
    def description(self) -> str:
        return "Updates the contents of an existing file in SharePoint."

    @property
    def request_model(self) -> Type[BaseModel]:
        return UpdateFileInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return BlobMetadataResponse

    async def run(
        self, db: InMemoryDatabase, request: UpdateFileInput
    ) -> BlobMetadataResponse:
        """
        Execute the update_file tool to update an existing file's content.

        Args:
            db: The in-memory database instance
            request: The input parameters containing the file ID and new content

        Returns:
            A BlobMetadataResponse object with the updated file metadata

        Raises:
            Exception: If the site does not exist, the file does not exist,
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

        # Calculate file size (approximation based on base64 content)
        content_size = len(request.body) * 3 // 4  # Rough estimate for base64

        # Update the file with new content and metadata
        now = datetime.now().isoformat()

        updates = {
            "Content": request.body,
            "Size": content_size,
            "LastModified": now,
            "ETag": generate_etag(),  # Generate a new sequential ETag
        }

        updated_file = update_file(db, request.id, updates)
        if not updated_file:
            raise Tool.ExecutionError(f"Failed to update file with ID {request.id}")

        # Convert to output model
        return BlobMetadataResponse(
            Id=updated_file.Id,
            Name=updated_file.Name,
            DisplayName=updated_file.DisplayName,
            Path=updated_file.Path,
            LastModified=updated_file.LastModified,
            Size=updated_file.Size,
            MediaType=updated_file.MediaType,
            IsFolder=updated_file.IsFolder,
            ETag=updated_file.ETag,
            FileLocator=updated_file.FileLocator,
        )
