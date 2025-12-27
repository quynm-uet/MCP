"""Fixtures for Word tools tests."""

import pytest

from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.orch_corporate_bank.sharepoint.models import Site, Folder, File


@pytest.fixture
def test_db():
    """Create a test database with Word template files.
    
    Word tools work directly with SharePoint File models,
    so we need to set up test files in the database.
    """
    db = InMemoryDatabase(data_dir=None)
    
    # Register model classes with the database
    db._stem_to_model_cls["sites"] = Site
    db._model_cls_to_stem[Site] = "sites"
    db._stem_to_model_cls["folders"] = Folder
    db._model_cls_to_stem[Folder] = "folders"
    db._stem_to_model_cls["files"] = File
    db._model_cls_to_stem[File] = "files"
    
    # Initialize stores for each model
    db._store[Site] = []
    db._store[Folder] = []
    db._store[File] = []
    
    # Add test site
    site = Site(
        id="site1",
        url="https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
        title="HR Policy Library",
        description="HR policies and templates",
    )
    db._store[Site].append(site)
    
    # Add root folder
    root_folder = Folder(
        Id="01FOLDER001",
        Name="Shared Documents",
        DisplayName="Shared Documents",
        Path="Shared Documents",
        LastModified="2025-12-21T10:00:00",
        Size=0,
        MediaType="application/vnd.ms-folder",
        IsFolder=True,
        ETag="{ROOT-FOLDER-ETAG},1",
        FileLocator=None,
        site_id="site1",
        parent_id=None,
    )
    db._store[Folder].append(root_folder)
    
    # Add templates folder
    templates_folder = Folder(
        Id="01FOLDER_TEMPLATES",
        Name="Templates",
        DisplayName="Templates",
        Path="Shared Documents/Templates",
        LastModified="2025-12-21T10:00:00",
        Size=0,
        MediaType="application/vnd.ms-folder",
        IsFolder=True,
        ETag="{TEMPLATES-FOLDER-ETAG},1",
        FileLocator=None,
        site_id="site1",
        parent_id="01FOLDER001",
    )
    db._store[Folder].append(templates_folder)
    
    # Add HR folder
    hr_folder = Folder(
        Id="01FOLDER_HR",
        Name="HR",
        DisplayName="HR",
        Path="Shared Documents/HR",
        LastModified="2025-12-21T10:00:00",
        Size=0,
        MediaType="application/vnd.ms-folder",
        IsFolder=True,
        ETag="{HR-FOLDER-ETAG},1",
        FileLocator=None,
        site_id="site1",
        parent_id="01FOLDER001",
    )
    db._store[Folder].append(hr_folder)
    
    # Add employment verification template
    employment_template_content = """Employment Verification Letter

Date: {{Date}}
To Whom It May Concern,

This letter confirms that {{Employee Name}} is employed by HearthLine Goods, Inc.

Position: {{Job Title}}
Department: {{Department}}
Employment Start Date: {{Start Date}}
Current Salary: {{Salary}}

If you need any additional information, please contact our HR department.

Sincerely,
{{HR Manager Name}}
Human Resources Manager
HearthLine Goods, Inc."""

    employment_template = File(
        Id="01FILE_EMPLOYMENT_TEMPLATE",
        ItemId=101,
        Name="EmploymentVerificationTemplate.docx",
        DisplayName="Employment Verification Template",
        Path="Shared Documents/Templates/EmploymentVerificationTemplate.docx",
        LastModified="2025-12-21T10:00:00",
        Size=len(employment_template_content),
        MediaType="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        IsFolder=False,
        ETag="{EMPLOYMENT-TEMPLATE-ETAG},1",
        FileLocator=None,
        site_id="site1",
        folder_id="01FOLDER_TEMPLATES",
        Content=employment_template_content,
    )
    db._store[File].append(employment_template)
    
    # Add offer letter template with sections
    offer_template_content = """Job Offer Letter

Date: {{Date}}

Dear {{Candidate Name}},

# Position Details
We are pleased to offer you the position of {{Job Title}} in our {{Department}} department.

# Compensation
Your starting salary will be {{Salary}} per year, paid {{Pay Frequency}}.

# Benefits
You will be eligible for the following benefits:
{{Benefits}}

# Start Date
Your anticipated start date is {{Start Date}}.

Please sign and return this letter by {{Response Deadline}}.

Sincerely,
{{Hiring Manager Name}}
{{Hiring Manager Title}}"""

    offer_template = File(
        Id="01FILE_OFFER_TEMPLATE",
        ItemId=102,
        Name="OfferLetterTemplate.docx",
        DisplayName="Offer Letter Template",
        Path="Shared Documents/Templates/OfferLetterTemplate.docx",
        LastModified="2025-12-21T10:00:00",
        Size=len(offer_template_content),
        MediaType="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        IsFolder=False,
        ETag="{OFFER-TEMPLATE-ETAG},1",
        FileLocator=None,
        site_id="site1",
        folder_id="01FOLDER_TEMPLATES",
        Content=offer_template_content,
    )
    db._store[File].append(offer_template)
    
    # Add existing filled document
    filled_doc_content = """Employment Verification Letter

Date: 2025-11-15
To Whom It May Concern,

This letter confirms that John Doe is employed by HearthLine Goods, Inc.

Position: Senior Software Engineer
Department: Engineering
Employment Start Date: 2020-01-15
Current Salary: $120,000

If you need any additional information, please contact our HR department.

Sincerely,
Jane Smith
Human Resources Manager
HearthLine Goods, Inc."""

    filled_doc = File(
        Id="01FILE_FILLED_DOC",
        ItemId=103,
        Name="JohnDoe_EmploymentVerification.docx",
        DisplayName="John Doe Employment Verification",
        Path="Shared Documents/HR/JohnDoe_EmploymentVerification.docx",
        LastModified="2025-12-21T10:00:00",
        Size=len(filled_doc_content),
        MediaType="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        IsFolder=False,
        ETag="{FILLED-DOC-ETAG},1",
        FileLocator=None,
        site_id="site1",
        folder_id="01FOLDER_HR",
        Content=filled_doc_content,
    )
    db._store[File].append(filled_doc)
    
    return db


@pytest.fixture
def sample_fields():
    """Sample field values for template filling."""
    return {
        "Date": "2025-12-15",
        "Employee Name": "Alice Johnson",
        "Job Title": "Product Manager",
        "Department": "Product",
        "Start Date": "2024-03-01",
        "Salary": "$95,000",
        "HR Manager Name": "Robert Chen",
    }


@pytest.fixture
def sample_offer_fields():
    """Sample field values for offer letter template."""
    return {
        "Date": "2025-12-15",
        "Candidate Name": "Sarah Miller",
        "Job Title": "Data Analyst",
        "Department": "Analytics",
        "Salary": "$85,000",
        "Pay Frequency": "biweekly",
        "Benefits": "Health insurance, 401(k) matching, PTO",
        "Start Date": "2026-01-15",
        "Response Deadline": "2025-12-30",
        "Hiring Manager Name": "Michael Brown",
        "Hiring Manager Title": "Director of Analytics",
    }