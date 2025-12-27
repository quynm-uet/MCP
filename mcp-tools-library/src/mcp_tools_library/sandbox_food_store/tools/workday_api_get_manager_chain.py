from typing import Type, Optional

from pydantic import BaseModel, Field, ConfigDict

from mcp_core import InMemoryDatabase, Tool
from ..models import Employee


class GetManagerChainInput(BaseModel):
    employee_id: str = Field(..., description="Employee identifier", examples=["EMP-00012345"])


class GetManagerChainOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    direct_manager: Optional[dict] = Field(None, description="Direct manager employee record.")
    district_manager: Optional[dict] = Field(None, description="District manager employee record.")
    regional_director: Optional[dict] = Field(None, description="Regional director employee record.")


class GetManagerChainTool(Tool):
    @property
    def name(self) -> str:
        return "workday_api_get_manager_chain"

    @property
    def description(self) -> str:
        return (
            "Retrieves the full management chain for an employee including direct manager, "
            "district manager, and regional director."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetManagerChainInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetManagerChainOutput

    async def run(self, db: InMemoryDatabase, request: GetManagerChainInput) -> GetManagerChainOutput:
        employee = db.get_by_id(Employee, request.employee_id)
        if employee is None:
            raise Tool.ExecutionError(f"Employee not found: employee_id='{request.employee_id}'")

        direct_manager: Optional[dict] = None
        district_manager: Optional[dict] = None
        regional_director: Optional[dict] = None

        if employee.manager_employee_id:
            direct_manager_obj = db.get_by_id(Employee, employee.manager_employee_id)
            if direct_manager_obj:
                direct_manager = direct_manager_obj.model_dump(mode='json')

        if employee.district_manager_employee_id:
            district_manager_obj = db.get_by_id(Employee, employee.district_manager_employee_id)
            if district_manager_obj:
                district_manager = district_manager_obj.model_dump(mode='json')

                if district_manager_obj.manager_employee_id:
                    regional_director_obj = db.get_by_id(Employee, district_manager_obj.manager_employee_id)
                    if regional_director_obj:
                        regional_director = regional_director_obj.model_dump(mode='json')

        return GetManagerChainOutput(
            direct_manager=direct_manager,
            district_manager=district_manager,
            regional_director=regional_director,
        )
