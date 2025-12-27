"""Generate document link tool for Policy Administration System."""

import hashlib
from typing import Type
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime, timezone

from mcp_core import InMemoryDatabase, Tool
from ..models import Policy, PolicyDocument, DocumentType


class GenerateDocumentLinkInput(BaseModel):
    """Input model for policy_generate_document_link tool."""
    
    policy_id: str = Field(
        ...,
        description="ID of the policy.",
        examples=["POL-0012345678"]
    )
    document_type: DocumentType = Field(
        ...,
        description="Type of document to generate.",
        examples=["proof_of_insurance"]
    )
    ticket_id: str = Field(
        ...,
        description="The Zendesk ticket ID associated with this request for audit purposes.",
        examples=["1"]
    )
    expiration_date: str = Field(
        ...,
        description="Date and time when the link expires (ISO 8601 format).",
        examples=["2024-01-16T10:05:00Z"]
    )


class GenerateDocumentLinkOutput(BaseModel):
    """Output model for policy_generate_document_link tool."""
    
    model_config = ConfigDict(extra='forbid')
    
    document_id: str = Field(..., description="The newly created document record identifier")
    url: str = Field(..., description="Secure URL to access the document")
    expires_at: str = Field(..., description="Timestamp when the link expires")


class GenerateDocumentLinkTool(Tool):
    """Tool for generating temporary, secure links for policy documents."""
    
    @property
    def name(self) -> str:
        return "generate_document_link"
    
    @property
    def description(self) -> str:
        return (
            "Generates a temporary, secure link for policy documents (e.g., Proof of Insurance) "
            "to be shared with the customer."
        )
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return GenerateDocumentLinkInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return GenerateDocumentLinkOutput
    
    async def run(self, db: InMemoryDatabase, request: GenerateDocumentLinkInput) -> GenerateDocumentLinkOutput:
        """Generate a secure document link for a policy."""
        # Check if policy exists
        policy = db.get_by_id(Policy, request.policy_id)
        if policy is None:
            raise Tool.ExecutionError(f"Policy with ID '{request.policy_id}' not found")
        
        # Validate expiration_date format
        try:
            datetime.fromisoformat(request.expiration_date.replace('Z', '+00:00'))
        except ValueError:
            raise Tool.ExecutionError(
                f"Invalid expiration_date format: '{request.expiration_date}'. "
                "Expected ISO 8601 format (e.g., '2024-01-16T10:05:00Z')"
            )
        
        # Generate new document ID deterministically
        PREFIX_FOR_NEW_IDS = "DOC-2"
        all_documents = db.get_all(PolicyDocument)
        existing_ids = {d.id for d in all_documents if d.id.startswith(PREFIX_FOR_NEW_IDS)}
        count = 0
        while True:
            new_id = f"{PREFIX_FOR_NEW_IDS}-{count:06d}"
            if new_id not in existing_ids:
                break
            count += 1
        
        # Generate deterministic secure URL based on document properties
        url_seed = f"{request.policy_id}_{request.document_type}_{new_id}"
        url_hash = hashlib.sha256(url_seed.encode()).hexdigest()[:12]
        secure_url = f"https://portal.horizonshield.com/docs/secure/{url_hash}"
        
        # Get current timestamp in ISO 8601 format
        created_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        
        # Create new document record
        new_document = PolicyDocument(
            id=new_id,
            policy_id=request.policy_id,
            ticket_id=request.ticket_id,
            document_type=request.document_type,
            url=secure_url,
            created_at=created_at,
            expires_at=request.expiration_date
        )
        
        # Save to database
        db.create(new_document)
        
        return GenerateDocumentLinkOutput(
            document_id=new_id,
            url=secure_url,
            expires_at=request.expiration_date
        )

