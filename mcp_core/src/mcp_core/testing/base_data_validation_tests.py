"""Base class for validating initial data against Pydantic models.

This module provides an abstract base class for testing that initial data files
are valid according to their corresponding Pydantic model definitions.
"""

import json
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Dict, Type

from pydantic import BaseModel


class BaseDataValidationTests(ABC):
    """Abstract base class for data validation tests.
    
    Subclasses should implement:
    - get_data_file_path(): Return the path to the JSON data file
    - get_model_class(): Return the Pydantic model class
    
    Example:
        ```python
        class TestArticleDataValidation(BaseDataValidationTests):
            def get_data_file_path(self) -> Path:
                return Path(__file__).parent.parent / "initial_data" / "articles.json"
            
            def get_model_class(self) -> Type[BaseModel]:
                return Article
        ```
    """
    
    __test__ = False  # Don't run this base class as a test
    
    @abstractmethod
    def get_data_file_path(self) -> Path:
        """Return the path to the JSON data file to validate.
        
        Returns:
            Path to the JSON file containing initial data.
        """
        pass
    
    @abstractmethod
    def get_model_class(self) -> Type[BaseModel]:
        """Return the Pydantic model class to validate against.
        
        Returns:
            The Pydantic model class that data should conform to.
        """
        pass
    
    def test_data_file_exists(self):
        """Test that the data file exists."""
        data_path = self.get_data_file_path()
        assert data_path.exists(), f"Data file not found at {data_path}"
    
    def test_data_file_is_valid_json(self):
        """Test that the data file contains valid JSON."""
        data_path = self.get_data_file_path()
        try:
            with open(data_path, "r") as f:
                json.load(f)
        except json.JSONDecodeError as e:
            raise AssertionError(f"Data file is not valid JSON: {e}")
    
    def test_data_is_list(self):
        """Test that the data file contains a JSON array."""
        data_path = self.get_data_file_path()
        with open(data_path, "r") as f:
            data = json.load(f)
        assert isinstance(data, list), f"Data file should contain a JSON array, got {type(data).__name__}"
    
    def test_all_items_can_be_parsed_as_models(self):
        """Test that all items in the data file can be parsed as Pydantic models."""
        data_path = self.get_data_file_path()
        model_class = self.get_model_class()
        
        with open(data_path, "r") as f:
            data = json.load(f)
        
        parsing_errors = []
        for i, item_data in enumerate(data):
            try:
                model_class(**item_data)
            except Exception as e:
                parsing_errors.append({
                    "index": i,
                    "id": item_data.get("id", f"item_{i}"),
                    "error": str(e),
                    "error_type": type(e).__name__
                })
        
        if parsing_errors:
            error_summary = "\n".join([
                f"  [{err['index']}] {err['id']}: {err['error_type']}: {err['error']}"
                for err in parsing_errors
            ])
            raise AssertionError(
                f"Found {len(parsing_errors)} item(s) that failed to parse as {model_class.__name__}:\n"
                f"{error_summary}"
            )
    
    def test_all_items_have_unique_ids(self):
        """Test that all items have unique IDs."""
        data_path = self.get_data_file_path()
        
        with open(data_path, "r") as f:
            data = json.load(f)
        
        ids = []
        for i, item_data in enumerate(data):
            item_id = item_data.get("id")
            if item_id is not None:
                ids.append((i, item_id))
        
        # Find duplicates
        seen = set()
        duplicates = []
        for index, item_id in ids:
            if item_id in seen:
                duplicates.append((index, item_id))
            seen.add(item_id)
        
        if duplicates:
            duplicate_summary = "\n".join([
                f"  Index {index}: id={item_id}"
                for index, item_id in duplicates
            ])
            raise AssertionError(
                f"Found {len(duplicates)} duplicate ID(s):\n"
                f"{duplicate_summary}"
            )


class BaseEnumDataValidationTests(BaseDataValidationTests):
    """Extended base class for validating enum fields in data.
    
    In addition to basic validation, this class validates that enum fields
    in the data contain only valid enum values.
    
    Subclasses should implement:
    - get_data_file_path(): Return the path to the JSON data file
    - get_model_class(): Return the Pydantic model class
    - get_enum_field_mappings(): Return dict mapping field names to enum classes
    
    Example:
        ```python
        class TestArticleDataValidation(BaseEnumDataValidationTests):
            def get_data_file_path(self) -> Path:
                return Path(__file__).parent.parent / "initial_data" / "articles.json"
            
            def get_model_class(self) -> Type[BaseModel]:
                return Article
            
            def get_enum_field_mappings(self) -> Dict[str, Type[Enum]]:
                return {"category": ArticleCategory}
        ```
    """
    
    __test__ = False  # Don't run this base class as a test
    
    @abstractmethod
    def get_enum_field_mappings(self) -> Dict[str, Type]:
        """Return a mapping of field names to their enum classes.
        
        Returns:
            Dict mapping field name (str) to enum class type.
            Example: {"category": ArticleCategory, "status": OrderStatus}
        """
        pass
    
    def test_all_enum_fields_have_valid_values(self):
        """Test that all enum fields in data contain valid enum values."""
        data_path = self.get_data_file_path()
        enum_mappings = self.get_enum_field_mappings()
        
        with open(data_path, "r") as f:
            data = json.load(f)
        
        # Build a map of field -> valid values
        valid_values_map = {}
        for field_name, enum_class in enum_mappings.items():
            valid_values_map[field_name] = {e.value for e in enum_class}
        
        # Check each item's enum fields
        invalid_values = []
        for i, item_data in enumerate(data):
            for field_name, valid_values in valid_values_map.items():
                if field_name in item_data:
                    field_value = item_data[field_name]
                    if field_value not in valid_values:
                        invalid_values.append({
                            "index": i,
                            "id": item_data.get("id", f"item_{i}"),
                            "field": field_name,
                            "value": field_value,
                            "valid_values": sorted(valid_values)
                        })
        
        if invalid_values:
            error_summary = "\n".join([
                f"  [{err['index']}] {err['id']}.{err['field']} = '{err['value']}' (valid: {err['valid_values']})"
                for err in invalid_values
            ])
            raise AssertionError(
                f"Found {len(invalid_values)} item(s) with invalid enum values:\n"
                f"{error_summary}"
            )

