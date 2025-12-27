"""Database operations for SharePoint MCP server."""

from typing import Dict, List, Optional, Union

from mcp_core import InMemoryDatabase

# Import models from local module (orch_corporate_bank.sharepoint)
# NOT from the main sharepoint module to ensure class identity matches
from mcp_tools_library.orch_corporate_bank.sharepoint.models import (
    Site,
    File,
    Folder,
    List as SPList,
    ListItem,
)
from mcp_tools_library.orch_corporate_bank.sharepoint.utils import get_fixed_timestamp

# Define exports
__all__ = [
    "get_site_by_url",
    "get_folder_by_path",
    "get_folder_by_id",
    "get_subfolders",
    "get_files_in_folder",
    "get_list_by_name",
    "get_list_view",
    "add_file",
    "add_folder",
    "get_file_by_id",
    "get_file_by_path",
    "get_list_item_by_id",
    "get_list_items",
    "add_list_item",
    "update_list_item",
    "delete_list_item",
    "update_file",
    "delete_file",
]


def get_site_by_url(db: InMemoryDatabase, url: str) -> Optional[Site]:
    """Get a site by its URL."""
    sites = db.get_all(Site)
    return next((site for site in sites if site.url == url), None)


def get_file_by_id(db: InMemoryDatabase, file_id: str) -> Optional[File]:
    """Get a file by its ID."""
    return db.get_by_id(File, file_id)


def get_file_by_path(db: InMemoryDatabase, path: str) -> Optional[File]:
    """Get a file by its path."""
    files = db.get_all(File)
    return next((file for file in files if file.Path == path), None)


def get_folder_by_id(db: InMemoryDatabase, folder_id: str) -> Optional[Folder]:
    """Get a folder by its ID."""
    return db.get_by_id(Folder, folder_id)


def get_folder_by_path(db: InMemoryDatabase, site_url: str, path: str) -> Optional[Folder]:
    """Get a folder by its path within a site."""
    site = get_site_by_url(db, site_url)
    if not site:
        return None
    folders = db.get_all(Folder)
    return next(
        (folder for folder in folders
         if folder.site_id == site.id and folder.Path == path),
        None,
    )


def get_list_by_name(db: InMemoryDatabase, site_url: str, list_name: str) -> Optional[SPList]:
    """Get a list by its name within a site."""
    site = get_site_by_url(db, site_url)
    if not site:
        return None
    lists = db.get_all(SPList)
    return next(
        (sp_list for sp_list in lists
         if sp_list.site_id == site.id and sp_list.name == list_name),
        None,
    )


def get_list_view(list_obj: Optional[SPList], view_name: str) -> Optional[Dict[str, str]]:
    """Get a list view by its name within a list."""
    if not list_obj or not list_obj.views:
        return None
    for view in list_obj.views:
        if view.name == view_name:
            return {"name": view.name, "display_name": view.display_name}
    return None


def get_list_item_by_id(db: InMemoryDatabase, list_id: str, item_id: int) -> Optional[ListItem]:
    """Get a list item by its ID within a list."""
    list_items = db.get_all(ListItem)
    return next(
        (item for item in list_items
         if item.list_id == list_id and item.id == item_id),
        None,
    )


def get_list_items(
    db: InMemoryDatabase,
    list_id: str,
    filter_expr: Optional[str] = None,
    order_by: Optional[str] = None,
    top: Optional[int] = None,
) -> List[ListItem]:
    """Get list items with optional filtering, ordering, and pagination."""
    list_items = db.get_all(ListItem)
    result = [item for item in list_items if item.list_id == list_id]

    # Apply filtering if specified
    if filter_expr:
        result = _apply_odata_filter(result, filter_expr)

    # Apply ordering if specified
    if order_by:
        result = _apply_odata_ordering(result, order_by)

    # Apply pagination
    if top is not None and top > 0:
        result = result[:top]

    return result


def _apply_odata_filter(items: List[ListItem], filter_expr: str) -> List[ListItem]:
    """Apply OData filter expression to a list of items."""
    try:
        # Parse simple OData filters like "Status eq 'Completed'" or "Priority eq 'High'"
        parts = filter_expr.split(" eq ")
        if len(parts) != 2:
            return items  # Return unfiltered if we can't parse

        field_name = parts[0].strip()
        filter_value = parts[1].strip().strip("'\"")  # Remove quotes

        # Filter items based on field value
        filtered_items = []
        for item in items:
            item_dict = item.model_dump()
            if field_name in item_dict and str(item_dict[field_name]) == filter_value:
                filtered_items.append(item)

        return filtered_items
    except Exception:
        # If filtering fails for any reason, return original items
        return items


def _apply_odata_ordering(items: List[ListItem], order_by: str) -> List[ListItem]:
    """Apply OData orderby expression to a list of items."""
    try:
        # Parse orderby like "Title asc" or "Title desc"
        parts = order_by.strip().split()
        if len(parts) < 1:
            return items

        field_name = parts[0]
        direction = "asc"
        if len(parts) > 1 and parts[1].lower() == "desc":
            direction = "desc"

        # Sort items based on field value
        def sort_key(item: ListItem) -> Union[str, int, float]:
            item_dict = item.model_dump()
            value = item_dict.get(field_name, "")
            # Handle different data types for sorting
            if isinstance(value, str):
                return value.lower()  # Case-insensitive sorting for strings
            return value if isinstance(value, (int, float)) else ""

        reverse_order = direction == "desc"
        sorted_items = sorted(items, key=sort_key, reverse=reverse_order)

        return sorted_items
    except Exception:
        # If sorting fails for any reason, return original items
        return items


def get_files_in_folder(db: InMemoryDatabase, folder_id: str) -> List[File]:
    """Get all files within a folder."""
    files = db.get_all(File)
    return [file for file in files if file.folder_id == folder_id]


def get_subfolders(db: InMemoryDatabase, parent_folder_id: str) -> List[Folder]:
    """Get all subfolders within a folder."""
    folders = db.get_all(Folder)
    return [folder for folder in folders if folder.parent_id == parent_folder_id]


def add_file(db: InMemoryDatabase, file_data: File) -> File:
    """Add a new file to the database."""
    return db.create(file_data)


def update_file(db: InMemoryDatabase, file_id: str, updates: Dict[str, Union[str, int, bool, None]]) -> Optional[File]:
    """Update an existing file in the database."""
    existing_file = db.get_by_id(File, file_id)
    if not existing_file:
        return None

    # Create updated file with new values
    file_dict = existing_file.model_dump()
    file_dict.update(updates)
    file_dict["LastModified"] = get_fixed_timestamp()

    updated_file = File(**file_dict)
    return db.update(updated_file)


def delete_file(db: InMemoryDatabase, file_id: str) -> bool:
    """Delete a file from the database."""
    existing_file = db.get_by_id(File, file_id)
    if not existing_file:
        return False

    db.delete(existing_file)
    return True


def add_folder(db: InMemoryDatabase, folder_data: Folder) -> Folder:
    """Add a new folder to the database."""
    return db.create(folder_data)


def add_list_item(db: InMemoryDatabase, list_id: str, item_data: Dict[str, Union[str, int, bool, None]]) -> ListItem:
    """Add a new item to a list."""
    # Generate a new ID if not provided
    if "id" not in item_data:
        list_items = db.get_all(ListItem)
        existing_ids = [item.id for item in list_items if item.list_id == list_id]
        item_data["id"] = max(existing_ids, default=0) + 1

    item_data["list_id"] = list_id
    item_data["created"] = get_fixed_timestamp()
    item_data["modified"] = item_data["created"]

    list_item = ListItem(**item_data)
    return db.create(list_item)


def update_list_item(
    db: InMemoryDatabase, list_id: str, item_id: int, updates: Dict[str, Union[str, int, bool, None]]
) -> Optional[ListItem]:
    """Update an existing list item."""
    existing_item = get_list_item_by_id(db, list_id, item_id)
    if not existing_item:
        return None

    # Create updated item with new values
    item_dict = existing_item.model_dump()
    item_dict.update(updates)
    item_dict["modified"] = get_fixed_timestamp()

    updated_item = ListItem(**item_dict)
    return db.update(updated_item)


def delete_list_item(db: InMemoryDatabase, list_id: str, item_id: int) -> bool:
    """Delete a list item."""
    existing_item = get_list_item_by_id(db, list_id, item_id)
    if not existing_item:
        return False

    db.delete(existing_item)
    return True