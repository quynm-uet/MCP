"""Tests for the word_template_fill tool."""

import pytest

from mcp_tools_library.orch_corporate_bank.word.tools.word_template_fill import (
    WordTemplateFillInput,
    WordTemplateFillTool,
)
from mcp_tools_library.orch_corporate_bank.word.models import WordDocument


@pytest.mark.anyio
async def test_template_fill_specific_section(test_db, sample_offer_fields):
    """Test filling a specific section in a document."""
    tool = WordTemplateFillTool()
    
    # Only fill Position Details section
    section_fields = {
        "Job Title": "Data Analyst",
        "Department": "Analytics",
    }
    
    request = WordTemplateFillInput(
        file_path="Shared Documents/Templates/OfferLetterTemplate.docx",
        section="Position Details",
        fields=section_fields,
    )
    
    result = await tool.run(test_db, request)

    # Extract filled document
    assert hasattr(result, "filled_document")
    doc = result.filled_document
    assert isinstance(doc, WordDocument)
    
    # Verify result
    assert hasattr(result, "filled_document")
    doc = result.filled_document
    assert isinstance(doc, WordDocument)
    assert doc.section == "Position Details"
    assert doc.status == "filled"
    
    # Verify fields in section were replaced
    assert "Data Analyst" in doc.content
    assert "Analytics" in doc.content
    
    # Fields outside section should still have placeholders
    assert "{{Salary}}" in doc.content
    assert "{{Benefits}}" in doc.content


@pytest.mark.anyio
async def test_template_fill_entire_document(test_db, sample_offer_fields):
    """Test filling entire document when no section specified."""
    tool = WordTemplateFillTool()
    
    request = WordTemplateFillInput(
        file_path="Shared Documents/Templates/OfferLetterTemplate.docx",
        section=None,  # No section means entire document
        fields=sample_offer_fields,
    )
    
    result = await tool.run(test_db, request)

    # Extract filled document
    assert hasattr(result, "filled_document")
    doc = result.filled_document
    assert isinstance(doc, WordDocument)
    
    # Verify all fields were replaced
    assert "{{Date}}" not in doc.content
    assert "{{Candidate Name}}" not in doc.content
    assert "{{Job Title}}" not in doc.content
    assert "{{Salary}}" not in doc.content
    
    # Verify values are present
    assert "Sarah Miller" in doc.content
    assert "$85,000" in doc.content
    assert doc.section is None


@pytest.mark.anyio
async def test_template_fill_compensation_section(test_db):
    """Test filling the Compensation section only."""
    tool = WordTemplateFillTool()
    
    compensation_fields = {
        "Salary": "$110,000",
        "Pay Frequency": "monthly",
    }
    
    request = WordTemplateFillInput(
        file_path="Shared Documents/Templates/OfferLetterTemplate.docx",
        section="Compensation",
        fields=compensation_fields,
    )
    
    result = await tool.run(test_db, request)

    # Extract filled document
    assert hasattr(result, "filled_document")
    doc = result.filled_document
    assert isinstance(doc, WordDocument)
    
    # Verify section fields were filled
    assert "$110,000" in doc.content
    assert "monthly" in doc.content
    
    # Other sections should still have placeholders
    assert "{{Job Title}}" in doc.content
    assert "{{Benefits}}" in doc.content
    assert doc.section == "Compensation"


@pytest.mark.anyio
async def test_template_fill_document_not_found(test_db):
    """Test error handling when document doesn't exist."""
    tool = WordTemplateFillTool()
    
    request = WordTemplateFillInput(
        file_path="Shared Documents/Templates/NonexistentDocument.docx",
        section="Position Details",
        fields={"Job Title": "Test"},
    )
    
    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)
    
    assert "not found" in str(excinfo.value).lower()


@pytest.mark.anyio
async def test_template_fill_section_not_found(test_db):
    """Test handling when specified section doesn't exist."""
    tool = WordTemplateFillTool()
    
    request = WordTemplateFillInput(
        file_path="Shared Documents/Templates/OfferLetterTemplate.docx",
        section="Nonexistent Section",
        fields={"Field": "Value"},
    )
    
    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)
    
    assert "section" in str(excinfo.value).lower() and "not found" in str(excinfo.value).lower()


@pytest.mark.anyio
async def test_template_fill_empty_fields(test_db):
    """Test with empty fields dictionary."""
    tool = WordTemplateFillTool()
    
    request = WordTemplateFillInput(
        file_path="Shared Documents/Templates/OfferLetterTemplate.docx",
        section="Position Details",
        fields={},
    )
    
    result = await tool.run(test_db, request)

    # Extract filled document
    assert hasattr(result, "filled_document")
    doc = result.filled_document
    assert isinstance(doc, WordDocument)
    
    # Should succeed but no replacements made
    assert doc.section == "Position Details"
    assert "{{Job Title}}" in doc.content
    assert "{{Department}}" in doc.content


@pytest.mark.anyio
async def test_template_fill_invalid_path(test_db):
    """Test error handling for invalid file path."""
    tool = WordTemplateFillTool()
    
    request = WordTemplateFillInput(
        file_path="../../../etc/passwd",
        section="Position Details",
        fields={"Field": "Value"},
    )
    
    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)
    
    assert "invalid" in str(excinfo.value).lower() or "not allowed" in str(excinfo.value).lower()


@pytest.mark.anyio
async def test_template_fill_not_docx_file(test_db):
    """Test error handling when file is not a .docx file."""
    tool = WordTemplateFillTool()
    
    request = WordTemplateFillInput(
        file_path="Shared Documents/Templates/template.txt",
        section="Position Details",
        fields={"Field": "Value"},
    )
    
    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)
    
    assert ".docx" in str(excinfo.value).lower()


@pytest.mark.anyio
async def test_template_fill_benefits_section(test_db):
    """Test filling the Benefits section."""
    tool = WordTemplateFillTool()
    
    benefits_fields = {
        "Benefits": """- Comprehensive health insurance
- 401(k) with 5% match  
- 20 days PTO
- Work from home""",
    }
    
    request = WordTemplateFillInput(
        file_path="Shared Documents/Templates/OfferLetterTemplate.docx",
        section="Benefits",
        fields=benefits_fields,
    )
    
    result = await tool.run(test_db, request)

    # Extract filled document
    assert hasattr(result, "filled_document")
    doc = result.filled_document
    assert isinstance(doc, WordDocument)
    
    # Verify multiline content in section
    assert "health insurance" in doc.content
    assert "401(k)" in doc.content
    assert "20 days PTO" in doc.content
    
    # Other sections should have placeholders
    assert "{{Salary}}" in doc.content


@pytest.mark.anyio
async def test_template_fill_multiple_sections_sequentially(test_db):
    """Test filling multiple sections in sequence (simulate workflow)."""
    tool = WordTemplateFillTool()
    
    # First, fill Position Details
    request1 = WordTemplateFillInput(
        file_path="Shared Documents/Templates/OfferLetterTemplate.docx",
        section="Position Details",
        fields={"Job Title": "Engineer", "Department": "Engineering"},
    )
    
    result1 = await tool.run(test_db, request1)
    
    # Result should have Position Details filled
    assert "Engineer" in result1.filled_document.content
    assert "{{Salary}}" in result1.filled_document.content  # Not filled yet
    
    # Note: In real workflow, result1 would be saved and then used as input
    # For this test, we're just verifying each section can be filled independently


@pytest.mark.anyio
async def test_template_fill_case_sensitive_section(test_db):
    """Test that section names are case-sensitive."""
    tool = WordTemplateFillTool()
    
    # Try with wrong case
    request = WordTemplateFillInput(
        file_path="Shared Documents/Templates/OfferLetterTemplate.docx",
        section="position details",  # Should be "Position Details"
        fields={"Job Title": "Test"},
    )
    
    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)
    
    assert "section" in str(excinfo.value).lower() and "not found" in str(excinfo.value).lower()


@pytest.mark.anyio
async def test_template_fill_section_with_special_chars(test_db):
    """Test filling fields with special characters in section."""
    tool = WordTemplateFillTool()
    
    fields_with_special = {
        "Job Title": "Senior Engineer (Level III)",
        "Department": "R&D / Engineering",
    }
    
    request = WordTemplateFillInput(
        file_path="Shared Documents/Templates/OfferLetterTemplate.docx",
        section="Position Details",
        fields=fields_with_special,
    )
    
    result = await tool.run(test_db, request)
    
    # Extract filled document
    assert hasattr(result, "filled_document")
    doc = result.filled_document
    assert isinstance(doc, WordDocument)
    
    # Verify special characters in section
    assert "Senior Engineer (Level III)" in doc.content
    assert "R&D / Engineering" in doc.content


@pytest.mark.anyio
async def test_template_fill_start_date_section(test_db):
    """Test filling the Start Date section."""
    tool = WordTemplateFillTool()
    
    start_date_fields = {
        "Start Date": "2026-02-01",
        "Response Deadline": "2026-01-15",
    }
    
    request = WordTemplateFillInput(
        file_path="Shared Documents/Templates/OfferLetterTemplate.docx",
        section="Start Date",
        fields=start_date_fields,
    )
    
    result = await tool.run(test_db, request)

    # Extract filled document
    assert hasattr(result, "filled_document")
    doc = result.filled_document
    assert isinstance(doc, WordDocument)
    
    # Verify dates in section
    assert "2026-02-01" in doc.content
    assert "2026-01-15" in doc.content
    
    # Other fields should remain
    assert "{{Salary}}" in doc.content


@pytest.mark.anyio
async def test_template_fill_document_without_sections(test_db, sample_fields):
    """Test filling a document without section markers."""
    tool = WordTemplateFillTool()
    
    # Employment template doesn't have section markers
    request = WordTemplateFillInput(
        file_path="Shared Documents/Templates/EmploymentVerificationTemplate.docx",
        section=None,  # Fill entire document
        fields=sample_fields,
    )
    
    result = await tool.run(test_db, request)

    # Extract filled document
    assert hasattr(result, "filled_document")
    doc = result.filled_document
    assert isinstance(doc, WordDocument)
    
    # Should fill entire document
    assert "Alice Johnson" in doc.content
    assert "Product Manager" in doc.content
    assert doc.section is None


@pytest.mark.anyio
async def test_template_fill_partial_section_fields(test_db):
    """Test filling only some fields in a section."""
    tool = WordTemplateFillTool()
    
    # Only provide one field from the section
    partial_fields = {
        "Job Title": "Software Engineer",
    }
    
    request = WordTemplateFillInput(
        file_path="Shared Documents/Templates/OfferLetterTemplate.docx",
        section="Position Details",
        fields=partial_fields,
    )
    
    result = await tool.run(test_db, request)

    # Extract filled document
    assert hasattr(result, "filled_document")
    doc = result.filled_document
    assert isinstance(doc, WordDocument)
    
    # Provided field should be filled
    assert "Software Engineer" in doc.content
    
    # Other field in section should remain as placeholder
    assert "{{Department}}" in doc.content


@pytest.mark.anyio
async def test_template_fill_section_boundaries(test_db):
    """Test that replacement only happens within section boundaries."""
    tool = WordTemplateFillTool()
    
    # If a placeholder appears in multiple sections, only the one in
    # the specified section should be replaced
    request = WordTemplateFillInput(
        file_path="Shared Documents/Templates/OfferLetterTemplate.docx",
        section="Position Details",
        fields={"Job Title": "Manager"},
    )
    
    result = await tool.run(test_db, request)

    # Extract filled document
    assert hasattr(result, "filled_document")
    doc = result.filled_document
    assert isinstance(doc, WordDocument)
    
    # Job Title in Position Details should be replaced
    # (we need to check it's in the right section)
    assert "Manager" in doc.content
    
    # Section markers should still be present
    assert "# Position Details" in doc.content
    assert "# Compensation" in doc.content


@pytest.mark.anyio
async def test_template_fill_empty_section_name(test_db, sample_offer_fields):
    """Test behavior with empty string as section name."""
    tool = WordTemplateFillTool()
    
    request = WordTemplateFillInput(
        file_path="Shared Documents/Templates/OfferLetterTemplate.docx",
        section="",  # Empty string
        fields=sample_offer_fields,
    )
    
    # Empty string should be treated as None (fill entire document)
    result = await tool.run(test_db, request)

    # Extract filled document
    assert hasattr(result, "filled_document")
    doc = result.filled_document
    assert isinstance(doc, WordDocument)
    
    # Should fill entire document
    assert "Sarah Miller" in doc.content
    assert "$85,000" in doc.content


@pytest.mark.anyio
async def test_template_fill_unicode_in_section(test_db):
    """Test filling section fields with Unicode characters."""
    tool = WordTemplateFillTool()
    
    unicode_fields = {
        "Job Title": "Manager — Europe 🇪🇺",
        "Department": "International Sales — APAC",
    }
    
    request = WordTemplateFillInput(
        file_path="Shared Documents/Templates/OfferLetterTemplate.docx",
        section="Position Details",
        fields=unicode_fields,
    )
    
    result = await tool.run(test_db, request)

    # Extract filled document
    assert hasattr(result, "filled_document")
    doc = result.filled_document
    assert isinstance(doc, WordDocument)
    
    # Verify Unicode preserved
    assert "Manager — Europe 🇪🇺" in doc.content
    assert "International Sales — APAC" in doc.content


@pytest.mark.anyio
async def test_template_fill_preserves_other_sections(test_db):
    """Test that filling one section preserves other sections unchanged."""
    tool = WordTemplateFillTool()
    
    request = WordTemplateFillInput(
        file_path="Shared Documents/Templates/OfferLetterTemplate.docx",
        section="Compensation",
        fields={"Salary": "$95,000"},
    )
    
    result = await tool.run(test_db, request)

    # Extract filled document
    assert hasattr(result, "filled_document")
    doc = result.filled_document
    assert isinstance(doc, WordDocument)
    
    # Compensation section should be modified
    assert "$95,000" in doc.content
    
    # Other sections should be unchanged (still have placeholders)
    assert "# Position Details" in doc.content
    assert "{{Job Title}}" in doc.content
    assert "# Benefits" in doc.content
    assert "{{Benefits}}" in doc.content
    
    # Section structure preserved
    assert "# Start Date" in doc.content


@pytest.mark.anyio
async def test_template_fill_all_sections_available(test_db, sample_offer_fields):
    """Test that all defined sections can be filled individually."""
    tool = WordTemplateFillTool()
    
    sections = ["Position Details", "Compensation", "Benefits", "Start Date"]
    
    for section in sections:
        # Each section should be fillable
        request = WordTemplateFillInput(
            file_path="Shared Documents/Templates/OfferLetterTemplate.docx",
            section=section,
            fields=sample_offer_fields,  # Use all fields
        )
        
        result = await tool.run(test_db, request)

        # Extract filled document
        assert hasattr(result, "filled_document")
        doc = result.filled_document
        assert isinstance(doc, WordDocument)
        
        # Should succeed for each section
        assert doc.section == section
        assert doc.status == "filled"