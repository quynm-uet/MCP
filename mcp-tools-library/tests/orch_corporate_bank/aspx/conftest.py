"""Pytest fixtures for ASPX tests."""

import base64
import pytest
from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.orch_corporate_bank.sharepoint.models import File, Site, Folder


@pytest.fixture
def db():
    """Create an in-memory database with SharePoint test data."""
    database = InMemoryDatabase()
    database._store = {}

    # Register SharePoint models
    database._model_cls_to_stem = {
        Site: "sharepoint_sites",
        Folder: "sharepoint_folders",
        File: "sharepoint_files",
    }
    database._stem_to_model_cls = {
        "sharepoint_sites": Site,
        "sharepoint_folders": Folder,
        "sharepoint_files": File,
    }

    # Create test site
    site = Site(
        id="test-site-1",
        url="https://test.sharepoint.com/sites/rm-library",
        title="RM Library Test Site",
        description="Test site for ASPX operations"
    )
    database.create(site)
    
    # Create test folder
    folder = Folder(
        Id="folder-001",
        Name="Risk and Compliance",
        DisplayName="Risk and Compliance",
        Path="Risk and Compliance",
        LastModified="2025-01-01T00:00:00Z",
        Size=0,
        MediaType="application/vnd.ms-folder",
        IsFolder=True,
        ETag="{ABC123}",
        FileLocator=None,
        site_id="test-site-1",
        parent_id=None
    )
    database.create(folder)
    
    # Create test ASPX file with initial content
    initial_content = "# Regulatory Updates\n\nExisting regulatory information...\n"
    encoded_content = base64.b64encode(initial_content.encode('utf-8')).decode('utf-8')
    
    aspx_file = File(
        Id="file-001",
        Name="Regulatory Updates.aspx",
        DisplayName="Regulatory Updates",
        Path="Risk and Compliance/Regulatory Updates.aspx",
        LastModified="2025-01-01T00:00:00Z",
        Size=len(initial_content),
        MediaType="text/html",
        IsFolder=False,
        ETag="{DEF456}",
        FileLocator=None,
        site_id="test-site-1",
        folder_id="folder-001",
        ItemId=1,
        Content=encoded_content
    )
    database.create(aspx_file)
    
    # Create another ASPX file with empty content
    empty_aspx_file = File(
        Id="file-002",
        Name="Tariff.aspx",
        DisplayName="Corporate Banking Tariff",
        Path="RM Policies & Guides/Corporate Banking Tariff 2025.aspx",
        LastModified="2025-01-01T00:00:00Z",
        Size=0,
        MediaType="text/html",
        IsFolder=False,
        ETag="{GHI789}",
        FileLocator=None,
        site_id="test-site-1",
        folder_id="folder-001",
        ItemId=2,
        Content=""
    )
    database.create(empty_aspx_file)
    
    return database


@pytest.fixture
def sample_regulatory_update():
    """Sample regulatory update content."""
    return """[December 22, 2025]
        FCA KYC REFRESH REQUIREMENTS - UBO OWNERSHIP THRESHOLD
        Effective Date: Q2 2026

        Regulation: Ultimate Beneficial Owner (UBO) Verification Update
        Authority: FCA (Financial Conduct Authority)
        Source: Banking Compliance Conference (Dec 22)

        Key Change: UBO ownership threshold reduced from 25% → 10%

        Status: Early intelligence captured; pending internal policy review
        Action Required: Compliance team to verify

        ---

    """
