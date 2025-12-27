import json
from typing import List

from fastapi import HTTPException
from pydantic import BaseModel, Field

from src.database import ExternalManufacturingDatabase


def replace_none_with_empty_str(d):
    if isinstance(d, dict):
        return {k: replace_none_with_empty_str(v) for k, v in d.items()}
    elif isinstance(d, list):
        return [replace_none_with_empty_str(v) for v in d]
    elif d is None:
        return ""
    else:
        return d


class LabwareLIMSCertificateOutput(BaseModel):
    certificate_id: str = ""
    lot_number: str = ""
    material: dict = Field(default_factory=dict)
    manufacture_date: str = ""
    expiry_date: str = ""
    test_results: list = Field(default_factory=list)
    overall_status: str = ""
    certified_by: dict = Field(default_factory=dict)
    pdf_url: str = ""
    blockchain_hash: str = ""


class LabwareLIMSCertificatesHandler:
    def __init__(self, database: ExternalManufacturingDatabase):
        self.database = database

    def get_lims_certificate(
        self,
        lot_number: str = "",
        material_code: str = "",
        test_standards: List[str] = [],
        date_range_from: str = "",
        date_range_to: str = "",
        include_raw_data: int = 0,
        part_number: str = "",
    ) -> LabwareLIMSCertificateOutput:
        """
        Returns a LabwareLIMSCertificateOutput if found, otherwise raises HTTPException(404).
        """
        if (
            not any(
                [
                    lot_number,
                    material_code,
                    test_standards,
                    date_range_from,
                    date_range_to,
                    part_number,
                ]
            )
            and not include_raw_data
        ):
            raise HTTPException(status_code=404, detail="Certificate not found")
        query = "SELECT * FROM labware_lims_certificates WHERE 1=1"
        params = []
        if lot_number:
            query += " AND lot_number = ?"
            params.append(lot_number)
        if material_code:
            query += " AND material_code = ?"
            params.append(material_code)
        if test_standards:
            query += " AND test_standards = ?"
            params.append(json.dumps(test_standards))
        if date_range_from:
            query += " AND date_range_from = ?"
            params.append(date_range_from)
        if date_range_to:
            query += " AND date_range_to = ?"
            params.append(date_range_to)
        if include_raw_data is not None:
            query += " AND include_raw_data = ?"
            params.append(int(include_raw_data))
        if part_number:
            query += " AND part_number = ?"
            params.append(part_number)
        row = self.database.fetch_one(query, params)
        if row and row["output_json"]:
            data = json.loads(row["output_json"])
            data = replace_none_with_empty_str(data)
            return LabwareLIMSCertificateOutput(**data)
        raise HTTPException(status_code=404, detail="Certificate not found")
