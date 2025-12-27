from copy import deepcopy
import importlib
import json
import os
import sys
import time
import logging
from typing import Any, Dict, List, Optional, Tuple, Type, TypeVar

from pydantic import BaseModel

logger = logging.getLogger(__name__)

T = TypeVar("T", bound=BaseModel)


class InMemoryDatabase:
    """
    Generic in-memory database seeded from JSON files on init.
    Supports additional_sources for namespace-based tool sets.
    """

    def __init__(
        self,
        data_dir: Optional[str] = None,
        additional_sources: Optional[Dict[str, Tuple[str, str]]] = None,
        domain: Optional[str] = None,
        domain_version: Optional[str] = None
    ):
        """
        Initialize the database.

        Args:
            data_dir: Optional primary data directory (for src.db.* models).
                     If not provided, only additional_sources will be loaded.
            additional_sources: Dict mapping namespace -> (data_dir, module_prefix)
                Example: {"excel": ("/path/to/excel/data", "mcp_tools_library.excel.models")}
            domain: Domain identifier for this database instance
            domain_version: Version of the domain configuration
        """
        self.data_dir = data_dir or ""
        self.created_at_epoch_seconds: float = time.time()
        self._additional_sources = additional_sources or {}
        self.domain = domain
        self.domain_version = domain_version

        self._stem_to_model_cls: Dict[str, Type[BaseModel]] = {}
        self._model_cls_to_stem: Dict[Type[BaseModel], str] = {}
        self._store: Dict[Type[BaseModel], List[BaseModel]] = {}

        # Only discover and load from data_dir if it's provided
        if data_dir:
            self._discover_models()
            self._load_and_validate_all()

        # Discover and load models from additional sources (namespaces)
        for namespace, (ns_data_dir, module_prefix) in self._additional_sources.items():
            self._discover_namespace_models(namespace, ns_data_dir, module_prefix)

    @classmethod
    def from_state_dict(
        cls,
        state_dict: Dict[str, Any],
        domain: Optional[str] = None,
        domain_version: Optional[str] = None
    ) -> "InMemoryDatabase":
        """
        Create a new InMemoryDatabase instance from a state dictionary.

        This reconstructs the database from a dictionary produced by
        to_state_dict() method. Models are discovered
        based on the stems (keys) in the state dictionary rather than files.

        Args:
            state_dict: Dictionary mapping stem names to lists of item dictionaries
            domain: Domain identifier for this database instance
            domain_version: Version of the domain configuration

        Returns:
            New InMemoryDatabase instance with the provided state
        """
        # Create a new instance without calling __init__
        db = cls.__new__(cls)
        db.data_dir = ""  # No data directory needed for state-based creation
        db.created_at_epoch_seconds = time.time()
        db.domain = domain
        db.domain_version = domain_version

        # Initialize mappings
        db._stem_to_model_cls = {}
        db._model_cls_to_stem = {}
        db._store = {}

        # Discover models based on stems from state_dict
        db._discover_models_from_stems(list(state_dict.keys()))

        # Load data from state_dict
        for stem, raw_items in state_dict.items():
            if stem in db._stem_to_model_cls:
                model_cls = db._stem_to_model_cls[stem]
                validated_items = [db._validate_dict(model_cls, item) for item in raw_items]
                db._store[model_cls] = validated_items
            else:
                print(f"Warning: No model class found for stem '{stem}', skipping data")

        return db

    def validate(self, model_cls: Type[T]) -> Tuple[int, int]:
        raw_items = [self._to_raw(item) for item in self._store.get(model_cls, [])]
        validated = [self._validate_dict(model_cls, obj) for obj in raw_items]
        self._store[model_cls] = validated  # type: ignore[assignment]
        return (len(validated), len(raw_items))

    def get_all(self, model_cls: Type[T]) -> List[T]:
        """Get all items of a specific model type from the database."""
        items = self._store.get(model_cls, [])
        return list(items)  # type: ignore[return-value]

    def get_by_id(self, model_cls: Type[T], value: Any) -> Optional[T]:
        """Get a single item by its ID from the database."""
        items = self._store.get(model_cls, [])
        for item in items:
            if hasattr(item, "get_id") and item.get_id() == value:
                return item
        return None

    def create(self, obj: object) -> T:
        """Create a new object in the database, validating that the ID doesn't already exist."""
        if not hasattr(obj, "__class__"):
            raise ValueError("Object must have a class")

        model_cls = obj.__class__
        if not issubclass(model_cls, BaseModel):
            raise ValueError("Object must be a Pydantic BaseModel")

        if model_cls not in self._model_cls_to_stem:
            raise ValueError("Attempted to create object for an unknown model class")

        # Validate the object
        if isinstance(obj, BaseModel):
            validated = self._revalidate_instance(model_cls, obj)  # type: ignore[arg-type]
        elif isinstance(obj, dict):
            validated = self._validate_dict(model_cls, obj)
        else:
            raise ValueError("Object must be a Pydantic model or dict")

        # Check if ID already exists
        if hasattr(validated, "get_id"):
            existing = self.get_by_id(model_cls, validated.get_id())
            if existing is not None:
                raise ValueError(f"Object with ID {validated.get_id()} already exists")

        # Add to database
        existing_items = self._store.get(model_cls, [])
        new_items = list(existing_items) + [validated]
        self._store[model_cls] = new_items  # type: ignore[assignment]

        return validated

    def bulk_create(self, objects: List[object]) -> List[T]:
        """Create multiple objects in the database, validating that IDs don't already exist."""
        if not objects:
            return []

        # Get model class from first object
        first_obj = objects[0]
        if not hasattr(first_obj, "__class__"):
            raise ValueError("Objects must have a class")

        model_cls = first_obj.__class__
        if not issubclass(model_cls, BaseModel):
            raise ValueError("Objects must be Pydantic BaseModels")

        if model_cls not in self._model_cls_to_stem:
            raise ValueError("Attempted to create objects for an unknown model class")

        # Validate all objects and collect IDs
        validated_objects = []
        new_ids = set()

        for obj in objects:
            if obj.__class__ != model_cls:
                raise ValueError("All objects must be of the same model class")

            # Validate the object
            if isinstance(obj, BaseModel):
                validated = self._revalidate_instance(model_cls, obj)  # type: ignore[arg-type]
            elif isinstance(obj, dict):
                validated = self._validate_dict(model_cls, obj)
            else:
                raise ValueError("Objects must be Pydantic models or dicts")

            # Check for duplicate IDs in the batch
            if hasattr(validated, "get_id"):
                obj_id = validated.get_id()
                if obj_id in new_ids:
                    raise ValueError(f"Duplicate ID {obj_id} in bulk create batch")
                new_ids.add(obj_id)

                # Check if ID already exists in database
                existing = self.get_by_id(model_cls, obj_id)
                if existing is not None:
                    raise ValueError(f"Object with ID {obj_id} already exists")

            validated_objects.append(validated)

        # Add all to database
        existing_items = self._store.get(model_cls, [])
        new_items = list(existing_items) + validated_objects
        self._store[model_cls] = new_items  # type: ignore[assignment]

        return validated_objects

    def update(self, obj: object) -> T:
        """Update an existing object in the database, validating that the ID exists."""
        if not hasattr(obj, "__class__"):
            raise ValueError("Object must have a class")

        model_cls = obj.__class__
        if not issubclass(model_cls, BaseModel):
            raise ValueError("Object must be a Pydantic BaseModel")

        if model_cls not in self._model_cls_to_stem:
            raise ValueError("Attempted to update object for an unknown model class")

        # Validate the object
        if isinstance(obj, BaseModel):
            validated = self._revalidate_instance(model_cls, obj)  # type: ignore[arg-type]
        elif isinstance(obj, dict):
            validated = self._validate_dict(model_cls, obj)
        else:
            raise ValueError("Object must be a Pydantic model or dict")

        # Check if ID exists
        if not hasattr(validated, "get_id"):
            raise ValueError("Object must have a get_id() method for updates")

        obj_id = validated.get_id()
        existing_items = self._store.get(model_cls, [])

        # Find and replace the existing object
        updated_items = []
        found = False

        for item in existing_items:
            if hasattr(item, "get_id") and item.get_id() == obj_id:
                updated_items.append(validated)
                found = True
            else:
                updated_items.append(item)

        if not found:
            raise ValueError(f"Object with ID {obj_id} does not exist")

        self._store[model_cls] = updated_items  # type: ignore[assignment]

        return validated

    def delete(self, obj: object) -> None:
        """Delete an existing object from the database, validating that the ID exists."""
        if not hasattr(obj, "__class__"):
            raise ValueError("Object must have a class")

        model_cls = obj.__class__
        if not issubclass(model_cls, BaseModel):
            raise ValueError("Object must be a Pydantic BaseModel")

        if model_cls not in self._model_cls_to_stem:
            raise ValueError("Attempted to delete object for an unknown model class")

        # Get ID of object to delete
        if not hasattr(obj, "get_id"):
            raise ValueError("Object must have a get_id() method for deletion")

        obj_id = obj.get_id()
        existing_items = self._store.get(model_cls, [])

        # Filter out the object with matching ID
        updated_items = []
        found = False

        for item in existing_items:
            if hasattr(item, "get_id") and item.get_id() == obj_id:
                found = True
            else:
                updated_items.append(item)

        if not found:
            raise ValueError(f"Object with ID {obj_id} does not exist")

        self._store[model_cls] = updated_items  # type: ignore[assignment]

    def delete_by_id(self, model_cls: Type[T], obj_id: Any) -> None:
        """Delete an existing object from the database by its ID."""
        if model_cls not in self._model_cls_to_stem:
            raise ValueError("Attempted to delete object for an unknown model class")

        existing_items = self._store.get(model_cls, [])

        # Filter out the object with matching ID
        updated_items = []
        found = False

        for item in existing_items:
            if hasattr(item, "get_id") and item.get_id() == obj_id:
                found = True
            else:
                updated_items.append(item)

        if not found:
            raise ValueError(f"Object with ID {obj_id} does not exist")

        self._store[model_cls] = updated_items  # type: ignore[assignment]

    def bulk_delete(self, objects: List[object]) -> None:
        """Delete multiple objects from the database."""
        if not objects:
            return

        # Get model class from first object
        first_obj = objects[0]
        if not hasattr(first_obj, "__class__"):
            raise ValueError("Objects must have a class")

        model_cls = first_obj.__class__
        if not issubclass(model_cls, BaseModel):
            raise ValueError("Objects must be Pydantic BaseModels")

        if model_cls not in self._model_cls_to_stem:
            raise ValueError("Attempted to delete objects for an unknown model class")

        # Get IDs of objects to delete
        ids_to_delete = set()
        for obj in objects:
            if obj.__class__ != model_cls:
                raise ValueError("All objects must be of the same model class")

            if not hasattr(obj, "get_id"):
                raise ValueError("Objects must have a get_id() method for deletion")

            ids_to_delete.add(obj.get_id())

        existing_items = self._store.get(model_cls, [])

        # Filter out objects with matching IDs
        updated_items = [
            item for item in existing_items if not (hasattr(item, "get_id") and item.get_id() in ids_to_delete)
        ]

        # Check if all objects were found
        deleted_count = len(existing_items) - len(updated_items)
        if deleted_count != len(ids_to_delete):
            raise ValueError("Some objects to delete were not found in the database")

        self._store[model_cls] = updated_items  # type: ignore[assignment]

    def to_state_dict(self) -> Dict[str, Any]:
        """
        Get database state as a dictionary.

        Returns:
            Dictionary representation of database state mapping stem names
            to lists of item dictionaries
        """
        database_state = {}

        for model_cls in self._model_cls_to_stem.keys():
            stem = self._model_cls_to_stem[model_cls]
            items = self.get_all(model_cls)

            # Convert to raw dict format
            raw_items = []
            for item in items:
                try:
                    raw_dict = item.model_dump(mode='json')  # Pydantic v2
                except AttributeError:
                    raw_dict = item.dict()  # Pydantic v1
                raw_items.append(raw_dict)

            database_state[stem] = raw_items

        return database_state

    def copy(self) -> "InMemoryDatabase":
        new_obj = self.__class__.__new__(self.__class__)
        new_obj.data_dir = self.data_dir
        new_obj.created_at_epoch_seconds = time.time()
        new_obj.domain = self.domain
        new_obj.domain_version = self.domain_version
        new_obj._additional_sources = deepcopy(self._additional_sources)
        new_obj._stem_to_model_cls = deepcopy(self._stem_to_model_cls)
        new_obj._model_cls_to_stem = deepcopy(self._model_cls_to_stem)
        new_obj._store = deepcopy(self._store)
        return new_obj

    def _discover_models(self) -> None:
        for filename in os.listdir(self.data_dir):
            if not filename.endswith(".json"):
                continue
            stem = filename[:-5]
            module_name = f"src.db.{stem}"
            try:
                module = importlib.import_module(module_name)
            except ModuleNotFoundError:
                continue

            model_cls = self._resolve_primary_model_class(stem, module)
            if model_cls is None:
                continue

            self._stem_to_model_cls[stem] = model_cls
            self._model_cls_to_stem[model_cls] = stem

    def _discover_models_from_stems(self, stems: List[str]) -> None:
        """
        Discover model classes based on provided stem names.

        This method attempts to import model modules based on stem names
        rather than discovering from filesystem files.

        Args:
            stems: List of stem names to discover models for
        """
        for stem in stems:
            module_name = f"src.db.{stem}"
            try:
                module = importlib.import_module(module_name)
            except ModuleNotFoundError:
                print(f"Warning: No module found for stem '{stem}' at {module_name}")
                continue

            model_cls = self._resolve_primary_model_class(stem, module)
            if model_cls is None:
                print(f"Warning: No valid model class found in module {module_name}")
                continue

            self._stem_to_model_cls[stem] = model_cls
            self._model_cls_to_stem[model_cls] = stem

    def _discover_namespace_models(
        self, namespace: str, data_dir: str, module_prefix: str
    ) -> None:
        """
        Discover and load models from a namespace (e.g., from mcp_tools_library).

        Args:
            namespace: Namespace identifier (e.g., "excel")
            data_dir: Directory containing JSON data files for this namespace
            module_prefix: Python module path for models (e.g., "mcp_tools_library.excel.models")
        """
        if not os.path.exists(data_dir):
            logger.debug(f"Namespace '{namespace}' data directory does not exist: {data_dir}")
            return

        try:
            models_module = importlib.import_module(module_prefix)
        except ModuleNotFoundError:
            logger.warning(f"Cannot import models module '{module_prefix}' for namespace '{namespace}'")
            return

        # First, build a mapping of table_name -> model_cls for models that explicitly define table_name
        table_name_to_model: Dict[str, Type[BaseModel]] = {}
        for attr_name in dir(models_module):
            attr = getattr(models_module, attr_name)
            if isinstance(attr, type) and issubclass(attr, BaseModel) and attr is not BaseModel:
                # Check if model has explicit table_name attribute
                if hasattr(attr, 'table_name'):
                    table_name = getattr(attr, 'table_name')
                    if isinstance(table_name, str):
                        logger.debug(f"Found table_name for namespace '{namespace}': '{table_name}' -> {attr.__name__}")
                        table_name_to_model[table_name] = attr
        
        logger.debug(f"Built table_name_to_model for namespace '{namespace}': {list(table_name_to_model.keys())}")

        # Discover JSON files and map them to models
        for filename in os.listdir(data_dir):
            if not filename.endswith(".json"):
                continue

            # Use namespace prefix to avoid stem collisions
            base_stem = filename[:-5]
            prefixed_stem = f"{namespace}_{base_stem}"

            # First check if any model explicitly declares this as its table_name
            model_cls = table_name_to_model.get(base_stem)
            if model_cls is not None:
                logger.debug(f"Namespace '{namespace}': '{base_stem}' matched via table_name -> {model_cls.__name__}")
            else:
                # Fall back to automatic resolution
                logger.debug(f"Namespace '{namespace}': '{base_stem}' not in table_name_to_model, using fallback resolution")
                model_cls = self._resolve_primary_model_class(base_stem, models_module)
                if model_cls:
                    logger.debug(f"Namespace '{namespace}': '{base_stem}' resolved via fallback -> {model_cls.__name__}")
            
            if model_cls is None:
                logger.warning(f"No model class found for '{base_stem}' in '{module_prefix}'")
                continue

            # Register the model with prefixed stem
            self._stem_to_model_cls[prefixed_stem] = model_cls
            # Only set model_cls_to_stem if not already set (to avoid overwriting when same model is used for multiple stems)
            if model_cls not in self._model_cls_to_stem:
                self._model_cls_to_stem[model_cls] = prefixed_stem

            # Load and validate data
            json_path = os.path.join(data_dir, filename)
            raw_list = self._safe_read_json_array(json_path)
            validated_list = [self._validate_dict(model_cls, obj, json_path) for obj in raw_list]

            if model_cls in self._store:
                self._store[model_cls].extend(validated_list)
            else:
                self._store[model_cls] = validated_list

    def _load_and_validate_all(self) -> None:
        for stem, model_cls in self._stem_to_model_cls.items():
            json_path = os.path.join(self.data_dir, f"{stem}.json")
            raw_list = self._safe_read_json_array(json_path)
            validated_list = [self._validate_dict(model_cls, obj, json_path) for obj in raw_list]
            self._store[model_cls] = validated_list

    def _safe_read_json_array(self, path: str) -> List[Dict[str, Any]]:
        try:
            with open(path, "r") as f:
                data = json.load(f)
                if isinstance(data, list):
                    return data
                return []
        except FileNotFoundError:
            return []

    def _resolve_primary_model_class(self, stem: str, module: Any) -> Optional[Type[BaseModel]]:
        # First, try exact case-sensitive match (for cases like "IssueLink" -> IssueLink)
        exact_case_match = getattr(module, stem, None)
        if (
            isinstance(exact_case_match, type)
            and issubclass(exact_case_match, BaseModel)
            and exact_case_match is not BaseModel
        ):
            return exact_case_match

        # Second, try exact match with title case (without removing 's')
        exact_name = stem.title().replace("_", "")
        exact_match = getattr(module, exact_name, None)
        if isinstance(exact_match, type) and issubclass(exact_match, BaseModel) and exact_match is not BaseModel:
            return exact_match

        # Third, try removing 's' if it's likely a plural (but not for words ending in 'ss' like 'access', 'address')
        if stem.endswith("s") and not stem.endswith("ss"):
            singular = stem[:-1]
            preferred_name = singular.title().replace("_", "")
            preferred = getattr(module, preferred_name, None)
            if isinstance(preferred, type) and issubclass(preferred, BaseModel) and preferred is not BaseModel:
                return preferred

        # Finally, return the first BaseModel found
        for attr_name in dir(module):
            attr = getattr(module, attr_name)
            if isinstance(attr, type) and issubclass(attr, BaseModel) and attr is not BaseModel:
                return attr
        return None

    def _validate_dict(self, model_cls: Type[T], obj: Dict[str, Any], json_path: str = "unknown") -> T:
        try:
            return model_cls.model_validate(obj)  # type: ignore[attr-defined]
        except AttributeError:
            return model_cls.parse_obj(obj)  # type: ignore[no-any-return]

    def _revalidate_instance(self, model_cls: Type[T], instance: T) -> T:
        raw = self._to_raw(instance)
        return self._validate_dict(model_cls, raw)

    def _to_raw(self, instance: BaseModel) -> Dict[str, Any]:
        try:
            return instance.model_dump(mode='json')
        except AttributeError:
            return instance.dict()
