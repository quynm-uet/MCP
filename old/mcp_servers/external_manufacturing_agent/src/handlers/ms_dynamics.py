import json
from typing import Any, Dict, List

from fastapi import HTTPException
from pydantic import BaseModel, Field

from src.database import ExternalManufacturingDatabase


def replace_none_with_empty(val):
    if isinstance(val, dict):
        return {k: replace_none_with_empty(v) for k, v in val.items()}
    elif isinstance(val, list):
        return [replace_none_with_empty(v) for v in val]
    elif val is None:
        return ""
    return val


class IncomingItem(BaseModel):
    po_number: str = ""
    qty: int = 0
    eta: str = ""


class LocationItem(BaseModel):
    warehouse: str = ""
    zone: str = ""
    bin: str = ""
    qty: int = 0
    lot_number: str = ""


class InventoryItem(BaseModel):
    sku: str = ""
    gtin: str = ""
    description: str = ""
    available_qty: int = 0
    reserved_qty: int = 0
    quarantine_qty: int = 0
    incoming: List[IncomingItem] = Field(default_factory=list)
    locations: List[LocationItem] = Field(default_factory=list)
    reorder_point: int = 0
    safety_stock: int = 0
    abc_class: str = ""


class WMSInventoryResponse(BaseModel):
    inventory: List[InventoryItem] = Field(default_factory=list)


class PricingUpdateResponse(BaseModel):
    status: str
    updated_fields: List[str]
    message: str
    timestamp: str


class MSDynamicsCaseHandler:
    def __init__(
        self,
        database: ExternalManufacturingDatabase,
        table_name: str,
        response_model: BaseModel,
    ):
        self.database = database
        self.table_name = table_name
        self.response_model = response_model

    def query(self, **kwargs) -> BaseModel:
        if not any(v not in (None, "", [], False) for v in kwargs.values()):
            raise HTTPException(status_code=404, detail="No filter provided")

        rows = self.database.fetch_all(f"SELECT * FROM {self.table_name}", [])
        for row in rows:
            input_data = json.loads(row["input_json"])
            if self._input_matches(input_data, kwargs):
                output_data = replace_none_with_empty(json.loads(row["output_json"]))
                return self._build_response(output_data)

        raise HTTPException(status_code=404, detail="No matching case found")

    def _build_response(self, output_data: Dict[str, Any]) -> BaseModel:
        return self.response_model(**output_data)

    def _input_matches(self, case_input: dict, query: dict) -> bool:
        for k, v in query.items():
            if v in (None, "", [], False):
                continue
            if k not in case_input:
                return False
            case_val = case_input[k]
            if isinstance(v, list):
                if not isinstance(case_val, list):
                    case_val = [case_val]
                if v and isinstance(v[0], dict):
                    case_val_set = {json.dumps(item, sort_keys=True) for item in case_val}
                    v_set = {json.dumps(item, sort_keys=True) for item in v}
                    if case_val_set != v_set:
                        return False
                else:
                    if sorted(case_val) != sorted(v):
                        return False
            elif isinstance(v, dict):
                if not isinstance(case_val, dict):
                    return False
                if not self._dicts_match(case_val, v):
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


class MSDynamicsWMSHandler(MSDynamicsCaseHandler):
    def __init__(self, database: ExternalManufacturingDatabase):
        super().__init__(database, "ms_dynamics_wms_cases", WMSInventoryResponse)


class MSDynamicsPricingHandler(MSDynamicsCaseHandler):
    def __init__(self, database: ExternalManufacturingDatabase):
        super().__init__(database, "ms_dynamics_pricing_cases", PricingUpdateResponse)

    def _build_response(self, output_data: Dict[str, Any]) -> BaseModel:
        output_data.setdefault("status", "")
        output_data.setdefault("updated_fields", [])
        output_data.setdefault("message", "")
        output_data.setdefault("timestamp", "")
        return super()._build_response(output_data)
