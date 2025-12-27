import hashlib
from typing import Type
from pydantic import BaseModel, Field, ConfigDict
import secrets
import string

from mcp_core import InMemoryDatabase, Tool
from ..models import Employee


class ResetCredentialsInput(BaseModel):
    employee_id: str = Field(..., description="Employee identifier", examples=["EMP-00012345"])
    system: str = Field(..., description="System type (pos, workday, or all)", examples=["pos"])
    reason: str = Field(..., description="Reason for credential reset", examples=["New hire credential provisioning issue"])


class ResetCredentialsOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    success: bool = Field(..., description="True if credentials were reset successfully.")
    temporary_password: str = Field(..., description="Temporary password for initial login (must be changed).")
    expiration_hours: int = Field(..., description="Hours until temporary password expires (typically 24).")


class ResetCredentialsTool(Tool):
    @property
    def name(self) -> str:
        return "workday_api_reset_credentials"

    @property
    def description(self) -> str:
        return (
            "Resets the system credentials for an employee, including POS login and other connected systems. "
            "Generates a temporary password that must be changed on first login."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return ResetCredentialsInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return ResetCredentialsOutput

    def _generate_temporary_password(
        self,
        *,
        employee_id: str,
        system: str,
        reason: str,
        length: int = 12,
    ) -> str:
        """
        Deterministically generate a temporary password based on input parameters.
        Ensures reproducible results for tests.
        """

        seed = f"{employee_id}:{system}:{reason}"
        digest = hashlib.sha256(seed.encode("utf-8")).hexdigest()

        alphabet = string.ascii_letters + string.digits
        chars = []

        for i in range(length - 1):
            idx = int(digest[i * 2 : i * 2 + 2], 16) % len(alphabet)
            chars.append(alphabet[idx])

        return "".join(chars) + "@"

    async def run(
        self,
        db: InMemoryDatabase,
        request: ResetCredentialsInput,
    ) -> ResetCredentialsOutput:

        employee = db.get_by_id(Employee, request.employee_id)
        if employee is None:
            raise Tool.ExecutionError(
                f"Employee not found: employee_id='{request.employee_id}'"
            )

        if request.system not in {"pos", "workday", "all"}:
            raise Tool.ExecutionError(
                f"Invalid system type: system='{request.system}'"
            )

        temporary_password = self._generate_temporary_password(
            employee_id=request.employee_id,
            system=request.system,
            reason=request.reason,
        )

        return ResetCredentialsOutput(
            success=True,
            temporary_password=temporary_password,
            expiration_hours=24,
        )
