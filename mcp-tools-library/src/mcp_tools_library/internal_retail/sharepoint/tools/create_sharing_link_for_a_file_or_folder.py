"""Tool for creating sharing links for files or folders in SharePoint."""

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Type, Union
from urllib.parse import urlencode

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase
from pydantic import BaseModel, ConfigDict, Field

from ..models import Site, File, Folder, List as SPList, ListItem
from ..utils import generate_link_id


class SharingType(str, Enum):
    """Enum for sharing link types."""

    VIEW = "view"
    EDIT = "edit"


class SharingScope(str, Enum):
    """Enum for sharing link scopes."""

    ANONYMOUS = "anonymous"
    ORGANIZATION = "organization"


class CreateSharingLinkForAFileOrFolderInput(BaseModel):
    """Input model for the create_sharing_link_for_a_file_or_folder tool."""

    model_config = ConfigDict(extra="forbid")

    dataset: str = Field(
        ...,
        description="The SharePoint site URL",
        examples=["https://contoso.sharepoint.com/sites/siteA"],
    )
    table: str = Field(
        ..., description="The library name containing the item", examples=["Documents"]
    )
    id: int = Field(
        ..., description="Item id of the file or folder to share", examples=[101]
    )
    type: SharingType = Field(
        ...,
        description="The type of sharing link to create (view or edit)",
        examples=[SharingType.VIEW, SharingType.EDIT],
    )
    scope: SharingScope = Field(
        ...,
        description="The access scope for the sharing link",
        examples=[SharingScope.ANONYMOUS, SharingScope.ORGANIZATION],
    )
    expirationDateTime: Optional[str] = Field(
        None,
        description="Date/time after which the link expires (only for anonymous links)",
        examples=["2024-06-30T23:59:59Z"],
    )


class SharingLink(BaseModel):
    """Internal structure for sharing links."""

    model_config = ConfigDict(extra="forbid")

    webUrl: str = Field(
        ...,
        description="A link to the item",
        examples=[
            "https://contoso.sharepoint.com/:u:/r/sites/siteA/Documents/QuarterlyReport.pdf?e=abc123"
        ],
    )


class CreateSharingLinkForAFileOrFolderOutput(BaseModel):
    """Output model for the create_sharing_link_for_a_file_or_folder tool."""

    model_config = ConfigDict(extra="forbid")

    link: SharingLink = Field(..., description="Generated sharing link details")


class CreateSharingLinkForAFileOrFolderTool(Tool):
    """Tool for creating sharing links for files or folders in SharePoint."""

    @property
    def name(self) -> str:
        return "create_sharing_link_for_a_file_or_folder"

    @property
    def description(self) -> str:
        return "Creates a sharing link for a file or folder in SharePoint"

    @property
    def request_model(self) -> Type[BaseModel]:
        return CreateSharingLinkForAFileOrFolderInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return CreateSharingLinkForAFileOrFolderOutput

    # Use Enum values for validation
    VALID_TYPES = [t.value for t in SharingType]
    VALID_SCOPES = [s.value for s in SharingScope]

    async def run(
        self, db: InMemoryDatabase, request: CreateSharingLinkForAFileOrFolderInput
    ) -> CreateSharingLinkForAFileOrFolderOutput:
        """Creates a sharing link for a file or folder in SharePoint.

        Args:
            db: The database instance.
            request: The input data containing the dataset, table, item ID, type, scope, and optional expiration.

        Returns:
            A CreateSharingLinkForAFileOrFolderOutput containing the sharing link details.

        Raises:
            Exception: If the site does not exist, the list does not exist, the item does not exist,
                the item does not belong to the site, or parameters are invalid.
        """
        # Validate sharing type using Enum value
        if request.type.value not in self.VALID_TYPES:
            raise Tool.ExecutionError(
                f"Invalid sharing type: {request.type}. "
                f"Valid types are: {', '.join(self.VALID_TYPES)}"
            )

        # Validate scope using Enum value
        if request.scope.value not in self.VALID_SCOPES:
            raise Tool.ExecutionError(
                f"Invalid scope: {request.scope}. "
                f"Valid scopes are: {', '.join(self.VALID_SCOPES)}"
            )

        # Validate expiration date for anonymous links
        if (
            request.scope == SharingScope.ANONYMOUS
            and request.expirationDateTime is None
        ):
            # In a real implementation, we might enforce expiration for anonymous links
            # but for this mock, we'll just warn
            pass

        # Get the site ID from the URL
        site_id = self._get_site_id_from_url(db, request.dataset)
        if not site_id:
            raise Tool.ExecutionError(f"Site not found: {request.dataset}")

        # Validate list exists
        lists = db.get_all(SPList)
        list_obj = next(
            (
                list_item
                for list_item in lists
                if list_item.site_id == site_id
                and list_item.name == request.table
            ),
            None,
        )
        if not list_obj:
            raise Tool.ExecutionError(f"List not found: {request.table}")

        # Find the item by ID in the list
        items = db.get_all(ListItem)
        item = next(
            (
                item_entry
                for item_entry in items
                if item_entry.list_id == list_obj.id
                and item_entry.Id == request.id
            ),
            None,
        )

        folder_item = None
        file_item = None

        if not item:
            # If not found in list items, check files and folders
            files = db.get_all(File)
            folders = db.get_all(Folder)

            # Convert the numeric ID from tests to string for comparing with string IDs
            request_id_str = str(request.id)
            # Look for files/folders with either a matching numeric ItemId or a string Id that matches
            file_item = next(
                (
                    f
                    for f in files
                    if str(getattr(f, 'ItemId', '')) == request_id_str
                    or f.Id == request_id_str
                ),
                None,
            )
            folder_item = next(
                (
                    f
                    for f in folders
                    if str(getattr(f, 'ItemId', '')) == request_id_str
                    or f.Id == request_id_str
                ),
                None,
            )

            item_info = file_item or folder_item
            if not item_info:
                raise Tool.ExecutionError(f"Item with ID {request.id} not found")

            # Verify the item belongs to the site
            if item_info.site_id != site_id:
                raise Tool.ExecutionError(
                    f"Item {request.id} does not belong to site {request.dataset}"
                )

        # Check if a sharing link already exists for this item with the same parameters
        existing_link = self._find_existing_link(
            db, request.id, request.type, request.scope
        )
        if existing_link:
            return CreateSharingLinkForAFileOrFolderOutput(
                link=SharingLink(webUrl=existing_link["url"])
            )

        # Create a new sharing link
        is_folder = folder_item is not None
        link_url = self._create_link_url(
            db,
            request.dataset,
            request.id,
            request.type,
            request.scope,
            is_folder,
            request.expirationDateTime,
        )

        # Store the sharing link in the database
        self._store_sharing_link(db, request.id, request.type, request.scope, link_url)

        return CreateSharingLinkForAFileOrFolderOutput(
            link=SharingLink(webUrl=link_url)
        )

    def _get_site_id_from_url(
        self, db: InMemoryDatabase, site_url: str
    ) -> Optional[str]:
        """Gets the site ID from the URL.

        Args:
            db: The database instance.
            site_url: The SharePoint site URL.

        Returns:
            The site ID if found, None otherwise.
        """
        sites = db.get_all(Site)
        for site in sites:
            if site.url == site_url:
                return site.id
        return None

    def _find_item_by_id(
        self, db: InMemoryDatabase, item_id: str
    ) -> Optional[Union[File, Folder]]:
        """Finds a file or folder by ID.

        Args:
            db: The database instance.
            item_id: The ID of the item to find.

        Returns:
            The item if found, None otherwise.
        """
        # Check folders
        folders = db.get_all(Folder)
        for folder_entry in folders:
            if folder_entry.Id == item_id:
                return folder_entry

        # Check files
        files = db.get_all(File)
        for file_entry in files:
            if file_entry.Id == item_id:
                return file_entry

        return None

    def _find_existing_link(
        self,
        db: InMemoryDatabase,
        item_id: Union[int, str],
        link_type: SharingType,
        scope: SharingScope,
    ) -> Optional[Dict[str, Any]]:
        """Finds an existing sharing link for an item.

        Args:
            db: The database instance.
            item_id: The ID of the item.
            link_type: The type of sharing link.
            scope: The access scope.

        Returns:
            The sharing link if found, None otherwise.
        """
        # Sharing links are stored as raw dicts under string key
        sharing_links = db._store.get("sharing_links", [])
        for sharing_link in sharing_links:
            if (
                str(sharing_link.get("item_id")) == str(item_id)
                and sharing_link.get("type") == link_type.value
                and sharing_link.get("scope") == scope.value
            ):
                return sharing_link
        return None

    def _create_link_url(
        self,
        db: InMemoryDatabase,
        site_url: str,
        item_id: Union[int, str],
        link_type: SharingType,
        scope: SharingScope,
        is_folder: bool,
        expiration_date_time: Optional[str] = None,
    ) -> str:
        """Creates a sharing link URL.

        Args:
            site_url: The SharePoint site URL.
            item_id: The ID of the item.
            link_type: The type of sharing link.
            scope: The access scope.
            is_folder: Whether the item is a folder.
            expiration_date_time: Optional expiration date/time.

        Returns:
            The sharing link URL.
        """
        # Create query parameters
        params = {
            "type": link_type.value,
            "scope": scope.value,
        }

        if is_folder:
            params["folderid"] = str(item_id)
        else:
            params["docid"] = str(item_id)

        if expiration_date_time:
            params["expiry"] = expiration_date_time

        # Generate a sequential token to simulate a real sharing link
        sharing_links = db._store.get("sharing_links", [])
        link_counter = len(sharing_links) if sharing_links else 0
        token = f"token{link_counter:06d}"
        params["e"] = token

        # Create link URL format to match SharePoint sharing links
        link_url = f"{site_url}/:u:/r/{params.pop('docid', params.pop('folderid', ''))}?{urlencode(params)}"
        return link_url

    def _store_sharing_link(
        self,
        db: InMemoryDatabase,
        item_id: Union[int, str],
        link_type: SharingType,
        scope: SharingScope,
        url: str,
    ) -> None:
        """Stores a sharing link in the database.

        Args:
            db: The database instance.
            item_id: The ID of the item.
            link_type: The type of sharing link.
            scope: The access scope.
            url: The sharing link URL.
        """
        # Get existing sharing links (using string key since no model)
        if "sharing_links" not in db._store:
            db._store["sharing_links"] = []
        sharing_links = db._store["sharing_links"]

        # Create a new sharing link
        new_link = {
            "id": generate_link_id(sharing_links),
            "item_id": item_id,
            "type": link_type.value,
            "scope": scope.value,
            "url": url,
            "created_at": datetime.utcnow().isoformat(),
        }

        sharing_links.append(new_link)
        db._store["sharing_links"] = sharing_links
