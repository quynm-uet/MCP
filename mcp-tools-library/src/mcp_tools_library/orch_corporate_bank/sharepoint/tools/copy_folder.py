"""Implementation of the copy_folder tool for SharePoint MCP server."""

from typing import Dict, Optional, Type

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase
from pydantic import BaseModel, ConfigDict, Field

from mcp_tools_library.orch_corporate_bank.sharepoint.db_operations import (
    get_files_in_folder,
    get_folder_by_id,
    get_folder_by_path,
    get_site_by_url,
    get_subfolders,
)
from mcp_tools_library.orch_corporate_bank.sharepoint.models import File, Folder
from mcp_tools_library.orch_corporate_bank.sharepoint.utils import generate_etag, generate_file_id, generate_folder_id


class CopyFolderInput(BaseModel):
    """Input model for copy_folder tool."""

    model_config = ConfigDict(extra="forbid")

    dataset: str = Field(
        ...,
        description="SharePoint site address of the source.",
        examples=["https://hearthlinegoods.sharepoint.com/sites/source"],
    )
    sourceFolderId: str = Field(
        ...,
        description="File Identifier of the folder to copy.",
        examples=["01ABCDFOLDER98765"],
    )
    destinationDataset: str = Field(
        ...,
        description="SharePoint site address of the destination.",
        examples=["https://hearthlinegoods.sharepoint.com/sites/destination"],
    )
    destinationFolderPath: str = Field(
        ...,
        description="Destination folder path.",
        examples=["Shared Documents/Projects/2024"],
    )
    nameConflictBehavior: int = Field(
        ...,
        description="Behavior if another folder exists at the destination.",
        examples=[1],
    )
    name: Optional[str] = Field(
        None,
        description="New name for the copied folder. If not provided, the original folder name will be used.",
        examples=["Reports_Copy"],
    )


class CopyFolderOutput(BaseModel):
    """Output model for copy_folder tool."""

    model_config = ConfigDict(extra="forbid")

    ItemId: Optional[int] = Field(
        None,
        description="The value for retrieving or updating folder properties.",
        examples=[56777],
    )
    Id: str = Field(
        ..., description="Unique id of the copied folder.", examples=["01FOLDERXYZ789"]
    )
    Name: str = Field(..., description="Name of the copied folder.", examples=["2024"])
    DisplayName: str = Field(
        ..., description="Display name of the folder.", examples=["2024"]
    )
    Path: str = Field(
        ...,
        description="Path to the copied folder.",
        examples=["Shared Documents/Projects/2024"],
    )
    LastModified: str = Field(
        ..., description="Last modified date/time.", examples=["2024-06-01T07:22:31Z"]
    )
    Size: int = Field(
        ..., description="Size in bytes (for a folder, typically 0).", examples=[0]
    )
    MediaType: str = Field(
        ..., description="Media type.", examples=["application/vnd.ms-folder"]
    )
    IsFolder: bool = Field(
        ..., description="Indicates if the blob is a folder.", examples=[True]
    )
    ETag: str = Field(
        ...,
        description="ETag of the folder.",
        examples=['"{E6C3345D-7F9E-4123-AF3A-DA9CBCA3F1D7},1"'],
    )
    FileLocator: Optional[str] = Field(
        None, description="Filelocator for the folder.", examples=[None]
    )


class CopyFolderTool(Tool):
    """Tool for copying a folder and its contents to a different location in SharePoint."""

    @property
    def name(self) -> str:
        return "copy_folder"

    @property
    def description(self) -> str:
        return "Copies a folder, including all subfolders and files, from a source SharePoint site and folder to a destination site and folder."

    @property
    def request_model(self) -> Type[BaseModel]:
        return CopyFolderInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return CopyFolderOutput

    async def run(
        self, db: InMemoryDatabase, request: CopyFolderInput
    ) -> CopyFolderOutput:
        """
        Execute the copy_folder tool to copy a folder and its contents to a different location.

        Args:
            db: The in-memory database instance
            request: The input parameters containing the source folder ID, destination folder path, and conflict behavior

        Returns:
            A CopyFolderOutput object containing metadata of the newly created folder copy

        Raises:
            ExecutionError: If the source folder does not exist, the target folder does not exist,
                           a folder with the same name already exists in the target folder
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

        # Validate source folder exists
        source_folder = get_folder_by_id(db, request.sourceFolderId)
        if not source_folder:
            raise Tool.ExecutionError(
                f"Source folder with ID {request.sourceFolderId} not found"
            )

        # Validate target folder exists
        target_folder = get_folder_by_path(
            db, request.destinationDataset, request.destinationFolderPath
        )
        if not target_folder:
            raise Tool.ExecutionError(
                f"Target folder not found: {request.destinationFolderPath}"
            )

        # Determine the folder name
        folder_name = request.name if request.name else source_folder.Name

        # Check for name conflicts
        folders = db.get_all(Folder)
        conflicting_folder = None
        for folder in folders:
            if folder.parent_id == target_folder.Id and folder.Name == folder_name:
                conflicting_folder = folder
                # Handle name conflict based on the nameConflictBehavior parameter
                if request.nameConflictBehavior == 1:  # Rename
                    folder_name = f"{folder_name}_copy"
                    # Keep checking until we find a unique name
                    count = 2
                    temp_name = folder_name
                    while any(
                        f.parent_id == target_folder.Id and f.Name == temp_name
                        for f in folders
                    ):
                        temp_name = f"{folder_name}_{count}"
                        count += 1
                    folder_name = temp_name
                elif request.nameConflictBehavior == 2:  # Replace
                    # Delete the conflicting folder
                    db.delete(conflicting_folder)
                else:  # Fail
                    raise Tool.ExecutionError(
                        f"A folder named '{folder_name}' already exists in the target folder"
                    )
                break

        # Create a new folder based on the source folder
        existing_folders = {f.Id: f for f in db.get_all(Folder)}
        new_folder_id = generate_folder_id(existing_folders)
        new_folder_path = f"{request.destinationFolderPath}/{folder_name}"

        new_folder = Folder(
            Id=new_folder_id,
            Name=folder_name,
            DisplayName=source_folder.DisplayName or folder_name,
            Path=new_folder_path,
            LastModified=source_folder.LastModified,
            Size=0,  # Will be updated as we add files
            MediaType="application/vnd.ms-folder",
            IsFolder=True,
            ETag=generate_etag(),
            FileLocator=None,
            site_id=target_site.id,
            parent_id=target_folder.Id,
        )

        # Add the new folder to the database
        db.create(new_folder)

        # Create a mapping of original folder IDs to new folder IDs
        folder_id_mapping = {source_folder.Id: new_folder_id}

        # Copy all subfolders and files recursively
        await self._copy_folder_contents(
            db, source_folder.Id, new_folder_id, folder_id_mapping, target_site.id
        )

        # Return the output
        return CopyFolderOutput(
            ItemId=None,  # Folders don't have ItemId
            Id=new_folder_id,
            Name=folder_name,
            DisplayName=new_folder.DisplayName,
            Path=new_folder_path,
            LastModified=new_folder.LastModified,
            Size=new_folder.Size,
            MediaType=new_folder.MediaType,
            IsFolder=True,
            ETag=new_folder.ETag,
            FileLocator=None,
        )

    async def _copy_folder_contents(
        self,
        db: InMemoryDatabase,
        source_folder_id: str,
        target_folder_id: str,
        folder_id_mapping: Dict[str, str],
        site_id: str,
    ) -> None:
        """
        Recursively copy the contents of a folder to another folder.

        Args:
            db: The in-memory database instance
            source_folder_id: ID of the source folder
            target_folder_id: ID of the target folder
            folder_id_mapping: Mapping of original folder IDs to new folder IDs
            site_id: ID of the site
        """
        # Copy all subfolders first
        subfolders = get_subfolders(db, source_folder_id)

        # Get the parent folder to determine the new folder's path
        target_folder = get_folder_by_id(db, target_folder_id)
        if not target_folder:
            return  # This shouldn't happen, but better safe than sorry

        for subfolder in subfolders:
            existing_folders = {f.Id: f for f in db.get_all(Folder)}
            new_subfolder_id = generate_folder_id(existing_folders)
            new_subfolder_path = f"{target_folder.Path}/{subfolder.Name}"

            new_subfolder = Folder(
                Id=new_subfolder_id,
                Name=subfolder.Name,
                DisplayName=subfolder.DisplayName or subfolder.Name,
                Path=new_subfolder_path,
                LastModified=subfolder.LastModified,
                Size=0,
                MediaType="application/vnd.ms-folder",
                IsFolder=True,
                ETag=generate_etag(),
                FileLocator=None,
                site_id=site_id,
                parent_id=target_folder_id,
            )

            # Add the new folder to our mapping
            folder_id_mapping[subfolder.Id] = new_subfolder_id

            # Add the new folder to the database
            db.create(new_subfolder)

            # Recursively copy contents of this subfolder
            await self._copy_folder_contents(
                db, subfolder.Id, new_subfolder_id, folder_id_mapping, site_id
            )

        # Copy all files in this folder
        files = get_files_in_folder(db, source_folder_id)

        for file in files:
            existing_files = {f.Id: f for f in db.get_all(File)}
            new_file_id = generate_file_id(existing_files)
            new_file_path = f"{target_folder.Path}/{file.Name}"

            new_file = File(
                Id=new_file_id,
                ItemId=len(db.get_all(File)) + 1,  # Simple incrementing ID for ItemId
                Name=file.Name,
                DisplayName=file.DisplayName or file.Name,
                Path=new_file_path,
                LastModified=file.LastModified,
                Size=file.Size,
                MediaType=file.MediaType,
                IsFolder=False,
                ETag=generate_etag(),
                FileLocator=None,
                site_id=site_id,
                folder_id=target_folder_id,
                Content=file.Content,
            )

            # Add the new file to the database
            db.create(new_file)