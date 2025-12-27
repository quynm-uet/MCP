"""Data models for file conversion tools."""

from pydantic import BaseModel, ConfigDict, Field


class DecodeBase64Input(BaseModel):
    """Input model for decode_base64_to_text tool."""

    model_config = ConfigDict(extra="forbid")

    encoded_content: str = Field(
        ...,
        description="Base64-encoded file content to decode to text. Typically obtained from SharePoint files.",
        examples=["RW1wbG95ZWUgSGFuZGJvb2sgMjAyNQoKU2VjdGlvbiAxOiBJbnRyb2R1Y3Rpb24KV2VsY29tZSB0byBvdXIgY29tcGFueSEgVGhpcyBoYW5kYm9vayBjb250YWlucyBpbXBvcnRhbnQgaW5mb3JtYXRpb24gYWJvdXQgb3VyIHBvbGljaWVzIGFuZCBwcm9jZWR1cmVzLgoKU2VjdGlvbiAyOiBCZW5lZml0cwotIEhlYWx0aCBJbnN1cmFuY2UKLSA0MDEoaykgTWF0Y2hpbmcKLSBQVE8gUG9saWN5CgpTZWN0aW9uIDM6IENvZGUgb2YgQ29uZHVjdApBbGwgZW1wbG95ZWVzIG11c3QgYWRoZXJlIHRvIHByb2Zlc3Npb25hbCBzdGFuZGFyZHMu"],
    )


class DecodeBase64Output(BaseModel):
    """Output model for decode_base64_to_text tool."""

    model_config = ConfigDict(extra="forbid")

    decoded_text: str = Field(
        ...,
        description="Decoded text content from the base64-encoded input.",
        examples=["Employee Handbook 2025\n\nSection 1: Introduction\nWelcome to our company! This handbook contains important information about our policies and procedures.\n\nSection 2: Benefits\n- Health Insurance\n- 401(k) Matching\n- PTO Policy\n\nSection 3: Code of Conduct\nAll employees must adhere to professional standards."],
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
        examples=["Employee Handbook 2025\n\nSection 1: Introduction\nWelcome to our company! This handbook contains important information about our policies and procedures.\n\nSection 2: Benefits\n- Health Insurance\n- 401(k) Matching\n- PTO Policy\n\nSection 3: Code of Conduct\nAll employees must adhere to professional standards."],
    )


class EncodeTextToBase64Output(BaseModel):
    """Output model for encode_text_to_base64 tool."""

    model_config = ConfigDict(extra="forbid")

    encoded_content: str = Field(
        ...,
        description="Base64-encoded content ready for SharePoint file operations.",
        examples=["RW1wbG95ZWUgSGFuZGJvb2sgMjAyNQoKU2VjdGlvbiAxOiBJbnRyb2R1Y3Rpb24KV2VsY29tZSB0byBvdXIgY29tcGFueSEgVGhpcyBoYW5kYm9vayBjb250YWlucyBpbXBvcnRhbnQgaW5mb3JtYXRpb24gYWJvdXQgb3VyIHBvbGljaWVzIGFuZCBwcm9jZWR1cmVzLgoKU2VjdGlvbiAyOiBCZW5lZml0cwotIEhlYWx0aCBJbnN1cmFuY2UKLSA0MDEoaykgTWF0Y2hpbmcKLSBQVE8gUG9saWN5CgpTZWN0aW9uIDM6IENvZGUgb2YgQ29uZHVjdApBbGwgZW1wbG95ZWVzIG11c3QgYWRoZXJlIHRvIHByb2Zlc3Npb25hbCBzdGFuZGFyZHMu"],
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