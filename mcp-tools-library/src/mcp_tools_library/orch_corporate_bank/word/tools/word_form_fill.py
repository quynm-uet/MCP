"""Implementation of the Word_form_fill tool."""

from typing import Dict, Type

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase
from pydantic import BaseModel, ConfigDict, Field

from mcp_tools_library.orch_corporate_bank.sharepoint.models import File
from mcp_tools_library.orch_corporate_bank.word.models import WordDocument
from mcp_tools_library.orch_corporate_bank.word.utils import replace_placeholders, validate_file_path


class WordFormFillInput(BaseModel):
    """Input model for Word_form_fill tool."""

    model_config = ConfigDict(extra="forbid")

    template_path: str = Field(
        ...,
        description="Path to the Word template file in SharePoint.",
        examples=["Templates/Account Opening Form Template.docx"],
    )
    fields: Dict[str, str] = Field(
        ...,
        description="Key-value pairs where keys are field/placeholder names and values are the content to insert.",
        examples=[
            {
                "Legal Name": "TechCorp Industries Inc.",
                "Main Segment": "Technology",
                "Country of Domicile": "US",
                "Primary RM": "John Smith",
                "Director": "Jane Doe",
                "KYC Status": "Approved",
                "Date": "2025-12-07",
            }
        ],
    )


class WordFormFillOutput(BaseModel):
    """Output model for Word_form_fill tool."""

    model_config = ConfigDict(extra="forbid")

    filled_document: WordDocument = Field(
        ...,
        description="The filled document object, ready for saving.",
        examples=[
            {
                "file_path": "Templates/Account Opening Form Template.docx",
                "content": "Client: TechCorp Industries Inc.",
                "status": "filled",
            }
        ],
    )


class WordFormFillTool(Tool):
    """Tool for filling form fields or placeholders in a Word document template."""

    @property
    def name(self) -> str:
        return "form_fill"

    @property
    def description(self) -> str:
        return (
            "Populates specified fields/placeholders in a Word document template with provided values. "
            "Commonly used for filling account opening forms, client intake forms, and standardized "
            "templates with dynamic data from CRM or other sources. Replaces {{field_name}} placeholders "
            "with actual values."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return WordFormFillInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return WordFormFillOutput

    async def run(
        self, db: InMemoryDatabase, request: WordFormFillInput
    ) -> WordFormFillOutput:
        """
        Execute the Word_form_fill tool to fill template fields.

        Args:
            db: The in-memory database instance
            request: The input parameters containing template path and field values

        Returns:
            A WordFormFillOutput object with the filled document

        Raises:
            ExecutionError: If the template does not exist or cannot be processed
        """
        # Validate template path
        try:
            validate_file_path(request.template_path)
        except ValueError as e:
            raise Tool.ExecutionError(f"Invalid template path: {str(e)}")

        # Find template file in SharePoint by path
        template_file = None
        all_files = db.get_all(File)
        for file in all_files:
            if file.Path == request.template_path and not file.IsFolder:
                template_file = file
                break

        if not template_file:
            raise Tool.ExecutionError(
                f"Template file not found: {request.template_path}"
            )

        # Get template content (stored as text in orch_corporate_bank)
        template_content = template_file.Content
        if template_content is None:
            raise Tool.ExecutionError(
                f"Template content not available: {request.template_path}"
            )

        # Replace placeholders with field values
        try:
            filled_content = replace_placeholders(template_content, request.fields)
        except Exception as e:
            raise Tool.ExecutionError(f"Failed to fill template fields: {str(e)}")

        # Create and return filled document object (not saved yet)
        filled_document = WordDocument(
            file_path=request.template_path,
            content=filled_content,
            status="filled",
        )

        return WordFormFillOutput(filled_document=filled_document)