"""Implementation of the copy_file tool for SharePoint MCP server."""

from typing import Dict, Optional, Type

from mcp_core import InMemoryDatabase, Tool, get_schema_without_refs
from pydantic import BaseModel, ConfigDict, Field

from mcp_tools_library.orch_corporate_bank.sharepoint.models import SPBlobMetadataResponse
from mcp_tools_library.orch_corporate_bank.sharepoint.utils import get_fixed_timestamp


class CopyFileInput(BaseModel):
    """Input model for copy_file tool."""

    model_config = ConfigDict(extra="forbid")

    dataset: str = Field(
        ...,
        description="The current SharePoint site address from which the file is being copied.",
        examples=["https://hearthlinegoods.sharepoint.com/sites/source"],
    )
    sourceFileId: str = Field(
        ..., description="Identifier of the file to copy.", examples=["01ABCDEF123456"]
    )
    destinationDataset: str = Field(
        ...,
        description="The SharePoint site address of the destination.",
        examples=["https://hearthlinegoods.sharepoint.com/sites/destination"],
    )
    destinationFolderPath: str = Field(
        ...,
        description="Destination folder path where the file will be copied.",
        examples=["Shared Documents/Reports/2024"],
    )
    nameConflictBehavior: int = Field(
        ...,
        description="Behavior when a file with the same name exists at the destination. Value depends on available system options.",
        examples=[1],
    )
    name: Optional[str] = Field(
        None,
        description="New name for the copied file. If not provided, the original file name will be used.",
        examples=["Document_Copy.docx"],
    )


class CopyFileOutput(BaseModel):
    """Output model for copy_file tool."""

    model_config = ConfigDict(extra="forbid")

    ItemId: Optional[int] = Field(
        None,
        description="The value that can be used to Get or Update file properties in libraries.",
        examples=[12345],
    )
    Id: str = Field(
        ...,
        description="The unique id of the copied file or folder.",
        examples=["01ABCD2345XYZ"],
    )
    Name: str = Field(
        ...,
        description="The name of the copied file or folder.",
        examples=["QuarterlyReport.pdf"],
    )
    DisplayName: str = Field(
        ...,
        description="The display name of the file or folder.",
        examples=["Quarterly Report Q1 2024"],
    )
    Path: str = Field(
        ...,
        description="The path of the copied file or folder.",
        examples=["Shared Documents/Reports/2024/QuarterlyReport.pdf"],
    )
    LastModified: str = Field(
        ...,
        description="The date and time the file or folder was last modified.",
        examples=["2024-04-15T09:30:10Z"],
    )
    Size: int = Field(
        ..., description="The size of the file in bytes.", examples=[1048576]
    )
    MediaType: str = Field(
        ..., description="The media type of the file.", examples=["application/pdf"]
    )
    IsFolder: bool = Field(
        ..., description="Indicates whether the blob is a folder.", examples=[False]
    )
    ETag: str = Field(
        ...,
        description="The ETag of the file or folder.",
        examples=['"{3D0A1234-0B16-45EA-8E9C-8A370002D9B4},1"'],
    )
    FileLocator: Optional[str] = Field(
        None, description="The filelocator of the file or folder.", examples=[None]
    )


class CopyFileTool(Tool):
    """Tool for copying a file to a different location in SharePoint."""

    @property
    def name(self) -> str:
        return "copy_file"

    @property
    def description(self) -> str:
        return "Copies a specified file to a different location in SharePoint."

    @property
    def input_schema(self) -> Dict[str, str]:
        return get_schema_without_refs(CopyFileInput)

    @property
    def output_schema(self) -> Dict[str, str]:
        return get_schema_without_refs(CopyFileOutput)

    @property
    def request_model(self) -> Type[BaseModel]:
        return CopyFileInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return CopyFileOutput

    async def run(self, db: InMemoryDatabase, request: CopyFileInput) -> CopyFileOutput:
        """Copy a file to another location within SharePoint."""
        # For this mock implementation, we'll simulate file copying
        # In a real implementation, this would validate sites, folders, and files
        
        # Simulate validation and file copying
        if not request.sourceFileId:
            raise Tool.ExecutionError("Source file ID is required")
            
        # Generate a new file with mock data for demonstration
        new_file_id = f"COPY_{request.sourceFileId}"
        file_name = request.name or "copied_file.pdf"
        
        import uuid
        
        # Create mock copied file data
        copied_file = CopyFileOutput(
            ItemId=12345,
            Id=new_file_id,
            Name=file_name,
            DisplayName=file_name.rsplit('.', 1)[0] if '.' in file_name else file_name,
            Path=f"{request.destinationFolderPath}/{file_name}",
            LastModified=get_fixed_timestamp() + "Z",
            Size=1048576,
            MediaType="application/pdf",
            IsFolder=False,
            ETag=f'"{{{str(uuid.uuid4()).upper()}}},1"',
            FileLocator=None,
        )
        
        return copied_file