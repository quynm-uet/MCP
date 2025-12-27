from typing import Type, List
from datetime import datetime

from pydantic import BaseModel, Field, ConfigDict

from mcp_core import InMemoryDatabase, Tool
from ..models import Certification, Employee


class GetCertificationsInput(BaseModel):

    model_config = ConfigDict(extra="forbid")

    employee_id: str = Field(..., description="Employee identifier", examples=["EMP-00012345"])


class GetCertificationsOutput(BaseModel):

    model_config = ConfigDict(extra="forbid")

    certifications: List[dict] = Field(..., description="Array of certification records")


class GetCertificationsTool(Tool):

    @property
    def name(self) -> str:
        return "workday_api_get_certifications"

    @property
    def description(self) -> str:
        return "Retrieves all certifications for an employee including status and expiration dates."

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetCertificationsInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetCertificationsOutput

    async def run(self, db: InMemoryDatabase, request: GetCertificationsInput) -> GetCertificationsOutput:
        employee = db.get_by_id(Employee, request.employee_id)
        if employee is None:
            raise Tool.ExecutionError(f"Employee not found: employee_id='{request.employee_id}'")

        all_certifications = db.get_all(Certification)
        employee_certifications = [c for c in all_certifications if c.employee_id == request.employee_id]

        employee_certifications.sort(key=lambda c: c.expiration_date or datetime.max)

        certification_records = [cert.model_dump(mode='json') for cert in employee_certifications]

        return GetCertificationsOutput(certifications=certification_records)
