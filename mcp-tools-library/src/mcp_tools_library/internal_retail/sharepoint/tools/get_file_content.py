"""Implementation of the get_file_content tool for SharePoint MCP server."""

from typing import Optional, Type

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase
from pydantic import BaseModel, ConfigDict, Field

from mcp_tools_library.internal_retail.sharepoint.db_operations import get_file_by_id, get_site_by_url
from ..file_contents import get_file_content as get_file_content_from_dict


class GetFileContentInput(BaseModel):
    """Input model for get_file_content tool."""

    model_config = ConfigDict(extra="forbid")

    dataset: str = Field(
        ...,
        description="The SharePoint site address containing the file.",
        examples=["https://contoso.sharepoint.com/sites/documents"],
    )
    id: str = Field(
        ...,
        description="Unique identifier of the file to retrieve.",
        examples=["01HGB123J56MNO"],
    )
    inferContentType: Optional[bool] = Field(
        None,
        description="If true, infers the content type based on the file extension.",
        examples=[True],
    )


class GetFileContentOutput(BaseModel):
    """Output model for get_file_content tool."""

    model_config = ConfigDict(extra="forbid")

    body: str = Field(
        ...,
        description="Base64-encoded file content. Decode to binary for use.",
        examples=["UEsDBBQABgAIAAAAIQ..."],
    )


class GetFileContentTool(Tool):
    """Tool for retrieving the content of a file from SharePoint."""

    @property
    def name(self) -> str:
        return "get_file_content"

    @property
    def description(self) -> str:
        return "Retrieves the content of a file from SharePoint."

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetFileContentInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetFileContentOutput

    async def run(
        self, db: InMemoryDatabase, request: GetFileContentInput
    ) -> GetFileContentOutput:
        """
        Execute the get_file_content tool to retrieve a file's content.

        Args:
            db: The in-memory database instance
            request: The input parameters with the file identifier

        Returns:
            A GetFileContentOutput object containing the file content as base64

        Raises:
            ExecutionError: If the site or file does not exist
        """
        # Validate site exists
        site = get_site_by_url(db, request.dataset)
        if not site:
            raise Tool.ExecutionError(f"Site not found: {request.dataset}")

        # Get the file by ID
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

        # Get file content from the content dictionary
        # The Content field in files.json contains an identifier like "__CONTENT__<file_id>__"
        content_identifier = file.Content or ""
        
        # Extract the file ID from the identifier and get actual content
        if content_identifier.startswith("__CONTENT__") and content_identifier.endswith("__"):
            file_id = content_identifier.replace("__CONTENT__", "").replace("__", "")
            content = get_file_content_from_dict(file_id)
        else:
            # Fallback for old format (direct content in JSON)
            content = content_identifier
        
        if not content:
            raise Tool.ExecutionError(
                f"File content not available for file with ID {request.id}"
            )

        # If inferContentType is requested, we could set appropriate headers
        # But since this is a mock implementation, we simply return the content

        return GetFileContentOutput(body=content)
