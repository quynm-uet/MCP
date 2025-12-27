"""Implementation of the move_file tool for SharePoint MCP server."""

from typing import Optional, Type

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase
from pydantic import BaseModel, ConfigDict, Field

from mcp_tools_library.orch_corporate_bank.sharepoint.db_operations import get_file_by_id, get_folder_by_path, get_site_by_url
from mcp_tools_library.orch_corporate_bank.sharepoint.models import File
from mcp_tools_library.orch_corporate_bank.sharepoint.utils import generate_etag, generate_file_id


class MoveFileInput(BaseModel):
    """Input model for move_file tool."""

    model_config = ConfigDict(extra="forbid")

    dataset: str = Field(
        ...,
        description="The current SharePoint site address.",
        examples=["https://hearthlinegoods.sharepoint.com/sites/source"],
    )
    sourceFileId: str = Field(
        ..., description="Identifier of the file to move.", examples=["01ABCDEF123456"]
    )
    destinationDataset: str = Field(
        ...,
        description="The SharePoint site address of the destination.",
        examples=["https://hearthlinegoods.sharepoint.com/sites/destination"],
    )
    destinationFolderPath: str = Field(
        ...,
        description="Destination folder path where the file will be moved.",
        examples=["Shared Documents/Completed"],
    )
    nameConflictBehavior: int = Field(
        ...,
        description="Behavior when a file with the same name exists at the destination.",
        examples=[2],
    )
    name: Optional[str] = Field(
        None,
        description="New name for the moved file. If not provided, the original file name will be used.",
        examples=["Document_Moved.docx"],
    )


class MoveFileOutput(BaseModel):
    """Output model for move_file tool."""

    model_config = ConfigDict(extra="forbid")

    ItemId: Optional[int] = Field(
        None,
        description="The value that can be used to Get or Update file properties in libraries.",
        examples=[45321],
    )
    Id: str = Field(
        ..., description="The unique id of the moved file.", examples=["01LMNOP1234UVW"]
    )
    Name: str = Field(
        ..., description="The name of the moved file.", examples=["FinalProposal.pdf"]
    )
    DisplayName: str = Field(
        ..., description="The display name of the file.", examples=["Final Proposal"]
    )
    Path: str = Field(
        ...,
        description="The path of the moved file.",
        examples=["Shared Documents/Completed/FinalProposal.pdf"],
    )
    LastModified: str = Field(
        ...,
        description="The date and time the file was last modified.",
        examples=["2024-05-01T14:33:00Z"],
    )
    Size: int = Field(
        ..., description="The size of the file in bytes.", examples=[789456]
    )
    MediaType: str = Field(
        ..., description="The media type of the file.", examples=["application/pdf"]
    )
    IsFolder: bool = Field(
        ..., description="Indicates if the item is a folder.", examples=[False]
    )
    ETag: str = Field(
        ...,
        description="The ETag of the file.",
        examples=['"{8A9F34B7-4A55-4821-8380-55585D7A303C},2"'],
    )
    FileLocator: Optional[str] = Field(
        None, description="The filelocator of the file.", examples=[None]
    )


class MoveFileTool(Tool):
    """Tool for moving a file to a new location within SharePoint."""

    @property
    def name(self) -> str:
        return "move_file"

    @property
    def description(self) -> str:
        return "Moves a file from one SharePoint site or folder to another location."

    @property
    def request_model(self) -> Type[BaseModel]:
        return MoveFileInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return MoveFileOutput

    async def run(self, db: InMemoryDatabase, request: MoveFileInput) -> MoveFileOutput:
        """
        Execute the move_file tool to move a file to a different location.

        Args:
            db: The in-memory database instance
            request: The input parameters containing the source file ID, target folder path, and new name

        Returns:
            A MoveFileOutput object containing metadata of the newly moved file

        Raises:
            ExecutionError: If the source file does not exist, the target folder does not exist,
                           a file with the same name already exists in the target folder
        """
        # Validate source site exists
        source_site = get_site_by_url(db, request.dataset)
        if not source_site:
            raise Tool.ExecutionError(f"Source site not found: {request.dataset}")

        # Determine target site
        target_site = get_site_by_url(db, request.destinationDataset)
        if not target_site:
            raise Tool.ExecutionError(
                f"Target site not found: {request.destinationDataset}"
            )

        # Validate source file exists
        source_file = get_file_by_id(db, request.sourceFileId)
        if not source_file:
            raise Tool.ExecutionError(f"File with ID {request.sourceFileId} not found")

        # Verify it's a file, not a folder
        if source_file.IsFolder:
            raise Tool.ExecutionError(
                f"Item with ID {request.sourceFileId} is a folder, not a file"
            )

        # Verify the file belongs to the specified site
        if source_file.site_id != source_site.id:
            raise Tool.ExecutionError(
                f"File with ID {request.sourceFileId} does not belong to site {request.dataset}"
            )

        # Validate target folder exists
        target_folder = get_folder_by_path(
            db, request.destinationDataset, request.destinationFolderPath
        )
        if not target_folder:
            raise Tool.ExecutionError(
                f"Target folder not found: {request.destinationFolderPath}"
            )

        # Determine the file name
        file_name = request.name if request.name else source_file.Name

        # Check for name conflicts
        files = db.get_all(File)
        conflicting_file = None
        for file in files:
            if file.folder_id == target_folder.Id and file.Name == file_name:
                conflicting_file = file
                # Handle name conflict based on the nameConflictBehavior parameter
                if request.nameConflictBehavior == 1:  # Rename
                    base_name, ext = (
                        file_name.rsplit(".", 1)
                        if "." in file_name
                        else (file_name, "")
                    )
                    file_name = (
                        f"{base_name}_copy.{ext}" if ext else f"{base_name}_copy"
                    )
                elif request.nameConflictBehavior == 2:  # Replace
                    # Delete the existing file
                    db.delete(conflicting_file)
                else:  # Fail
                    raise Tool.ExecutionError(
                        f"A file named '{file_name}' already exists in the target folder"
                    )
                break

        # Create a new file based on the source file
        files_list = [f.model_dump() for f in db.get_all(File)]
        new_file_id = generate_file_id(files_list)
        new_file_path = f"{request.destinationFolderPath}/{file_name}"

        # Get the current files count for ItemId
        current_files_count = len(db.get_all(File))

        new_file = File(
            Id=new_file_id,
            ItemId=current_files_count + 1,  # Simple incrementing ID for ItemId
            Name=file_name,
            DisplayName=source_file.DisplayName or file_name,
            Path=new_file_path,
            LastModified=source_file.LastModified,
            Size=source_file.Size,
            MediaType=source_file.MediaType,
            IsFolder=False,
            ETag=generate_etag(),
            FileLocator=None,
            site_id=target_site.id,
            folder_id=target_folder.Id,
            Content=source_file.Content,
        )

        # Delete the source file and create the new one
        db.delete(source_file)
        db.create(new_file)

        # Return the output
        return MoveFileOutput(
            ItemId=new_file.ItemId,
            Id=new_file_id,
            Name=file_name,
            DisplayName=new_file.DisplayName,
            Path=new_file_path,
            LastModified=new_file.LastModified,
            Size=new_file.Size,
            MediaType=new_file.MediaType,
            IsFolder=False,
            ETag=new_file.ETag,
            FileLocator=None,
        )