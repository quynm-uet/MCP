"""Tests for the word_form_fill tool."""

import pytest

from mcp_tools_library.orch_corporate_bank.word.tools.word_form_fill import (
    WordFormFillInput,
    WordFormFillTool,
)
from mcp_tools_library.orch_corporate_bank.word.models import WordDocument


@pytest.mark.anyio
async def test_form_fill_success_all_fields(test_db, sample_fields):
    """Test successful filling of all fields in a template."""
    tool = WordFormFillTool()
    
    request = WordFormFillInput(
        template_path="Shared Documents/Templates/EmploymentVerificationTemplate.docx",
        fields=sample_fields,
    )
    
    result = await tool.run(test_db, request)

    # Extract filled document
    assert hasattr(result, "filled_document")
    doc = result.filled_document
    assert isinstance(doc, WordDocument)
    
    # Verify result has filled_document
    assert hasattr(result, 'filled_document')
    doc = result.filled_document
    assert isinstance(doc, WordDocument)
    assert doc.file_path == "Shared Documents/Templates/EmploymentVerificationTemplate.docx"
    assert doc.status == "filled"
    
    # Verify all fields were replaced
    assert "{{Date}}" not in doc.content
    assert "{{Employee Name}}" not in doc.content
    assert "{{Job Title}}" not in doc.content
    assert "{{Department}}" not in doc.content
    assert "{{Start Date}}" not in doc.content
    assert "{{Salary}}" not in doc.content
    assert "{{HR Manager Name}}" not in doc.content
    
    # Verify values are present
    assert "2025-12-15" in doc.content
    assert "Alice Johnson" in doc.content
    assert "Product Manager" in doc.content
    assert "Product" in doc.content
    assert "2024-03-01" in doc.content
    assert "$95,000" in doc.content
    assert "Robert Chen" in doc.content


@pytest.mark.anyio
async def test_form_fill_partial_fields(test_db):
    """Test filling only some fields, leaving others as placeholders."""
    tool = WordFormFillTool()
    
    # Only provide some fields
    partial_fields = {
        "Date": "2025-12-15",
        "Employee Name": "Bob Smith",
    }
    
    request = WordFormFillInput(
        template_path="Shared Documents/Templates/EmploymentVerificationTemplate.docx",
        fields=partial_fields,
    )
    
    result = await tool.run(test_db, request)

    # Extract filled document
    assert hasattr(result, "filled_document")
    doc = result.filled_document
    assert isinstance(doc, WordDocument)
    
    # Verify provided fields were replaced
    assert "{{Date}}" not in doc.content
    assert "{{Employee Name}}" not in doc.content
    assert "2025-12-15" in doc.content
    assert "Bob Smith" in doc.content
    
    # Verify other fields remain as placeholders
    assert "{{Job Title}}" in doc.content
    assert "{{Department}}" in doc.content
    assert "{{Start Date}}" in doc.content
    assert "{{Salary}}" in doc.content
    assert "{{HR Manager Name}}" in doc.content


@pytest.mark.anyio
async def test_form_fill_empty_fields(test_db):
    """Test with empty fields dictionary."""
    tool = WordFormFillTool()
    
    request = WordFormFillInput(
        template_path="Shared Documents/Templates/EmploymentVerificationTemplate.docx",
        fields={},
    )
    
    result = await tool.run(test_db, request)

    # Extract filled document
    assert hasattr(result, "filled_document")
    doc = result.filled_document
    assert isinstance(doc, WordDocument)
    
    # Verify all placeholders remain
    assert "{{Date}}" in doc.content
    assert "{{Employee Name}}" in doc.content
    assert "{{Job Title}}" in doc.content
    assert doc.status == "filled"


@pytest.mark.anyio
async def test_form_fill_template_not_found(test_db, sample_fields):
    """Test error handling when template doesn't exist."""
    tool = WordFormFillTool()
    
    request = WordFormFillInput(
        template_path="Shared Documents/Templates/NonexistentTemplate.docx",
        fields=sample_fields,
    )
    
    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)
    
    assert "not found" in str(excinfo.value).lower()


@pytest.mark.anyio
async def test_form_fill_invalid_path(test_db, sample_fields):
    """Test error handling for invalid file path."""
    tool = WordFormFillTool()
    
    request = WordFormFillInput(
        template_path="../../../etc/passwd",
        fields=sample_fields,
    )
    
    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)
    
    assert "invalid" in str(excinfo.value).lower() or "not allowed" in str(excinfo.value).lower()


@pytest.mark.anyio
async def test_form_fill_not_docx_file(test_db, sample_fields):
    """Test error handling when file is not a .docx file."""
    tool = WordFormFillTool()
    
    request = WordFormFillInput(
        template_path="Shared Documents/Templates/template.pdf",
        fields=sample_fields,
    )
    
    with pytest.raises(Exception) as excinfo:
        await tool.run(test_db, request)
    
    assert ".docx" in str(excinfo.value).lower()


@pytest.mark.anyio
async def test_form_fill_special_characters(test_db):
    """Test filling fields with special characters."""
    tool = WordFormFillTool()
    
    special_fields = {
        "Date": "2025-12-15",
        "Employee Name": "O'Brien & Associates, Inc.",
        "Job Title": "Senior Engineer (Level III)",
        "Department": "R&D / Engineering",
        "Salary": "$120,000+",
    }
    
    request = WordFormFillInput(
        template_path="Shared Documents/Templates/EmploymentVerificationTemplate.docx",
        fields=special_fields,
    )
    
    result = await tool.run(test_db, request)

    # Extract filled document
    assert hasattr(result, "filled_document")
    doc = result.filled_document
    assert isinstance(doc, WordDocument)
    
    # Verify special characters are preserved
    assert "O'Brien & Associates, Inc." in doc.content
    assert "Senior Engineer (Level III)" in doc.content
    assert "R&D / Engineering" in doc.content
    assert "$120,000+" in doc.content


@pytest.mark.anyio
async def test_form_fill_case_sensitive(test_db):
    """Test that field names are case-sensitive."""
    tool = WordFormFillTool()
    
    # Provide fields with different case
    wrong_case_fields = {
        "date": "2025-12-15",  # Should be "Date"
        "employee name": "Test Person",  # Should be "Employee Name"
    }
    
    request = WordFormFillInput(
        template_path="Shared Documents/Templates/EmploymentVerificationTemplate.docx",
        fields=wrong_case_fields,
    )
    
    result = await tool.run(test_db, request)

    # Extract filled document
    assert hasattr(result, "filled_document")
    doc = result.filled_document
    assert isinstance(doc, WordDocument)
    
    # Verify placeholders were not replaced (case mismatch)
    assert "{{Date}}" in doc.content
    assert "{{Employee Name}}" in doc.content


@pytest.mark.anyio
async def test_form_fill_extra_fields(test_db, sample_fields):
    """Test that extra fields that don't exist in template are ignored."""
    tool = WordFormFillTool()
    
    # Add extra fields not in template
    fields_with_extra = {**sample_fields, "NonexistentField": "Some Value"}
    
    request = WordFormFillInput(
        template_path="Shared Documents/Templates/EmploymentVerificationTemplate.docx",
        fields=fields_with_extra,
    )
    
    result = await tool.run(test_db, request)

    # Extract filled document
    assert hasattr(result, "filled_document")
    doc = result.filled_document
    assert isinstance(doc, WordDocument)
    
    # Should succeed without error
    assert doc.status == "filled"
    # Extra field value should not appear in content
    # (unless it happened to match some existing text)


@pytest.mark.anyio
async def test_form_fill_multiline_values(test_db):
    """Test filling fields with multiline values."""
    tool = WordFormFillTool()
    
    multiline_fields = {
        "Date": "2025-12-15",
        "Candidate Name": "Alice Johnson",
        "Job Title": "Senior Software Engineer",
        "Department": "Engineering",
        "Salary": "$140,000",
        "Pay Frequency": "biweekly",
        "Benefits": """- Health Insurance (Medical, Dental, Vision)
- 401(k) with company match
- Unlimited PTO
- Remote work flexibility""",
        "Start Date": "2026-01-15",
        "Response Deadline": "2025-12-30",
        "Hiring Manager Name": "John Smith",
        "Hiring Manager Title": "VP of Engineering",
    }
    
    request = WordFormFillInput(
        template_path="Shared Documents/Templates/OfferLetterTemplate.docx",
        fields=multiline_fields,
    )
    
    result = await tool.run(test_db, request)

    # Extract filled document
    assert hasattr(result, "filled_document")
    doc = result.filled_document
    assert isinstance(doc, WordDocument)
    
    # Verify multiline content is preserved
    assert "Health Insurance" in doc.content
    assert "401(k)" in doc.content
    assert "Unlimited PTO" in doc.content


@pytest.mark.anyio
async def test_form_fill_empty_string_values(test_db):
    """Test filling fields with empty string values."""
    tool = WordFormFillTool()
    
    fields_with_empty = {
        "Date": "",
        "Employee Name": "Test Person",
        "Job Title": "",
    }
    
    request = WordFormFillInput(
        template_path="Shared Documents/Templates/EmploymentVerificationTemplate.docx",
        fields=fields_with_empty,
    )
    
    result = await tool.run(test_db, request)

    # Extract filled document
    assert hasattr(result, "filled_document")
    doc = result.filled_document
    assert isinstance(doc, WordDocument)
    
    # Empty values should replace placeholders with empty strings
    assert "{{Date}}" not in doc.content
    assert "{{Job Title}}" not in doc.content
    assert "Test Person" in doc.content


@pytest.mark.anyio
async def test_form_fill_numeric_values(test_db):
    """Test that numeric values are handled correctly."""
    tool = WordFormFillTool()
    
    # Mix of string representations of numbers
    numeric_fields = {
        "Date": "2025-12-15",
        "Employee Name": "Test Person",
        "Salary": "95000",  # No $ sign
    }
    
    request = WordFormFillInput(
        template_path="Shared Documents/Templates/EmploymentVerificationTemplate.docx",
        fields=numeric_fields,
    )
    
    result = await tool.run(test_db, request)

    # Extract filled document
    assert hasattr(result, "filled_document")
    doc = result.filled_document
    assert isinstance(doc, WordDocument)
    
    assert "95000" in doc.content


@pytest.mark.anyio
async def test_form_fill_unicode_characters(test_db):
    """Test filling fields with Unicode characters."""
    tool = WordFormFillTool()
    
    unicode_fields = {
        "Date": "2025-12-15",
        "Employee Name": "José García-Müller",
        "Job Title": "Product Manager — Europe 🇪🇺",
        "Department": "Sales & Marketing",
    }
    
    request = WordFormFillInput(
        template_path="Shared Documents/Templates/EmploymentVerificationTemplate.docx",
        fields=unicode_fields,
    )
    
    result = await tool.run(test_db, request)

    # Extract filled document
    assert hasattr(result, "filled_document")
    doc = result.filled_document
    assert isinstance(doc, WordDocument)
    
    # Verify Unicode characters are preserved
    assert "José García-Müller" in doc.content
    assert "—" in doc.content
    assert "🇪🇺" in doc.content


@pytest.mark.anyio
async def test_form_fill_preserves_document_structure(test_db, sample_fields):
    """Test that document structure is preserved after filling."""
    tool = WordFormFillTool()
    
    request = WordFormFillInput(
        template_path="Shared Documents/Templates/EmploymentVerificationTemplate.docx",
        fields=sample_fields,
    )
    
    result = await tool.run(test_db, request)

    # Extract filled document
    assert hasattr(result, "filled_document")
    doc = result.filled_document
    assert isinstance(doc, WordDocument)
    
    # Verify original structure markers are preserved
    assert "Employment Verification Letter" in doc.content
    assert "To Whom It May Concern," in doc.content
    assert "HearthLine Goods, Inc." in doc.content
    assert "Human Resources Manager" in doc.content


@pytest.mark.anyio
async def test_form_fill_offer_letter_template(test_db, sample_offer_fields):
    """Test filling the offer letter template with sections."""
    tool = WordFormFillTool()
    
    request = WordFormFillInput(
        template_path="Shared Documents/Templates/OfferLetterTemplate.docx",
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
    
    # Verify values are present
    assert "Sarah Miller" in doc.content
    assert "Data Analyst" in doc.content
    assert "$85,000" in doc.content
    
    # Verify sections are preserved
    assert "# Position Details" in doc.content
    assert "# Compensation" in doc.content
    assert "# Benefits" in doc.content
    assert "# Start Date" in doc.content


@pytest.mark.anyio
async def test_form_fill_whitespace_preservation(test_db):
    """Test that whitespace in values is preserved correctly."""
    tool = WordFormFillTool()
    
    whitespace_fields = {
        "Date": "  2025-12-15  ",  # Leading/trailing spaces
        "Employee Name": "John   Doe",  # Multiple spaces
    }
    
    request = WordFormFillInput(
        template_path="Shared Documents/Templates/EmploymentVerificationTemplate.docx",
        fields=whitespace_fields,
    )
    
    result = await tool.run(test_db, request)

    # Extract filled document
    assert hasattr(result, "filled_document")
    doc = result.filled_document
    assert isinstance(doc, WordDocument)
    
    # Whitespace should be preserved as-is
    assert "  2025-12-15  " in doc.content
    assert "John   Doe" in doc.content


@pytest.mark.anyio
async def test_form_fill_field_with_braces(test_db):
    """Test handling of field values that contain braces."""
    tool = WordFormFillTool()
    
    braces_fields = {
        "Date": "2025-12-15",
        "Employee Name": "Test {Company} Employee",
        "Job Title": "Developer {{Senior}}",
    }
    
    request = WordFormFillInput(
        template_path="Shared Documents/Templates/EmploymentVerificationTemplate.docx",
        fields=braces_fields,
    )
    
    result = await tool.run(test_db, request)

    # Extract filled document
    assert hasattr(result, "filled_document")
    doc = result.filled_document
    assert isinstance(doc, WordDocument)
    
    # Values with braces should be inserted correctly
    assert "Test {Company} Employee" in doc.content
    assert "Developer {{Senior}}" in doc.content


@pytest.mark.anyio
async def test_form_fill_duplicate_placeholders(test_db):
    """Test that duplicate placeholders are all replaced."""
    tool = WordFormFillTool()
    
    # The template might have the same placeholder multiple times
    fields = {
        "Date": "2025-12-15",
        "Employee Name": "Test Person",
    }
    
    request = WordFormFillInput(
        template_path="Shared Documents/Templates/EmploymentVerificationTemplate.docx",
        fields=fields,
    )
    
    result = await tool.run(test_db, request)

    # Extract filled document
    assert hasattr(result, "filled_document")
    doc = result.filled_document
    assert isinstance(doc, WordDocument)
    
    # All occurrences should be replaced
    date_count = doc.content.count("2025-12-15")
    assert date_count >= 1
    
    # No placeholders should remain for fields we provided
    assert "{{Date}}" not in doc.content
    assert "{{Employee Name}}" not in doc.content