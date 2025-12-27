import hashlib
import json
from datetime import datetime
import logging
from typing import Any, Dict

from ..db.database import InMemoryDatabase
from ..db.unstable_field import UnstableField
from ..tool import Tool

logger = logging.getLogger(__name__)


def _convert_datetime_to_str(data: Any) -> Any:
    """
    Recursively convert datetime objects to ISO format strings for JSON serialization.

    Args:
        data: Data structure that may contain datetime objects

    Returns:
        Data structure with datetime objects converted to strings
    """
    if isinstance(data, datetime):
        return data.isoformat()
    elif isinstance(data, dict):
        return {key: _convert_datetime_to_str(value) for key, value in data.items()}
    elif isinstance(data, list):
        return [_convert_datetime_to_str(item) for item in data]
    else:
        return data


def get_stable_database_state(db: InMemoryDatabase, exclude_unstable_fields: bool = True) -> Dict[str, Any]:
    """
    Creates a dictionary representing the database state with optional filtering of unstable fields.

    Args:
        db: The database instance
        exclude_unstable_fields: Whether to exclude fields marked with UnstableField

    Returns:
        Dictionary representing the stable database state
    """
    database_state = {}
    for model_cls in db._model_cls_to_stem.keys():
        stem = db._model_cls_to_stem[model_cls]
        raw_items = []

        # Get unstable fields for this model class if needed
        unstable_fields = UnstableField.extract_names(model_cls) if exclude_unstable_fields else []

        # Get all items for this model class
        items = db.get_all(model_cls)
        for item in items:
            try:
                raw_dict = item.model_dump(mode='json')
            except AttributeError:
                raw_dict = item.dict()

            # Remove unstable fields
            for field in unstable_fields:
                if field in raw_dict:
                    del raw_dict[field]

            raw_items.append(raw_dict)

        database_state[stem] = raw_items

    # Convert any datetime objects to strings before returning
    return _convert_datetime_to_str(database_state)


def calculate_database_hash(db: InMemoryDatabase, exclude_unstable_fields: bool = True) -> str:
    """
    Calculate a SHA-256 hash of the database state.

    Args:
        db: The database instance
        exclude_unstable_fields: Whether to exclude fields marked with UnstableField from the hash

    Returns:
        Hexadecimal string of the SHA-256 hash
    """
    database_state = get_stable_database_state(db, exclude_unstable_fields)
    # Serializable state is already returned by get_stable_database_state with datetime conversion
    json_str = json.dumps(database_state, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(json_str.encode("utf-8")).hexdigest()


async def apply_golden_set_to_database(
    db: InMemoryDatabase, test_case: Dict[str, Any], tools: Dict[str, Tool]
) -> InMemoryDatabase:
    tool_interactions = test_case.get("tool_interactions", [])
    result_db = db.copy()

    logger.info(f"Copied db: {result_db.to_state_dict()}")
    for interaction in tool_interactions:
        tool_name = interaction.get("tool")
        parameters = interaction.get("parameters", {})

        if not tool_name:
            continue

        tool = tools.get(tool_name)
        if tool is None:
            raise ValueError(f"Tool {tool_name} not found")

        try:
            await tool.run_with_validation(result_db, parameters)
        except Exception as e:
            logger.error(f"Error running tool {tool_name}: {e}")

    return result_db


def generate_deterministic_timestamp() -> str:
    """Generate a deterministic ISO 8601 timestamp for testing purposes."""
    # Use a fixed base timestamp and increment for deterministic behavior
    base_timestamp = datetime(2025, 9, 1, 12, 0, 0)
    return base_timestamp.isoformat() + "Z"
