"""Implementation of the Word_template_fill tool."""

from typing import Dict, Optional, Type

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase
from pydantic import BaseModel, ConfigDict, Field

from mcp_tools_library.orch_corporate_bank.sharepoint.models import File
from mcp_tools_library.orch_corporate_bank.word.models import WordDocument
from mcp_tools_library.orch_corporate_bank.word.utils import (
    find_section,
    replace_placeholders,
    validate_file_path,
)


class WordTemplateFillInput(BaseModel):
    """Input model for Word_template_fill tool."""

    model_config = ConfigDict(extra="forbid")

    file_path: str = Field(
        ...,
        description="Path to the existing Word document file in SharePoint.",
        examples=["Templates/Client_Onboarding_Template.docx"],
    )
    section: Optional[str] = Field(
        default=None,
        description="Optional section name to fill within the document. If not provided, fills entire document.",
        examples=[None],
    )
    fields: Dict[str, str] = Field(
        ...,
        description="Key-value pairs where keys are field names and values are the content to insert.",
        examples=[
            {
                "Legal Name": "TechVision Solutions LLC",
                "Business Type": "Technology",
                "Country": "United States",
                "Contact Email": "info@techvision.com",
            }
        ],
    )


class WordTemplateFillOutput(BaseModel):
    """Output model for Word_template_fill tool."""

    model_config = ConfigDict(extra="forbid")

    filled_document: WordDocument = Field(
        ...,
        description="The filled document object.",
        examples=[
            {
                "file_path": "Templates/Client_Onboarding_Template.docx",
                "content": "CLIENT ONBOARDING FORM\n\nLegal Name: TechVision Solutions LLC\nBusiness Type: Technology\nCountry: United States\nContact Email: info@techvision.com\n\nThis template is ready for client data.",
                "status": "filled",
            }
        ],
    )


class WordTemplateFillTool(Tool):
    """Tool for filling a specific section of a Word template with structured data."""

    @property
    def name(self) -> str:
        return "template_fill"

    @property
    def description(self) -> str:
        return (
            "Populates a designated section of a Word document template with field values. "
            "Supports filling specific sections like 'Credit Memo Template' within larger documents. "
            "Used for credit memos, proposals, and multi-section documents. If no section is specified, "
            "fills placeholders in the entire document."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return WordTemplateFillInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return WordTemplateFillOutput

    async def run(
        self, db: InMemoryDatabase, request: WordTemplateFillInput
    ) -> WordTemplateFillOutput:
        """
        Execute the Word_template_fill tool to fill document section fields.

        Args:
            db: The in-memory database instance
            request: The input parameters containing file path, section, and field values

        Returns:
            A WordTemplateFillOutput object with the filled document

        Raises:
            ExecutionError: If the file does not exist, section not found, or cannot be processed
        """
        # Validate file path
        try:
            validate_file_path(request.file_path)
        except ValueError as e:
            raise Tool.ExecutionError(f"Invalid file path: {str(e)}")

        # Find document file in SharePoint by path
        document_file = None
        all_files = db.get_all(File)
        for file in all_files:
            if file.Path == request.file_path and not file.IsFolder:
                document_file = file
                break

        if not document_file:
            raise Tool.ExecutionError(f"Document file not found: {request.file_path}")

        # Get document content (stored as text in orch_corporate_bank)
        document_content = document_file.Content
        if document_content is None:
            raise Tool.ExecutionError(
                f"Document content not available: {request.file_path}"
            )

        # Determine content to fill
        if request.section:
            # Fill specific section only
            try:
                start_pos, end_pos = find_section(document_content, request.section)
                
                if start_pos == -1:
                    raise Tool.ExecutionError(
                        f"Section '{request.section}' not found in document"
                    )
                
                # Extract section content
                section_content = document_content[start_pos:end_pos]
                
                # Replace placeholders in section
                filled_section = replace_placeholders(section_content, request.fields)
                
                # Reconstruct full document with filled section
                filled_content = (
                    document_content[:start_pos]
                    + filled_section
                    + document_content[end_pos:]
                )
                
            except Tool.ExecutionError:
                raise
            except Exception as e:
                raise Tool.ExecutionError(
                    f"Failed to fill section '{request.section}': {str(e)}"
                )
        else:
            # Fill entire document
            try:
                filled_content = replace_placeholders(document_content, request.fields)
            except Exception as e:
                raise Tool.ExecutionError(f"Failed to fill document fields: {str(e)}")

        # Create and return filled document object (not saved yet)
        filled_document = WordDocument(
            file_path=request.file_path,
            content=filled_content,
            status="filled",
            section=request.section,
        )

        return WordTemplateFillOutput(filled_document=filled_document)