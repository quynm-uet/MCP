"""Tests for validating initial data against models."""

import json
import pytest
from pathlib import Path
from typing import Dict, Type

from mcp_core.testing import BaseEnumDataValidationTests
from mcp_tools_library.external_retail_toolset.knowledge_base.models import (
    Article,
    ArticleCategory,
)


class TestArticleDataValidation(BaseEnumDataValidationTests):
    """Test that article initial data is valid according to model definitions.
    
    This test class uses the base validation framework to ensure:
    - Data file exists and is valid JSON
    - All items can be parsed as Article models
    - All enum fields (category) contain valid values
    - All items have unique IDs
    """
    
    __test__ = True
    
    def get_data_file_path(self) -> Path:
        """Get path to articles.json."""
        # Navigate from tests/external_retail_toolset/knowledge_base/ to src/
        test_dir = Path(__file__).parent
        src_dir = test_dir.parent.parent.parent / "src" / "mcp_tools_library" / "external_retail_toolset" / "knowledge_base"
        return src_dir / "initial_data" / "articles.json"
    
    def get_model_class(self) -> Type[Article]:
        """Return the Article model class."""
        return Article
    
    def get_enum_field_mappings(self) -> Dict[str, Type]:
        """Return mapping of enum fields to their enum classes."""
        return {
            "category": ArticleCategory
        }
    
    def test_all_enum_values_are_used_in_data(self):
        """Test that all enum values have at least one article (documentation test)."""
        articles_data_path = self.get_data_file_path()
        with open(articles_data_path, "r") as f:
            articles_data = json.load(f)
        
        # Get all categories used in data
        used_categories = {article_data.get("category") for article_data in articles_data}
        
        # Get all valid category values from enum
        all_categories = {category.value for category in ArticleCategory}
        
        # Find unused categories
        unused_categories = all_categories - used_categories
        
        # This is a warning test - it's good to have examples for all categories
        if unused_categories:
            pytest.skip(
                f"Warning: The following enum categories have no example articles: {sorted(unused_categories)}\n"
                f"Consider adding example articles for these categories."
            )

