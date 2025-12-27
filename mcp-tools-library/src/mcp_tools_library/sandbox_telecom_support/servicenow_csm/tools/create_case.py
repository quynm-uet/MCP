from datetime import datetime, timezone
from typing import Type, Optional, Dict

from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool, InMemoryDatabase

from ..models import (
    CustomerServiceCase,
    CSMConsumer,
    CustomerContact,
    CaseCategory,
    CaseState,
    Priority,
    Impact,
    Urgency,
)


OPENED_AT = datetime(2025, 10, 1, 13, 0, 5, tzinfo=timezone.utc)

# Prefixes for deterministic ID generation
PREFIX_FOR_PREDGENERATED_IDS = "cons"  # Matches initial_data pattern (cons*, case*)
PREFIX_FOR_NEW_IDS = "casenew"  # For newly created cases


def generate_case_sys_id(existing_cases: list[CustomerServiceCase]) -> str:
    """
    Generate deterministic sys_id for new cases.
    Returns 32-character hex string in format: PREFIX + zero-padded counter.
    """
    existing_ids = {case.sys_id for case in existing_cases}
    count = 0
    
    while True:
        # Generate 32-char hex: 'casenew' (7 chars) + 25 hex digits
        new_id = f"{PREFIX_FOR_NEW_IDS}{count:025x}"
        if new_id not in existing_ids:
            return new_id
        count += 1


class CreateCaseInput(BaseModel):
    model_config = ConfigDict(extra="allow")

    short_description: Optional[str] = Field(
        None,
        description="Brief case title.",
        examples=["Internet connection is unstable"],
    )

    description: Optional[str] = Field(
        None,
        description="Detailed case description.",
        examples=["Customer reports frequent disconnections during peak hours."],
    )

    category: Optional[CaseCategory] = Field(
        None,
        description="Case category.",
        examples=[CaseCategory.ISSUE],
    )

    consumer: Optional[str] = Field(
        None,
        description="Reference to csm_consumer.sys_id.",
        examples=["cons000000000000000000000000000001"],
    )

    account: Optional[str] = Field(
        None,
        description="Account ID for B2B cases.",
        examples=["ACME-CORP-001"],
    )

    contact: Optional[str] = Field(
        None,
        description="Reference to customer_contact.sys_id.",
        examples=["cont000000000000000000000000000001"],
    )

    priority: Optional[Priority] = Field(
        None,
        description="Case priority level.",
        examples=[Priority.HIGH],
    )

    impact: Optional[Impact] = Field(
        None,
        description="Impact level of the issue.",
        examples=[Impact.HIGH],
    )

    urgency: Optional[Urgency] = Field(
        None,
        description="Urgency level of the issue.",
        examples=[Urgency.MEDIUM],
    )

    assignment_group: Optional[str] = Field(
        None,
        description="Assignment group responsible for handling the case.",
        examples=["NETWORK_SUPPORT_L2"],
    )

    assigned_to: Optional[str] = Field(
        None,
        description="Identifier of the agent assigned to the case.",
        examples=["agent_12345"],
    )


class CreateCaseOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    case: CustomerServiceCase


class CreateCaseTool(Tool):
    @property
    def name(self) -> str:
        return "create_case"

    @property
    def description(self) -> str:
        return "Create a new ServiceNow customer service case."

    @property
    def request_model(self) -> Type[BaseModel]:
        return CreateCaseInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return CreateCaseOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: CreateCaseInput,
    ) -> CreateCaseOutput:
        if not request.short_description:
            raise Tool.ExecutionError("missing_required_field")

        if request.category is None:
            raise Tool.ExecutionError("missing_required_field")

        if request.consumer:
            if not db.get_by_id(CSMConsumer, request.consumer):
                raise Tool.ExecutionError("consumer_not_found")

        if request.contact:
            if not db.get_by_id(CustomerContact, request.contact):
                raise Tool.ExecutionError("contact_not_found")

        existing_cases = db.get_all(CustomerServiceCase)
        
        # Generate deterministic sys_id
        sys_id = generate_case_sys_id(existing_cases)
        
        # Generate deterministic case number
        max_number = 0
        for case in existing_cases:
            try:
                num = int(case.number.replace("CS", ""))
                max_number = max(max_number, num)
            except ValueError:
                continue

        next_number = f"CS{str(max_number + 1).zfill(7)}"

        impact = request.impact or Impact.LOW
        urgency = request.urgency or Urgency.LOW

        if request.priority:
            priority = request.priority
        else:
            priority_matrix: Dict[tuple[int, int], Priority] = {
                (1, 1): Priority.CRITICAL,
                (1, 2): Priority.HIGH,
                (1, 3): Priority.MODERATE,
                (2, 1): Priority.HIGH,
                (2, 2): Priority.MODERATE,
                (2, 3): Priority.LOW,
                (3, 1): Priority.MODERATE,
                (3, 2): Priority.LOW,
                (3, 3): Priority.LOW,
            }
            priority = priority_matrix[(impact.value, urgency.value)]

        # Prepare base fields
        case_data = {
            "sys_id": sys_id,
            "number": next_number,
            "short_description": request.short_description,
            "description": request.description,
            "consumer": request.consumer,
            "account": request.account,
            "contact": request.contact,
            "state": CaseState.NEW,
            "category": request.category,
            "priority": priority,
            "impact": impact,
            "urgency": urgency,
            "assignment_group": request.assignment_group,
            "assigned_to": request.assigned_to,
            "close_notes": None,
            "close_code": None,
            "comments": [],
            "work_notes": [],
            "opened_at": OPENED_AT,
            "resolved_at": None,
            "closed_at": None,
        }
        
        # Add custom fields (u_*) from request
        request_dict = request.model_dump()
        for key, value in request_dict.items():
            if key.startswith("u_") and value is not None:
                case_data[key] = value
        
        new_case = CustomerServiceCase(**case_data)

        db.create(new_case)

        return CreateCaseOutput(case=new_case)
