"""Data models for file conversion tools."""

from pydantic import BaseModel, ConfigDict, Field


class DecodeBase64Input(BaseModel):
    """Input model for decode_base64_to_text tool."""

    model_config = ConfigDict(extra="forbid")

    encoded_content: str = Field(
        ...,
        description="Base64-encoded file content to decode to text. Typically obtained from SharePoint files.",
        examples=["VGhpcyBpcyBhIHRlc3QgZmlsZSBjb250ZW50"],
    )


class DecodeBase64Output(BaseModel):
    """Output model for decode_base64_to_text tool."""

    model_config = ConfigDict(extra="forbid")

    decoded_text: str = Field(
        ...,
        description="Decoded text content from the base64-encoded input.",
        examples=["This is a test file content"],
    )
    original_size_bytes: int = Field(
        ...,
        description="Size of the encoded content in bytes.",
        examples=[1024],
    )
    decoded_size_bytes: int = Field(
        ...,
        description="Size of the decoded content in bytes.",
        examples=[768],
    )


class EncodeTextToBase64Input(BaseModel):
    """Input model for encode_text_to_base64 tool."""

    model_config = ConfigDict(extra="forbid")

    text_content: str = Field(
        ...,
        description="Text content to encode to base64 format. Useful for preparing files for SharePoint upload.",
        examples=["This is a test file content"],
    )


class EncodeTextToBase64Output(BaseModel):
    """Output model for encode_text_to_base64 tool."""

    model_config = ConfigDict(extra="forbid")

    encoded_content: str = Field(
        ...,
        description="Base64-encoded content ready for SharePoint file operations.",
        examples=["VGhpcyBpcyBhIHRlc3QgZmlsZSBjb250ZW50"],
    )
    original_size_bytes: int = Field(
        ...,
        description="Size of the original text content in bytes.",
        examples=[768],
    )
    encoded_size_bytes: int = Field(
        ...,
        description="Size of the encoded content in bytes.",
        examples=[1024],
    )

