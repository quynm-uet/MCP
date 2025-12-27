import json
from typing import List

from fastapi import HTTPException
from pydantic import BaseModel, Field

from src.database import ExternalManufacturingDatabase


def replace_none_with_empty(obj):
    if isinstance(obj, dict):
        return {k: replace_none_with_empty(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [replace_none_with_empty(v) for v in obj]
    elif obj is None:
        return ""
    return obj


class AssignedToModel(BaseModel):
    name: str = ""
    department: str = ""
    email: str = ""


class ContainmentActionModel(BaseModel):
    action: str = ""
    completed: bool = False
    date: str = ""


class QMSNonConformanceOutput(BaseModel):
    ncr_number: str = ""
    created_date: str = ""
    status: str = ""
    assigned_to: AssignedToModel = Field(default_factory=AssignedToModel)
    response_due: str = ""
    containment_actions: List[ContainmentActionModel] = Field(default_factory=list)
    d8_required: bool = False
    cost_impact: str = ""


class AzureServiceBusQMSHandler:
    def __init__(self, database: ExternalManufacturingDatabase):
        self.database = database

    def create_qms_nonconformance(self, **kwargs) -> QMSNonConformanceOutput:
        if not any(v not in (None, "", [], False) for v in kwargs.values()):
            raise HTTPException(status_code=404, detail="No filter provided")
        rows = self.database.fetch_all("SELECT * FROM azure_service_bus_qms_cases", [])
        for row in rows:
            input_data = json.loads(row["input_json"])
            if self._input_matches(input_data, kwargs):
                output_data = json.loads(row["output_json"])
                output_data = replace_none_with_empty(output_data)
                if not isinstance(output_data.get("assigned_to", None), dict):
                    output_data["assigned_to"] = {}
                if not isinstance(output_data.get("containment_actions", None), list):
                    output_data["containment_actions"] = []
                if not isinstance(output_data.get("d8_required", None), bool):
                    output_data["d8_required"] = False
                for k in [
                    "ncr_number",
                    "created_date",
                    "status",
                    "response_due",
                    "cost_impact",
                ]:
                    if k not in output_data or output_data[k] is None:
                        output_data[k] = ""
                if "cost_impact" in output_data:
                    output_data["cost_impact"] = str(output_data["cost_impact"]) if output_data["cost_impact"] != "" else ""
                return QMSNonConformanceOutput(**output_data)
        raise HTTPException(status_code=404, detail="No matching QMS Non-Conformance case found")

    def _input_matches(self, case_input: dict, query: dict) -> bool:
        for k, v in query.items():
            if v in (None, "", [], False):
                continue
            if k not in case_input:
                return False
            case_val = case_input[k]
            if isinstance(v, dict):
                if not isinstance(case_val, dict):
                    return False
                if not self._dicts_match(case_val, v):
                    return False
            elif isinstance(v, list):
                if not isinstance(case_val, list):
                    case_val = [case_val]
                if sorted(case_val) != sorted(v):
                    return False
            else:
                if case_val != v:
                    return False
        return True

    def _dicts_match(self, d1: dict, d2: dict) -> bool:
        for k, v in d2.items():
            if k not in d1:
                return False
            if isinstance(v, dict):
                if not isinstance(d1[k], dict):
                    return False
                if not self._dicts_match(d1[k], v):
                    return False
            elif isinstance(v, list):
                if not isinstance(d1[k], list):
                    return False
                if sorted(d1[k]) != sorted(v):
                    return False
            else:
                if d1[k] != v:
                    return False
        return True
