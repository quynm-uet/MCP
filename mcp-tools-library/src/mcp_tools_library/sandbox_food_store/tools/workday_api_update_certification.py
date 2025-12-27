from typing import Type, Optional
from datetime import datetime

from pydantic import BaseModel, Field, ConfigDict

from mcp_core import InMemoryDatabase, Tool
from ..models import Certification, CertificationType, CertificationStatus


class UpdateCertificationInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    employee_id: str = Field(..., description="Employee identifier", examples=["EMP-00012345"])
    certification_type: CertificationType = Field(..., description="Type of certification", examples=["food_handler"])
    status: CertificationStatus = Field(..., description="New status for the certification", examples=["active"])
    expiration_date: Optional[datetime] = Field(
        None, description="New expiration datetime", examples=["2026-12-05T00:00:00"]
    )


class UpdateCertificationOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    success: bool = Field(..., description="True if certification was updated")


class UpdateCertificationTool(Tool):
    @property
    def name(self) -> str:
        return "workday_api_update_certification"

    @property
    def description(self) -> str:
        return (
            "Updates the status and/or expiration date of an employee certification, "
            "such as marking it renewed or expired."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return UpdateCertificationInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return UpdateCertificationOutput

    async def run(self, db: InMemoryDatabase, request: UpdateCertificationInput) -> UpdateCertificationOutput:
        certifications = db.get_all(Certification)

        matching_cert = None
        for cert in certifications:
            if cert.employee_id == request.employee_id and cert.certification_type == request.certification_type:
                matching_cert = cert
                break

        if matching_cert is None:
            raise Tool.ExecutionError(
                f"Employee or certification not found: employee_id='{request.employee_id}', "
                f"certification_type='{request.certification_type.value}'"
            )

        matching_cert.status = request.status

        if request.expiration_date is not None:
            matching_cert.expiration_date = request.expiration_date

        db.update(matching_cert)

        return UpdateCertificationOutput(success=True)
