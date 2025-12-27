"""Implementation of the encode_text_to_base64 tool for preparing SharePoint file content."""

import base64
from typing import Type

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase
from pydantic import BaseModel

from ..models import EncodeTextToBase64Input, EncodeTextToBase64Output


class EncodeTextToBase64Tool(Tool):
    """
    Tool for encoding text content to base64 format.
    
    This tool is specifically designed for preparing text content to be uploaded to SharePoint.
    It converts plain text into base64-encoded format that can be used with SharePoint file
    creation and update operations. The tool provides size information for both original and
    encoded content.
    """

    @property
    def name(self) -> str:
        return "encode_text_to_base64"

    @property
    def description(self) -> str:
        return (
            "Encodes text content to base64 format. "
            "Use this tool to prepare text content for SharePoint file operations "
            "(such as create_file or update_file) that require base64-encoded input."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return EncodeTextToBase64Input

    @property
    def output_model(self) -> Type[BaseModel]:
        return EncodeTextToBase64Output

    async def run(
        self, db: InMemoryDatabase, request: EncodeTextToBase64Input
    ) -> EncodeTextToBase64Output:
        """
        Execute the encode_text_to_base64 tool to convert text to base64 format.

        Args:
            db: The in-memory database instance (not used in this tool)
            request: The input parameters with text content to encode

        Returns:
            An EncodeTextToBase64Output object containing the base64-encoded content and size information

        Raises:
            ExecutionError: If the text content is invalid or cannot be encoded
        """
        try:
            # Get the text content
            text_content = request.text_content
            
            # Allow empty content (empty files are valid)
            if not text_content:
                # Empty string encodes to empty base64 string
                return EncodeTextToBase64Output(
                    encoded_content="",
                    original_size_bytes=0,
                    encoded_size_bytes=0,
                )
            
            # Convert text to bytes (UTF-8)
            try:
                content_bytes = text_content.encode('utf-8')
            except Exception as e:
                raise Tool.ExecutionError(
                    f"Failed to encode text content to UTF-8: {str(e)}"
                )
            
            # Calculate original size
            original_size = len(content_bytes)
            
            # Encode to base64
            try:
                encoded_bytes = base64.b64encode(content_bytes)
                encoded_content = encoded_bytes.decode('ascii')
            except Exception as e:
                raise Tool.ExecutionError(
                    f"Failed to encode content to base64: {str(e)}"
                )
            
            # Calculate encoded size
            encoded_size = len(encoded_content.encode('utf-8'))
            
            return EncodeTextToBase64Output(
                encoded_content=encoded_content,
                original_size_bytes=original_size,
                encoded_size_bytes=encoded_size,
            )
            
        except Tool.ExecutionError:
            # Re-raise our own execution errors
            raise
        except Exception as e:
            # Catch any unexpected errors
            raise Tool.ExecutionError(
                f"Unexpected error during text encoding: {str(e)}"
            )