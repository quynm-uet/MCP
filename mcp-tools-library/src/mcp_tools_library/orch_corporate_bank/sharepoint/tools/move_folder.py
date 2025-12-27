"""Implementation of the move_folder tool for SharePoint MCP server."""

from typing import Dict, Optional, Set, Type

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


class MoveFolderInput(BaseModel):
    """Input model for move_folder tool."""

    model_config = ConfigDict(extra="forbid")

    dataset: str = Field(
        ...,
        description="SharePoint site address of the source.",
        examples=["https://hearthlinegoods.sharepoint.com/sites/source"],
    )
    sourceFolderId: str = Field(
        ...,
        description="File Identifier of the folder to move.",
        examples=["01MOVEFOLDER98765"],
    )
    destinationDataset: str = Field(
        ...,
        description="SharePoint site address of the destination.",
        examples=["https://hearthlinegoods.sharepoint.com/sites/destination"],
    )
    destinationFolderPath: str = Field(
        ...,
        description="Destination folder path.",
        examples=["Shared Documents/Archive/2024"],
    )
    nameConflictBehavior: int = Field(
        ...,
        description="Behavior if another folder exists at the destination.",
        examples=[2],
    )
    name: Optional[str] = Field(
        None,
        description="New name for the moved folder. If not provided, the original folder name will be used.",
        examples=["Reports_Moved"],
    )


class MoveFolderOutput(BaseModel):
    """Output model for move_folder tool."""

    model_config = ConfigDict(extra="forbid")

    ItemId: Optional[int] = Field(
        None,
        description="The value for retrieving or updating folder properties.",
        examples=[98612],
    )
    Id: str = Field(
        ..., description="Unique id of the moved folder.", examples=["01MOVEFOLDERNEW"]
    )
    Name: str = Field(..., description="Name of the moved folder.", examples=["2024"])
    DisplayName: str = Field(
        ..., description="Display name of the folder.", examples=["2024"]
    )
    Path: str = Field(
        ...,
        description="Path to the moved folder.",
        examples=["Shared Documents/Archive/2024"],
    )
    LastModified: str = Field(
        ..., description="Last modified date/time.", examples=["2024-06-02T08:12:35Z"]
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


class MoveFolderTool(Tool):
    """Tool for moving a folder and its contents to a different location in SharePoint."""

    @property
    def name(self) -> str:
        return "move_folder"

    @property
    def description(self) -> str:
        return "Moves a folder, including all its content, from a source SharePoint site and folder to a new destination site and folder."

    @property
    def request_model(self) -> Type[BaseModel]:
        return MoveFolderInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return MoveFolderOutput

    async def run(
        self, db: InMemoryDatabase, request: MoveFolderInput
    ) -> MoveFolderOutput:
        """
        Execute the move_folder tool to move a folder and its contents to a different location.

        Args:
            db: The in-memory database instance
            request: The input parameters containing the source folder ID, destination folder path, and conflict behavior

        Returns:
            A MoveFolderOutput object containing metadata of the moved folder

        Raises:
            Exception: If the source folder does not exist, the target folder does not exist,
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

        # Check if trying to move folder into itself
        if source_folder.Id == target_folder.Id:
            raise Tool.ExecutionError("Cannot move a folder into itself")

        # Check if trying to move folder into one of its subfolders
        if await self._is_subfolder(db, source_folder.Id, target_folder.Id):
            raise Tool.ExecutionError(
                "Cannot move a folder into one of its own subfolders"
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

        # Track all folders and files to delete
        folders_to_delete: Set[str] = {source_folder.Id}
        files_to_delete: Set[str] = set()

        # Copy all subfolders and files recursively
        await self._copy_folder_contents(
            db,
            source_folder.Id,
            new_folder_id,
            folder_id_mapping,
            target_site.id,
            folders_to_delete,
            files_to_delete,
        )

        # Delete the original folders and files
        await self._delete_original_items(db, folders_to_delete, files_to_delete)

        # Return the output
        return MoveFolderOutput(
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
        folders_to_delete: Set[str],
        files_to_delete: Set[str],
    ) -> None:
        """
        Recursively copy the contents of a folder to another folder.

        Args:
            db: The in-memory database instance
            source_folder_id: ID of the source folder
            target_folder_id: ID of the target folder
            folder_id_mapping: Mapping of original folder IDs to new folder IDs
            site_id: ID of the site
            folders_to_delete: Set of folder IDs to delete after copying
            files_to_delete: Set of file IDs to delete after copying
        """
        # Copy all subfolders first
        subfolders = get_subfolders(db, source_folder_id)

        # Get the parent folder to determine the new folder's path
        target_folder = get_folder_by_id(db, target_folder_id)
        if not target_folder:
            return  # This shouldn't happen, but better safe than sorry

        for subfolder in subfolders:
            # Add this subfolder to the list of folders to delete
            folders_to_delete.add(subfolder.Id)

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
                db,
                subfolder.Id,
                new_subfolder_id,
                folder_id_mapping,
                site_id,
                folders_to_delete,
                files_to_delete,
            )

        # Copy all files in this folder
        files = get_files_in_folder(db, source_folder_id)

        for file in files:
            # Add this file to the list of files to delete
            files_to_delete.add(file.Id)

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

    async def _delete_original_items(
        self,
        db: InMemoryDatabase,
        folders_to_delete: Set[str],
        files_to_delete: Set[str],
    ) -> None:
        """
        Delete the original folders and files.

        Args:
            db: The in-memory database instance
            folders_to_delete: Set of folder IDs to delete
            files_to_delete: Set of file IDs to delete
        """
        # Delete the original files
        for file_id in files_to_delete:
            file = db.get_by_id(File, file_id)
            if file:
                db.delete(file)

        # Delete the original folders
        for folder_id in folders_to_delete:
            folder = db.get_by_id(Folder, folder_id)
            if folder:
                db.delete(folder)

    async def _is_subfolder(
        self, db: InMemoryDatabase, parent_folder_id: str, potential_child_id: str
    ) -> bool:
        """
        Check if a folder is a subfolder of another folder.

        Args:
            db: The in-memory database instance
            parent_folder_id: ID of the potential parent folder
            potential_child_id: ID of the potential child folder

        Returns:
            True if potential_child_id is a subfolder of parent_folder_id, False otherwise
        """
        # Get all subfolders of the parent folder
        subfolders = get_subfolders(db, parent_folder_id)

        # Check if the potential child is a direct subfolder
        for subfolder in subfolders:
            if subfolder.Id == potential_child_id:
                return True

            # Recursively check the subfolder's subfolders
            if await self._is_subfolder(db, subfolder.Id, potential_child_id):
                return True

        return False
