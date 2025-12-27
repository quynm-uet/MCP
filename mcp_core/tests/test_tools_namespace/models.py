"""Test models for namespace testing."""

from pydantic import BaseModel, Field


class TestItem(BaseModel):
    """Test item model for namespace testing."""
    
    id: str = Field(..., description="Unique identifier for the test item")
    name: str = Field(..., description="Name of the test item")
    value: int = Field(..., description="Numeric value of the test item")
    
    def get_id(self) -> str:
        """Return the unique identifier for this item."""
        return self.id


class TestCategory(BaseModel):
    """Test category model for namespace testing."""
    
    id: str = Field(..., description="Unique identifier for the category")
    title: str = Field(..., description="Title of the category")
    
    def get_id(self) -> str:
        """Return the unique identifier for this category."""
        return self.id

