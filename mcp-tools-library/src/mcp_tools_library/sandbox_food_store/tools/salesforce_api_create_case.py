from typing import Type, Optional
from datetime import datetime, timezone

from pydantic import BaseModel, Field, ConfigDict

from mcp_core import InMemoryDatabase, Tool
from ..models import (
    Case,
    Account,
    Contact,
    Asset,
    CaseType,
    CasePriority,
    CaseStatus,
    IncidentType,
    ApprovalStatus,
    CaseOrigin,
    PrimaryTag,
    ScheduleRequestType,
)

# Fixed time for repeatability
FIXED_CURRENT_TIME = datetime(2025, 12, 17, 10, 0, 0, tzinfo=timezone.utc)


class CreateCaseInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    store_number: str = Field(..., description="Store number", examples=["STR-00001234"])
    contact_employee_id: str = Field(..., description="Employee ID of the contact", examples=["EMP-00012345"])
    case_type: CaseType = Field(..., description="Case type", examples=["Facilities & Equipment"])
    priority: CasePriority = Field(..., description="Case priority", examples=["High"])
    subject: str = Field(..., description="Case subject", examples=["Espresso machine E3 error - store down"])
    description: str = Field(
        ...,
        description="Case description",
        examples=[
            "Primary espresso machine displaying E3 error code. Troubleshooting attempted. Store cannot serve espresso beverages."
        ],
    )
    asset_id: Optional[str] = Field(None, description="Asset identifier", examples=["AST-00012345"])
    store_down: Optional[bool] = Field(None, description="Store down flag", examples=[True])
    incident_type: Optional[IncidentType] = Field(
        None, description="Incident type", examples=["equipment_malfunction"]
    )


class CreateCaseOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    case_id: str = Field(..., description="Salesforce Case ID in format 500Xx############.")
    case_number: str = Field(..., description="Human-readable case number in format 00########.")
    status: CaseStatus = Field(..., description="Initial case status (New).")


class CreateCaseTool(Tool):
    @property
    def name(self) -> str:
        return "salesforce_api_create_case"

    @property
    def description(self) -> str:
        return (
            "Creates a new case in Salesforce Service Cloud with all required fields including type, priority, "
            "store reference, and contact information. Returns the generated case ID and case number."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return CreateCaseInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return CreateCaseOutput

    async def run(self, db: InMemoryDatabase, request: CreateCaseInput) -> CreateCaseOutput:
        if not request.store_number or not request.contact_employee_id or not request.case_type or not request.priority or not request.subject or not request.description:
            raise Tool.ExecutionError("Missing required parameters or invalid values.")

        account = next(
            (a for a in db.get_all(Account) if getattr(a, "account_number", None) == request.store_number),
            None,
        )
        if account is None:
            raise Tool.ExecutionError("Store or contact not found.")

        contact = next(
            (c for c in db.get_all(Contact) if getattr(c, "employee_id", None) == request.contact_employee_id),
            None,
        )
        if contact is None:
            raise Tool.ExecutionError("Store or contact not found.")

        if request.asset_id is not None:
            asset = db.get_by_id(Asset, request.asset_id)
            if asset is None:
                raise Tool.ExecutionError("Missing required parameters or invalid values.")

        existing_cases = db.get_all(Case)
        existing_case_ids = {c.id for c in existing_cases}
        existing_case_numbers = {c.case_number for c in existing_cases}

        case_id = self._generate_case_id(existing_case_ids)
        case_number = self._generate_case_number(existing_case_numbers)

        primary_tag = self._primary_tag_from_case_type(request.case_type)

        new_case = Case(
            id=case_id,
            case_number=case_number,
            type=request.case_type,
            reason=request.subject,
            priority=request.priority,
            status=CaseStatus.NEW,
            origin=CaseOrigin.PORTAL,
            contact_id=contact.id,
            account_id=account.id,
            store_number=request.store_number,
            equipment_asset_id=request.asset_id,
            store_down=bool(request.store_down) if request.store_down is not None else False,
            vendor_required=False,
            vendor_dispatched=False,
            resolution_category=None,
            store_ownership=getattr(account, "ownership_model"),
            store_tier=getattr(account, "store_tier"),
            equipment_category=None,
            warranty_status=None,
            estimated_repair_cost=None,
            approved_repair_cost=None,
            approval_status=ApprovalStatus.NOT_REQUIRED,
            approver_id=None,
            work_order_id=None,
            sla_tier=None,
            incident_type=request.incident_type if request.incident_type is not None else IncidentType.NOT_APPLICABLE,
            region=getattr(account, "region"),
            delivery_po_number=None,
            time_punch_date=None,
            schedule_request_type=ScheduleRequestType.NOT_APPLICABLE,
            primary_tag=primary_tag,
            created_date=FIXED_CURRENT_TIME,
            closed_date=None,
            pattern_incident_id=None,
        )
        db.create(new_case)

        return CreateCaseOutput(case_id=new_case.id, case_number=new_case.case_number, status=new_case.status)

    def _generate_case_id(self, existing_ids: set[str]) -> str:
        i = 0
        while True:
            candidate = f"500Xx{i:012d}"
            if candidate not in existing_ids:
                return candidate
            i += 1

    def _generate_case_number(self, existing_numbers: set[str]) -> str:
        i = 0
        while True:
            candidate = f"00{i:08d}"
            if candidate not in existing_numbers:
                return candidate
            i += 1

    def _primary_tag_from_case_type(self, case_type: CaseType) -> PrimaryTag:
        mapping = {
            "Facilities & Equipment": PrimaryTag.FACILITIES_EQUIPMENT,
            "Retail IT & POS": PrimaryTag.RETAIL_IT_POS,
            "Supply Chain & Inventory": PrimaryTag.SUPPLY_CHAIN,
            "HR & People Operations": PrimaryTag.HR_PEOPLE_OPS,
            "Safety & Compliance": PrimaryTag.SAFETY_COMPLIANCE,
            "Store Operations Support": PrimaryTag.STORE_OPERATIONS,
        }
        return mapping.get(case_type.value, PrimaryTag.STORE_OPERATIONS)