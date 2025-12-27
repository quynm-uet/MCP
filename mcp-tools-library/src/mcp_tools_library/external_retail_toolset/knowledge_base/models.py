"""Knowledge Base models for external retail toolset."""

from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field


class ArticleCategory(str, Enum):
    """Article category types."""
    PRODUCT_INFO = "product_info"
    RETURNS_POLICY = "returns_policy"
    REFUND_POLICY = "refund_policy"
    SHIPPING_INFO = "shipping_info"
    WARRANTY_INFO = "warranty_info"
    WARRANTY_SUPPORT = "warranty_support"
    PAYMENT_INFO = "payment_info"
    PAYMENT_ISSUES = "payment_issues"
    ACCOUNT_HELP = "account_help"
    TECHNICAL_SUPPORT = "technical_support"
    GENERAL_FAQ = "general_faq"
    CUSTOMER_MANAGEMENT = "customer_management"
    MEMBERSHIP_SUPPORT = "membership_support"
    ORDER_MANAGEMENT = "order_management"
    ORDER_TRACKING = "order_tracking"
    INSTALLATION_SUPPORT = "installation_support"


class Article(BaseModel):
    """Knowledge base article."""
    
    id: str = Field(..., description="Unique identifier for the article")
    title: str = Field(..., description="Article title")
    content: str = Field(..., description="Full article content")
    category: ArticleCategory = Field(..., description="Article category")
    tags: list[str] = Field(default_factory=list, description="Article tags for filtering")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    view_count: int = Field(default=0, description="Number of times article was viewed")
    helpful_count: int = Field(default=0, description="Number of helpful votes")
    
    def get_id(self) -> str:
        """Return unique identifier for this article."""
        return self.id

