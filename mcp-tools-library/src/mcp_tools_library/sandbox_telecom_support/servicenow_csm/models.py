from enum import IntEnum, Enum
from typing import ClassVar, List, Optional, Annotated
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime

from mcp_core.db.unstable_field import UnstableField


# =========================
# Enums
# =========================

class CaseState(IntEnum):
    NEW = 1
    OPEN = 10
    AWAITING_INFO = 18
    RESOLVED = 6
    CLOSED = 3


class CaseCategory(IntEnum):
    QUESTION = 0
    ISSUE = 1
    REQUEST = 2


class Priority(IntEnum):
    CRITICAL = 1
    HIGH = 2
    MODERATE = 3
    LOW = 4


class Impact(IntEnum):
    HIGH = 1
    MEDIUM = 2
    LOW = 3


class Urgency(IntEnum):
    HIGH = 1
    MEDIUM = 2
    LOW = 3


class KBWorkflowState(str, Enum):
    """Knowledge Base article workflow state (compatible with Python 3.10+)."""
    DRAFT = "draft"
    REVIEW = "review"
    PUBLISHED = "published"
    RETIRED = "retired"


# =========================
# Models
# =========================

class CSMConsumer(BaseModel):
    table_name: ClassVar[str] = "csm_consumers"

    sys_id: str = Field(..., description="Primary key")
    first_name: str
    last_name: str
    email: str

    def get_id(self) -> str:
        return self.sys_id


class CustomerContact(BaseModel):
    table_name: ClassVar[str] = "customer_contacts"

    sys_id: str = Field(..., description="Primary key")
    first_name: str
    last_name: str
    email: str
    account: str
    account_name: str

    def get_id(self) -> str:
        return self.sys_id


class CustomerServiceCase(BaseModel):
    model_config = ConfigDict(extra="allow")
    table_name: ClassVar[str] = "sn_customerservice_cases"

    sys_id: str
    number: str

    short_description: Annotated[str, UnstableField()] = Field(
        ..., description="Brief case title"
    )
    description: Annotated[Optional[str], UnstableField()] = None

    consumer: Optional[str] = None
    account: Optional[str] = None
    contact: Optional[str] = None

    state: CaseState
    category: CaseCategory

    priority: Priority
    impact: Impact
    urgency: Urgency

    assignment_group: Optional[str] = None
    assigned_to: Optional[str] = None

    close_notes: Annotated[Optional[str], UnstableField()] = None
    close_code: Optional[str] = None

    comments: Annotated[List[str], UnstableField()] = Field(default_factory=list)
    work_notes: Annotated[List[str], UnstableField()] = Field(default_factory=list)

    opened_at: datetime
    resolved_at: Optional[datetime] = None
    closed_at: Optional[datetime] = None

    def get_id(self) -> str:
        return self.sys_id


class KnowledgeBaseArticle(BaseModel):
    table_name: ClassVar[str] = "kb_knowledge"

    sys_id: str
    number: str
    short_description: str
    text: str
    kb_category: Optional[str] = None
    workflow_state: KBWorkflowState

    def get_id(self) -> str:
        return self.sys_id


class LabelEntry(BaseModel):
    table_name: ClassVar[str] = "label_entry"

    sys_id: str
    case_sys_id: str
    tag_name: str

    def get_id(self) -> str:
        return self.sys_id


__all__ = [
    "CSMConsumer",
    "CustomerContact",
    "CustomerServiceCase",
    "KnowledgeBaseArticle",
    "LabelEntry",
    "CaseState",
    "CaseCategory",
    "Priority",
    "Impact",
    "Urgency",
    "KBWorkflowState",
]
