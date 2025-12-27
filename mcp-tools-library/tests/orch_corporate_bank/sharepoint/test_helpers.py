"""Test helpers for SharePoint tests."""

from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.orch_corporate_bank.sharepoint.models import (
    Site,
    Folder,
    File,
    List as SPList,
    ListItem,
)


def create_test_db_with_models():
    """Create a test database with registered models and basic test data.
    
    Returns:
        InMemoryDatabase with registered models and test data.
    """
    db = InMemoryDatabase(data_dir=None)

    # Register model classes with the database
    db._stem_to_model_cls["sites"] = Site
    db._model_cls_to_stem[Site] = "sites"
    db._stem_to_model_cls["folders"] = Folder
    db._model_cls_to_stem[Folder] = "folders"
    db._stem_to_model_cls["files"] = File
    db._model_cls_to_stem[File] = "files"
    db._stem_to_model_cls["lists"] = SPList
    db._model_cls_to_stem[SPList] = "lists"
    db._stem_to_model_cls["list_items"] = ListItem
    db._model_cls_to_stem[ListItem] = "list_items"

    # Initialize stores for each model
    db._store[Site] = []
    db._store[Folder] = []
    db._store[File] = []
    db._store[SPList] = []
    db._store[ListItem] = []

    # Create test sites
    sites_data = [
        {
            "id": "site1",
            "url": "https://hearthlinegoods.sharepoint.com/sites/hr-policy-library",
            "title": "Documents Site",
            "description": "Site for document management",
        },
        {
            "id": "site2",
            "url": "https://hearthlinegoods.sharepoint.com/sites/finance-policy-library",
            "title": "Projects Site",
            "description": "Site for project management",
        },
        {
            "id": "site3",
            "url": "https://hearthlinegoods.sharepoint.com/sites/other-site",
            "title": "Other Site",
            "description": "Another site",
        },
    ]
    for site_data in sites_data:
        db._store[Site].append(Site(**site_data))

    # Create test folders
    folders_data = [
        {
            "Id": "01FOLDER001",
            "Name": "Shared Documents",
            "DisplayName": "Shared Documents",
            "Path": "Shared Documents",
            "LastModified": "2025-09-01T14:23:00Z",
            "Size": 0,
            "MediaType": "application/vnd.ms-folder",
            "IsFolder": True,
            "ETag": "{E6C3345D-7F9E-4123-AF3A-DA9CBCA3F1D7},1",
            "FileLocator": None,
            "site_id": "site1",
            "parent_id": None,
        },
        {
            "Id": "01FOLDER002",
            "Name": "Reports",
            "DisplayName": "Reports",
            "Path": "Shared Documents/Reports",
            "LastModified": "2025-09-02T14:23:00Z",
            "Size": 0,
            "MediaType": "application/vnd.ms-folder",
            "IsFolder": True,
            "ETag": "{F7D4456E-8E0F-5234-BG4B-EB0DDCB4G2E8},1",
            "FileLocator": None,
            "site_id": "site1",
            "parent_id": "01FOLDER001",
        },
        {
            "Id": "01FOLDER003",
            "Name": "Archive",
            "DisplayName": "Archive",
            "Path": "Shared Documents/Archive",
            "LastModified": "2025-09-03T14:23:00Z",
            "Size": 0,
            "MediaType": "application/vnd.ms-folder",
            "IsFolder": True,
            "ETag": "{G8E5567F-9F1G-6345-CH5C-FC1EEDC5H3F9},1",
            "FileLocator": None,
            "site_id": "site1",
            "parent_id": "01FOLDER001",
        },
        {
            "Id": "01FOLDER004",
            "Name": "2024",
            "DisplayName": "2024",
            "Path": "Shared Documents/Reports/2024",
            "LastModified": "2025-09-04T14:23:00Z",
            "Size": 0,
            "MediaType": "application/vnd.ms-folder",
            "IsFolder": True,
            "ETag": "{H9F6678G-0G2H-7456-DI6D-GD2FFED6I4G0},1",
            "FileLocator": None,
            "site_id": "site1",
            "parent_id": "01FOLDER002",
        },
        {
            "Id": "01FOLDER005",
            "Name": "Q1",
            "DisplayName": "Q1",
            "Path": "Shared Documents/Reports/2024/Q1",
            "LastModified": "2025-09-05T14:23:00Z",
            "Size": 0,
            "MediaType": "application/vnd.ms-folder",
            "IsFolder": True,
            "ETag": "{I0G7789H-1H3I-8567-EJ7E-HE3GGFE7J5H1},1",
            "FileLocator": None,
            "site_id": "site1",
            "parent_id": "01FOLDER004",
        },
        {
            "Id": "01FOLDER006",
            "Name": "Shared Documents",
            "DisplayName": "Shared Documents",
            "Path": "Shared Documents",
            "LastModified": "2025-09-01T14:23:00Z",
            "Size": 0,
            "MediaType": "application/vnd.ms-folder",
            "IsFolder": True,
            "ETag": "{J1H8890I-2I4J-9678-FK8F-IF4HHGF8K6I2},1",
            "FileLocator": None,
            "site_id": "site2",
            "parent_id": None,
        },
        {
            "Id": "01FOLDER007",
            "Name": "Shared Documents",
            "DisplayName": "Shared Documents",
            "Path": "Shared Documents",
            "LastModified": "2025-09-01T14:23:00Z",
            "Size": 0,
            "MediaType": "application/vnd.ms-folder",
            "IsFolder": True,
            "ETag": "{K2I9901J-3J5K-0789-GL9G-JG5IIHG9L7J3},1",
            "FileLocator": None,
            "site_id": "site3",
            "parent_id": None,
        },
    ]
    for folder_data in folders_data:
        db._store[Folder].append(Folder(**folder_data))

    # Create test files
    # NOTE: Content is stored as PLAIN TEXT (not base64) in orch_corporate_bank
    files_data = [
        {
            "Id": "01FILE001",
            "ItemId": 1,
            "Name": "Document.docx",
            "DisplayName": "Document",
            "Path": "Shared Documents/Reports/Document.docx",
            "LastModified": "2025-09-05T14:23:00Z",
            "Size": 12345,
            "MediaType": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            "IsFolder": False,
            "ETag": "{3D0A1234-0B16-45EA-8E9C-8A370002D9B4},1",
            "FileLocator": None,
            "site_id": "site1",
            "folder_id": "01FOLDER002",
            "Content": "This is the content of Document.docx file",
        },
        {
            "Id": "01FILE002",
            "ItemId": 2,
            "Name": "Q1Report.xlsx",
            "DisplayName": "Q1 Report",
            "Path": "Shared Documents/Reports/2024/Q1/Q1Report.xlsx",
            "LastModified": "2025-09-06T14:23:00Z",
            "Size": 23456,
            "MediaType": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            "IsFolder": False,
            "ETag": "{4E1B2345-1C27-56FB-9F0D-9B481113E0C5},1",
            "FileLocator": None,
            "site_id": "site1",
            "folder_id": "01FOLDER005",
            "Content": "This is the content of Q1Report.xlsx file",
        },
        {
            "Id": "01FILE003",
            "ItemId": 3,
            "Name": "Summary.pptx",
            "DisplayName": "Q1 Summary",
            "Path": "Shared Documents/Reports/2024/Summary.pptx",
            "LastModified": "2025-09-07T14:23:00Z",
            "Size": 34567,
            "MediaType": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
            "IsFolder": False,
            "ETag": "{5F2C3456-2D38-67FC-0G1E-0C592224H4F0},1",
            "FileLocator": None,
            "site_id": "site1",
            "folder_id": "01FOLDER004",
            "Content": "This is the content of Summary.pptx file",
        },
        {
            "Id": "01FILE004",
            "ItemId": 4,
            "Name": "OtherSiteFile.docx",
            "DisplayName": "Other Site File",
            "Path": "Shared Documents/OtherSiteFile.docx",
            "LastModified": "2025-09-08T14:23:00Z",
            "Size": 5000,
            "MediaType": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            "IsFolder": False,
            "ETag": "{6G3D4567-3E49-78GD-1H2F-1D603335I5G1},1",
            "FileLocator": None,
            "site_id": "site3",
            "folder_id": "01FOLDER007",
            "Content": "This is the content of OtherSiteFile.docx",
        },
        # Additional files for get_file_content tests
        {
            "Id": "01FILE21DF62FAE5640D8D",
            "ItemId": 5,
            "Name": "TestFile1.docx",
            "DisplayName": "Test File 1",
            "Path": "Shared Documents/TestFile1.docx",
            "LastModified": "2025-09-09T14:23:00Z",
            "Size": 3000,
            "MediaType": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            "IsFolder": False,
            "ETag": "{7H4E5678-4F50-89HE-2I3G-2E714446J6H2},1",
            "FileLocator": None,
            "site_id": "site1",
            "folder_id": "01FOLDER001",
            "Content": "This is test file 1 content for get_file_content tests",
        },
        {
            "Id": "01FILE77151EDFBCFC8316",
            "ItemId": 6,
            "Name": "TestFile2.docx",
            "DisplayName": "Test File 2",
            "Path": "Shared Documents/TestFile2.docx",
            "LastModified": "2025-09-10T14:23:00Z",
            "Size": 3500,
            "MediaType": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            "IsFolder": False,
            "ETag": "{8I5F6789-5G61-90IF-3J4H-3F825557K7I3},1",
            "FileLocator": None,
            "site_id": "site1",
            "folder_id": "01FOLDER001",
            "Content": "This is test file 2 content for get_file_content tests",
        },
        {
            "Id": "01FILE6C990C7B63E24A23",
            "ItemId": 7,
            "Name": "FinanceFile.docx",
            "DisplayName": "Finance File",
            "Path": "Shared Documents/FinanceFile.docx",
            "LastModified": "2025-09-11T14:23:00Z",
            "Size": 4000,
            "MediaType": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            "IsFolder": False,
            "ETag": "{9J6G7890-6H72-01JG-4K5I-4G936668L8J4},1",
            "FileLocator": None,
            "site_id": "site2",
            "folder_id": "01FOLDER006",
            "Content": "This is finance file content from site2",
        },
        {
            "Id": "01FILE675E2CA962CD2333",
            "ItemId": 8,
            "Name": "EmptyTestFile.txt",
            "DisplayName": "Empty Test File",
            "Path": "Shared Documents/EmptyTestFile.txt",
            "LastModified": "2025-09-12T14:23:00Z",
            "Size": 100,
            "MediaType": "text/plain",
            "IsFolder": False,
            "ETag": "{0K7H8901-7I83-12KH-5L6J-5H047779M9K5},1",
            "FileLocator": None,
            "site_id": "site1",
            "folder_id": "01FOLDER001",
            "Content": "This file has some content for testing",
        },
    ]
    for file_data in files_data:
        db._store[File].append(File(**file_data))

    # Create test lists
    lists_data = [
        {
            "id": "list1",
            "site_id": "site1",
            "name": "Shared Documents",
            "display_name": "Shared Documents",
            "properties": None,
            "views": None,
        },
        {
            "id": "list2",
            "site_id": "site1",
            "name": "Tasks",
            "display_name": "Tasks",
            "properties": None,
            "views": None,
        },
    ]
    for list_data in lists_data:
        db._store[SPList].append(SPList(**list_data))

    return db

