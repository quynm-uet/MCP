import json
from typing import Union

from fastapi import HTTPException
from pydantic import BaseModel, Field

from src.database import ExternalManufacturingDatabase


class QMSComplianceResult(BaseModel):
    compliance_status: bool = False
    certificates: list[dict] = Field(default_factory=list)
    raw_output: dict = Field(default_factory=dict)


class AzureCosmosDBQMSHandler:
    def __init__(self, database: ExternalManufacturingDatabase):
        self.database = database

    def check_qms_compliance(
        self,
        part: Union[str, list[str], None] = None,
        standard: Union[str, list[str], None] = None,
        scope: str = None,
    ) -> QMSComplianceResult:
        if isinstance(part, list) and len(part) == 0:
            part = None
        if isinstance(standard, list) and len(standard) == 0:
            standard = None
        query = "SELECT * FROM qms_compliance_cases WHERE 1=1"
        params = []
        if part is not None:
            query += " AND part IS NOT NULL"
        if standard is not None:
            query += " AND standard IS NOT NULL"
        if scope is not None:
            query += " AND scope = ?"
            params.append(scope)
        rows = self.database.fetch_all(query, params)

        def match(val, db_val):
            if db_val is None:
                return False
            db_val = json.loads(db_val)
            if val is None:
                return True
            if isinstance(val, list):
                if isinstance(db_val, list):
                    return any(v in db_val for v in val)
                return any(v == db_val for v in val)
            else:
                if isinstance(db_val, list):
                    return val in db_val
                return val == db_val

        for row in rows:
            if part is not None and not match(part, row["part"]):
                continue
            if standard is not None and not match(standard, row["standard"]):
                continue
            output = json.loads(row["output_json"]) if row["output_json"] else {}
            return QMSComplianceResult(
                compliance_status=output.get("compliance_status", False),
                certificates=output.get("certificates", []),
                raw_output=output,
            )
        raise HTTPException(status_code=404, detail="No matching QMS compliance found.")
