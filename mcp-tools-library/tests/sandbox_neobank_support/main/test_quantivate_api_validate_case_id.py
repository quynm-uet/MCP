"""Tests for Quantivate Compliance - Validate Case ID Tool."""

import pytest

from mcp_core import InMemoryDatabase
from mcp_tools_library.sandbox_neobank_support.main.tools.quantivate_api_validate_case_id import (
    QuantivateValidateCaseTool,
    QuantivateValidateCaseInput,
)


@pytest.mark.anyio
async def test_validate_case_id_valid(db: InMemoryDatabase):
    """Test validating a valid compliance case ID."""
    tool = QuantivateValidateCaseTool()
    request = QuantivateValidateCaseInput(
        case_id="QNT-20251201"
    )
    
    result = await tool.run(db, request)
    
    assert result.is_valid is True
    assert result.case_type == "aml_investigation"
    assert result.status == "open"


@pytest.mark.anyio
async def test_validate_case_id_fraud_investigation(db: InMemoryDatabase):
    """Test validating fraud investigation case."""
    tool = QuantivateValidateCaseTool()
    request = QuantivateValidateCaseInput(
        case_id="QNT-20251202"
    )
    
    result = await tool.run(db, request)
    
    assert result.is_valid is True
    assert result.case_type == "fraud_investigation"
    assert result.status == "under_investigation"


@pytest.mark.anyio
async def test_validate_case_id_closed(db: InMemoryDatabase):
    """Test validating closed case."""
    tool = QuantivateValidateCaseTool()
    request = QuantivateValidateCaseInput(
        case_id="QNT-20251203"
    )
    
    result = await tool.run(db, request)
    
    assert result.is_valid is True
    assert result.case_type == "regulatory_audit"
    assert result.status == "closed"


@pytest.mark.anyio
async def test_validate_case_id_invalid(db: InMemoryDatabase):
    """Test validating an invalid case ID."""
    tool = QuantivateValidateCaseTool()
    request = QuantivateValidateCaseInput(
        case_id="QNT-99999999"
    )
    
    result = await tool.run(db, request)
    
    assert result.is_valid is False
    assert result.case_type is None
    assert result.status is None
