"""Implementation of the decode_base64_to_text tool for converting SharePoint file content."""

import base64
from typing import Type

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase
from pydantic import BaseModel

from ..models import DecodeBase64Input, DecodeBase64Output


class DecodeBase64ToTextTool(Tool):
    """
    Tool for decoding base64-encoded content to text.
    
    This tool is specifically designed for converting base64-encoded SharePoint file
    content (obtained via get_file_content) into readable text format. It handles the
    decoding process and provides size information for both encoded and decoded content.
    """

    @property
    def name(self) -> str:
        return "decode_base64_to_text"

    @property
    def description(self) -> str:
        return (
            "Decodes base64-encoded content to readable text. "
            "Use this tool to convert SharePoint file content obtained from get_file_content "
            "into human-readable text format."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return DecodeBase64Input

    @property
    def output_model(self) -> Type[BaseModel]:
        return DecodeBase64Output

    async def run(
        self, db: InMemoryDatabase, request: DecodeBase64Input
    ) -> DecodeBase64Output:
        """
        Execute the decode_base64_to_text tool to convert base64 content to text.

        Args:
            db: The in-memory database instance (not used in this tool)
            request: The input parameters with base64-encoded content

        Returns:
            A DecodeBase64Output object containing the decoded text and size information

        Raises:
            ExecutionError: If the base64 content is invalid or cannot be decoded
        """
        try:
            # Get the encoded content
            encoded_content = request.encoded_content
            
            # Allow empty content (empty files are valid)
            if not encoded_content:
                # Empty base64 string decodes to empty bytes
                return DecodeBase64Output(
                    decoded_text="",
                    original_size_bytes=0,
                    decoded_size_bytes=0,
                )
            
            # Calculate original size
            original_size = len(encoded_content.encode('utf-8'))
            
            # Decode from base64
            try:
                decoded_bytes = base64.b64decode(encoded_content)
            except Exception as e:
                raise Tool.ExecutionError(
                    f"Failed to decode base64 content. The content may be invalid or corrupted: {str(e)}"
                )
            
            # Convert bytes to text (UTF-8)
            try:
                decoded_text = decoded_bytes.decode('utf-8')
            except UnicodeDecodeError:
                # If UTF-8 fails, try with latin-1 as fallback
                try:
                    decoded_text = decoded_bytes.decode('latin-1')
                except Exception as e:
                    raise Tool.ExecutionError(
                        f"Failed to decode content as text. The file may be binary: {str(e)}"
                    )
            
            # Calculate decoded size
            decoded_size = len(decoded_bytes)
            
            return DecodeBase64Output(
                decoded_text=decoded_text,
                original_size_bytes=original_size,
                decoded_size_bytes=decoded_size,
            )
            
        except Tool.ExecutionError:
            # Re-raise our own execution errors
            raise
        except Exception as e:
            # Catch any unexpected errors
            raise Tool.ExecutionError(
                f"Unexpected error during base64 decoding: {str(e)}"
            )