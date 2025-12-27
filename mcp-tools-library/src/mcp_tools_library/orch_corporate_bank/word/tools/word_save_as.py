"""Implementation of the Word_save_as tool."""

from typing import Type

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase
from pydantic import BaseModel, ConfigDict, Field

from mcp_tools_library.orch_corporate_bank.sharepoint.db_operations import (
    get_file_by_path,
    update_file,
)
from mcp_tools_library.orch_corporate_bank.sharepoint.models import File, Folder
from mcp_tools_library.orch_corporate_bank.sharepoint.utils import (
    generate_etag,
    get_fixed_timestamp,
)
from mcp_tools_library.orch_corporate_bank.word.models import WordDocument
from mcp_tools_library.orch_corporate_bank.word.utils import validate_file_path


class WordSaveAsInput(BaseModel):
    """Input model for Word_save_as tool."""

    model_config = ConfigDict(extra="forbid")

    file: WordDocument = Field(
        ...,
        description="The document object to save (typically from Word_form_fill or Word_template_fill output).",
        examples=[
            {
                "file_path": "Templates/Account Opening Form Template.docx",
                "content": "Client: TechCorp Industries Inc.",
                "status": "filled",
            }
        ],
    )
    file_path: str = Field(
        ...,
        description="Destination path where the document should be saved in SharePoint.",
        examples=["Sharepoint RM Library/Clients/TechCorp/Account Opening Form - TechCorp.docx"],
    )


class WordSaveAsOutput(BaseModel):
    """Output model for Word_save_as tool."""

    model_config = ConfigDict(extra="forbid")

    saved_path: str = Field(
        ...,
        description="The path where the document was saved.",
        examples=["Sharepoint RM Library/Clients/TechCorp/Account Opening Form - TechCorp.docx"],
    )
    success: bool = Field(
        ...,
        description="Whether the save operation was successful.",
        examples=[True],
    )


class WordSaveAsTool(Tool):
    """Tool for saving a Word document to a specified path in SharePoint."""

    @property
    def name(self) -> str:
        return "save_as"

    @property
    def description(self) -> str:
        return (
            "Saves an in-memory or filled Word document to a new location in SharePoint. "
            "Used after filling forms or templates to persist the document in the appropriate "
            "client folder or archive location. Updates existing files or creates new ones as needed."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return WordSaveAsInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return WordSaveAsOutput

    async def run(
        self, db: InMemoryDatabase, request: WordSaveAsInput
    ) -> WordSaveAsOutput:
        """
        Execute the Word_save_as tool to save a document to SharePoint.

        Args:
            db: The in-memory database instance
            request: The input parameters containing document and destination path

        Returns:
            A WordSaveAsOutput object with save status and path

        Raises:
            ExecutionError: If the save operation fails
        """
        # Validate destination path
        try:
            validate_file_path(request.file_path)
        except ValueError as e:
            raise Tool.ExecutionError(f"Invalid destination path: {str(e)}")

        # Try to find existing file at destination path
        existing_file = get_file_by_path(db, request.file_path)

        try:
            if existing_file:
                # Update existing file
                now = get_fixed_timestamp()
                content_size = len(request.file.content.encode('utf-8'))
                
                updates = {
                    "Content": request.file.content,
                    "Size": content_size,
                    "LastModified": now,
                    "ETag": generate_etag(),
                }
                
                updated_file = update_file(db, existing_file.Id, updates)
                if not updated_file:
                    raise Tool.ExecutionError(
                        f"Failed to update file at {request.file_path}"
                    )
            else:
                # Create new file
                # Extract folder and filename from path
                path_parts = request.file_path.rsplit('/', 1)
                if len(path_parts) == 2:
                    folder_path, filename = path_parts
                else:
                    folder_path = ""
                    filename = path_parts[0]
                
                # Find parent folder
                parent_folder = None
                all_folders = db.get_all(Folder)
                for folder in all_folders:
                    if folder.Path == folder_path:
                        parent_folder = folder
                        break
                
                # If no parent folder specified or found, use root folder
                if not parent_folder and folder_path:
                    # Try to find root folder
                    for folder in all_folders:
                        if folder.parent_id is None:
                            parent_folder = folder
                            break
                
                if not parent_folder:
                    raise Tool.ExecutionError(f"Parent folder not found: {folder_path}")
                
                folder_id = parent_folder.Id
                site_id = parent_folder.site_id
                
                # Create new file record
                now = get_fixed_timestamp()
                content_size = len(request.file.content.encode('utf-8'))
                
                # Generate new file ID
                max_id = 0
                for file in db.get_all(File):
                    if not file.IsFolder and file.ItemId and file.ItemId > max_id:
                        max_id = file.ItemId
                new_item_id = max_id + 1
                
                # Determine media type
                media_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                
                new_file = File(
                    Id=f"FILE_{new_item_id:04d}",
                    ItemId=new_item_id,
                    Name=filename,
                    DisplayName=filename.rsplit('.', 1)[0] if '.' in filename else filename,
                    Path=request.file_path,
                    LastModified=now,
                    Size=content_size,
                    MediaType=media_type,
                    IsFolder=False,
                    ETag=generate_etag(),
                    FileLocator=None,
                    site_id=site_id,
                    folder_id=folder_id,
                    Content=request.file.content,
                )
                
                db.create(new_file)

            return WordSaveAsOutput(
                saved_path=request.file_path,
                success=True,
            )

        except Tool.ExecutionError:
            raise
        except Exception as e:
            raise Tool.ExecutionError(f"Failed to save document: {str(e)}")