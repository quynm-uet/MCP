"""Pydantic models for SharePoint MCP server."""

from datetime import datetime
from typing import Dict, Optional

from pydantic import BaseModel, ConfigDict, Field


class BlobMetadata(BaseModel):
    """Blob metadata representing the properties of a file or folder in SharePoint."""

    model_config = ConfigDict(extra="forbid")

    Id: str = Field(..., description="The unique id of the file or folder.")
    Name: str = Field(..., description="The name of the file or folder.")
    DisplayName: str = Field(..., description="The display name of the file or folder.")
    Path: str = Field(..., description="The path of the file or folder.")
    LastModified: datetime = Field(
        ..., description="The date and time the file or folder was last modified."
    )
    Size: int = Field(..., description="The size of the file or folder.")
    MediaType: str = Field(..., description="The media type of the file or folder.")
    IsFolder: bool = Field(
        ...,
        description="A boolean value (true, false) to indicate whether or not the blob is a folder.",
    )
    ETag: str = Field(..., description="The etag of the file or folder.")
    FileLocator: Optional[str] = Field(
        None, description="The filelocator of the file or folder."
    )
    
    def get_id(self) -> str:
        """Return the unique identifier for this blob metadata"""
        return self.Id


class BlobMetadataResponse(BaseModel):
    """Represents blob datasets metadata response."""

    model_config = ConfigDict(extra="forbid")

    Id: str = Field(..., description="The unique id of the file or folder.")
    Name: str = Field(..., description="The name of the file or folder.")
    DisplayName: str = Field(..., description="The display name of the file or folder.")
    Path: str = Field(..., description="The path of the file or folder.")
    LastModified: datetime = Field(
        ..., description="The date and time the file or folder was last modified."
    )
    Size: int = Field(..., description="The size of the file or folder.")
    MediaType: str = Field(..., description="The media type of the file or folder.")
    IsFolder: bool = Field(
        ...,
        description="A boolean value (true, false) to indicate whether or not the blob is a folder.",
    )
    ETag: str = Field(..., description="The etag of the file or folder.")
    FileLocator: Optional[str] = Field(
        None, description="The filelocator of the file or folder."
    )
    
    def get_id(self) -> str:
        """Return the unique identifier for this blob metadata response"""
        return self.Id


class SPBlobMetadataResponse(BaseModel):
    """The SharePoint version of the BlobMetadataResponse extends the object by adding some additional fields."""

    model_config = ConfigDict(extra="forbid")

    ItemId: Optional[int] = Field(
        None,
        description="The value that can be used to Get or Update file properties in libraries.",
    )
    Id: str = Field(..., description="The unique id of the file or folder.")
    Name: str = Field(..., description="The name of the file or folder.")
    DisplayName: str = Field(..., description="The display name of the file or folder.")
    Path: str = Field(..., description="The path of the file or folder.")
    LastModified: datetime = Field(
        ..., description="The date and time the file or folder was last modified."
    )
    Size: int = Field(..., description="The size of the file or folder.")
    MediaType: str = Field(..., description="The media type of the file or folder.")
    IsFolder: bool = Field(
        ...,
        description="A boolean value (true, false) to indicate whether or not the blob is a folder.",
    )
    ETag: str = Field(..., description="The etag of the file or folder.")
    FileLocator: Optional[str] = Field(
        None, description="The filelocator of the file or folder."
    )
    
    def get_id(self) -> str:
        """Return the unique identifier for this SharePoint blob metadata response"""
        return self.Id


class SPListItemAttachment(BaseModel):
    """SharePoint list item attachment."""

    model_config = ConfigDict(extra="forbid")

    Id: str = Field(..., description="File identifier.")
    AbsoluteUri: str = Field(..., description="Link to attachment.")
    DisplayName: str = Field(..., description="Name.")
    
    def get_id(self) -> str:
        """Return the unique identifier for this attachment"""
        return self.Id


class SharingLink(BaseModel):
    """Internal structure for sharing links."""

    model_config = ConfigDict(extra="forbid")

    webUrl: str = Field(..., description="A link to the item.")


class SharingLinkPermission(BaseModel):
    """Internal structure for sharing links permissions."""

    model_config = ConfigDict(extra="forbid")

    link: SharingLink = Field(..., description="Internal structure for sharing links.")


class Table(BaseModel):
    """Represents a table (SharePoint list or library)."""

    model_config = ConfigDict(extra="forbid")

    Name: str = Field(
        ..., description="The name of the table. The name is used at runtime."
    )
    DisplayName: str = Field(..., description="The display name of the table.")
    DynamicProperties: Optional[Dict[str, str]] = Field(
        None,
        description="Additional table properties provided by the connector to clients.",
    )
    
    def get_id(self) -> str:
        """Return the unique identifier for this table"""
        return self.Name


class Site(BaseModel):
    """Represents a SharePoint site."""

    model_config = ConfigDict(extra="allow")

    id: str = Field(..., description="The unique id of the site.")
    url: str = Field(..., description="The URL of the site.")
    title: str = Field(..., description="The title of the site.")
    description: Optional[str] = Field(None, description="The description of the site.")

    def get_id(self) -> str:
        """Return the unique identifier for this site."""
        return self.id


class ListView(BaseModel):
    """Represents a SharePoint list view."""

    model_config = ConfigDict(extra="allow")

    name: str = Field(..., description="The name of the view.")
    display_name: str = Field(..., description="The display name of the view.")


class List(BaseModel):
    """Represents a SharePoint list."""

    model_config = ConfigDict(extra="allow")

    id: str = Field(..., description="The unique id of the list.")
    site_id: str = Field(..., description="The id of the site containing this list.")
    name: str = Field(..., description="The name of the list.")
    display_name: str = Field(..., description="The display name of the list.")
    properties: Optional[Dict[str, str]] = Field(None, description="Additional list properties.")
    views: Optional[list[ListView]] = Field(None, description="List views.")

    def get_id(self) -> str:
        """Return the unique identifier for this list."""
        return self.id


class ListItem(BaseModel):
    """Represents an item in a SharePoint list."""

    model_config = ConfigDict(extra="allow")

    id: int = Field(..., description="The unique id of the list item.")
    list_id: str = Field(..., description="The id of the list containing this item.")

    def get_id(self) -> str:
        """Return the unique identifier for this list item."""
        return f"{self.list_id}_{self.id}"


class File(BaseModel):
    """Represents a file in SharePoint.
    
    Note: In orch_corporate_bank implementation, the Content field stores TEXT (decoded),
    not base64. The base64 conversion happens at the API boundary via file_converting tools.
    """

    model_config = ConfigDict(extra="allow")

    Id: str = Field(..., description="The unique id of the file.")
    Name: str = Field(..., description="The name of the file.")
    DisplayName: str = Field(..., description="The display name of the file.")
    Path: str = Field(..., description="The path of the file.")
    LastModified: str = Field(..., description="The date and time the file was last modified.")
    Size: int = Field(..., description="The size of the file.")
    MediaType: str = Field(..., description="The media type of the file.")
    IsFolder: bool = Field(..., description="Whether this is a folder.")
    ETag: str = Field(..., description="The etag of the file.")
    FileLocator: Optional[str] = Field(None, description="The filelocator of the file.")
    site_id: Optional[str] = Field(None, description="The id of the site containing this file.")
    folder_id: Optional[str] = Field(None, description="The id of the folder containing this file.")
    ItemId: Optional[int] = Field(None, description="The item id in the library.")
    Content: Optional[str] = Field(
        None, 
        description="The text content of the file (stored as plain text, not base64)."
    )

    def get_id(self) -> str:
        """Return the unique identifier for this file."""
        return self.Id


class Folder(BaseModel):
    """Represents a folder in SharePoint."""

    model_config = ConfigDict(extra="allow")

    Id: str = Field(..., description="The unique id of the folder.")
    Name: str = Field(..., description="The name of the folder.")
    DisplayName: str = Field(..., description="The display name of the folder.")
    Path: str = Field(..., description="The path of the folder.")
    LastModified: str = Field(..., description="The date and time the folder was last modified.")
    Size: int = Field(..., description="The size of the folder.")
    MediaType: str = Field(..., description="The media type of the folder.")
    IsFolder: bool = Field(..., description="Whether this is a folder (always true).")
    ETag: str = Field(..., description="The etag of the folder.")
    FileLocator: Optional[str] = Field(None, description="The filelocator of the folder.")
    site_id: Optional[str] = Field(None, description="The id of the site containing this folder.")
    parent_id: Optional[str] = Field(None, description="The id of the parent folder.")

    def get_id(self) -> str:
        """Return the unique identifier for this folder."""
        return self.Id