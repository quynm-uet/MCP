import json
from typing import Any, Dict

from fastapi import HTTPException
from pydantic import BaseModel, Field


class EDIAS2ConnectionResult(BaseModel):
    connection_id: str = ""
    status: str = ""
    certificates: Dict[str, Any] = Field(default_factory=dict)
    test_results: Dict[str, Any] = Field(default_factory=dict)
    go_live_date: str = ""

    class Config:
        extra = "allow"


class AzureLogicAppsEDIAs2Handler:
    def __init__(self, database):
        self.database = database

    def query_edi_as2_connection(self, partner, protocol, document_types, test_mode) -> EDIAS2ConnectionResult:
        if isinstance(document_types, str):
            document_types_list = [d.strip() for d in document_types.split(",") if d.strip()]
        else:
            document_types_list = document_types or []
        rows = self.database.fetch_all("SELECT input_json, output_json FROM azure_logic_apps_edi_as2_cases", [])
        for row in rows:
            input_data = json.loads(row["input_json"])
            if (
                str(input_data.get("partner", "")).lower() == str(partner).lower()
                and str(input_data.get("protocol", "")).lower() == str(protocol).lower()
                and [str(x).lower() for x in input_data.get("document_types", [])] == [str(x).lower() for x in document_types_list]
                and bool(input_data.get("test_mode")) == bool(test_mode)
            ):
                output_data = json.loads(row["output_json"])
                result = {}

                result["connection_id"] = output_data.get("connection_id", "")
                result["status"] = output_data.get("status", "")
                result["go_live_date"] = output_data.get("go_live_date", "") or ""

                for field in EDIAS2ConnectionResult.model_fields:
                    if field in ("connection_id", "status", "go_live_date"):
                        continue
                    field_type = EDIAS2ConnectionResult.model_fields[field].type_ if hasattr(EDIAS2ConnectionResult.model_fields[field], "type_") else None
                    if field in output_data:
                        val = output_data[field]
                        if field in ("certificates", "test_results"):
                            if field == "test_results" and val is None:
                                result[field] = {}
                            else:
                                result[field] = val if isinstance(val, dict) and val is not None else {}
                        elif field_type is str:
                            result[field] = "" if val is None else (val if isinstance(val, str) else str(val))
                        elif field_type in [int, float]:
                            result[field] = val if isinstance(val, (int, float)) else 0
                        elif field_type is list:
                            result[field] = val if isinstance(val, list) else []
                        else:
                            result[field] = ""
                    else:
                        if field in ("certificates", "test_results"):
                            result[field] = {}
                        elif field_type is str:
                            result[field] = ""
                        elif field_type in [int, float]:
                            result[field] = 0
                        elif field_type is list:
                            result[field] = []
                        else:
                            result[field] = ""
                return EDIAS2ConnectionResult(**result)
        raise HTTPException(status_code=404, detail="No matching EDI/AS2 connection found")
