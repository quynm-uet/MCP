"""Implementation of the create_new_folder tool for SharePoint MCP server."""

from datetime import datetime
from typing import Optional, Type

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase
from pydantic import BaseModel, ConfigDict, Field

from mcp_tools_library.internal_retail.sharepoint.db_operations import add_folder, get_list_by_name, get_site_by_url
from mcp_tools_library.internal_retail.sharepoint.models import Folder
from mcp_tools_library.internal_retail.sharepoint.utils import generate_etag, generate_folder_id


class CreateNewFolderInput(BaseModel):
    """Input model for create_new_folder tool."""

    model_config = ConfigDict(extra="forbid")

    dataset: str = Field(
        ...,
        description="The SharePoint site address where the folder will be created.",
        examples=["https://contoso.sharepoint.com/sites/documents"],
    )
    table: str = Field(
        ..., description="The list or library name.", examples=["Shared Documents"]
    )
    path: str = Field(
        ...,
        description="The relative folder path to create within the library.",
        examples=["2024/Q2/Finance"],
    )
    view: Optional[str] = Field(
        None,
        description="View name to limit columns by view (optional).",
        examples=["Default"],
    )


class CreateNewFolderOutput(BaseModel):
    """Output model for create_new_folder tool."""

    model_config = ConfigDict(extra="forbid")

    Id: str = Field(..., description="Unique identifier for the folder")
    Name: str = Field(..., description="Name of the folder")
    DisplayName: str = Field(..., description="Display name of the folder")
    Path: str = Field(..., description="Full path to the folder")
    LastModified: str = Field(..., description="Last modification timestamp")
    IsFolder: bool = Field(..., description="Indicates this is a folder")
    MediaType: str = Field(..., description="Media type of the item")
    parent_id: Optional[str] = Field(
        None, description="ID of the parent folder, if any"
    )


class CreateNewFolderTool(Tool):
    """Tool for creating a new folder or folder path in SharePoint."""

    @property
    def name(self) -> str:
        return "create_new_folder"

    @property
    def description(self) -> str:
        return "Creates a new folder or folder path in SharePoint."

    @property
    def request_model(self) -> Type[BaseModel]:
        return CreateNewFolderInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return CreateNewFolderOutput

    async def run(
        self, db: InMemoryDatabase, request: CreateNewFolderInput
    ) -> CreateNewFolderOutput:
        """
        Execute the create_new_folder tool to create a new folder or folder path.

        Args:
            db: The in-memory database instance
            request: The input parameters containing site URL, list name, and folder path

        Returns:
            An empty CreateNewFolderOutput object

        Raises:
            Exception: If the site or list does not exist, or if folder creation fails
        """
        # Validate site exists
        site = get_site_by_url(db, request.dataset)
        if not site:
            raise Tool.ExecutionError(f"Site not found: {request.dataset}")

        # Validate list exists
        list_obj = get_list_by_name(db, request.dataset, request.table)
        if not list_obj:
            raise Tool.ExecutionError(f"List not found: {request.table}")

        # Split the path into parts to create each level if needed
        path_parts = request.path.strip("/").split("/")

        # Track the current path as we build it
        current_path = ""
        parent_id: Optional[str] = None

        # Create each folder in the path if it doesn't exist
        created_folder: Optional[Folder] = None
        for i, folder_name in enumerate(path_parts):
            if not folder_name:  # Skip empty parts
                continue

            # Update the current path
            if current_path:
                current_path = f"{current_path}/{folder_name}"
            else:
                current_path = folder_name

            # Get the full path with library name
            full_path = f"{request.table}/{current_path}"

            # Check if this folder already exists in our database
            folders = db.get_all(Folder)
            existing_folder = next(
                (
                    folder
                    for folder in folders
                    if folder.site_id == site.id and folder.Path == full_path
                ),
                None,
            )

            if existing_folder:
                # If folder exists, use it as parent for next level
                parent_id = existing_folder.Id
                created_folder = existing_folder

            else:
                # Create a new folder with a sequential ID
                existing_folders = {f.Id: f for f in folders}
                folder_id = generate_folder_id(existing_folders)
                now = datetime.now().isoformat()

                new_folder = Folder(
                    Id=folder_id,
                    Name=folder_name,
                    DisplayName=folder_name,
                    Path=full_path,
                    LastModified=now,
                    Size=0,
                    MediaType="application/vnd.ms-folder",
                    IsFolder=True,
                    ETag=generate_etag(),
                    FileLocator=None,
                    site_id=site.id,
                    parent_id=parent_id,
                )

                # Add the folder to the database
                add_folder(db, new_folder)

                # Update parent_id for next iteration
                parent_id = folder_id
                created_folder = new_folder

        # Get the final folder (created or existing at the end of the path)
        final_path = f"{request.table}/{current_path}"
        folders = db.get_all(Folder)
        final_folder = next(
            (
                folder
                for folder in folders
                if folder.site_id == site.id and folder.Path == final_path
            ),
            None,
        )

        if not final_folder:
            raise Tool.ExecutionError(f"Failed to create or find folder: {final_path}")

        # Return folder details
        return CreateNewFolderOutput(
            Id=final_folder.Id,
            Name=final_folder.Name,
            DisplayName=final_folder.DisplayName,
            Path=final_folder.Path,
            LastModified=final_folder.LastModified,
            IsFolder=final_folder.IsFolder,
            MediaType=final_folder.MediaType,
            parent_id=final_folder.parent_id,
        )
