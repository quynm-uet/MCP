import json
from typing import List

from fastapi import HTTPException
from pydantic import BaseModel

from src.database import ExternalManufacturingDatabase


class PowerBIReportResult(BaseModel):
    test_case_id: str = ""
    report_id: str = ""
    url: str = ""
    file_size: str = ""
    expiration: str = ""
    insights: dict = {}


class PowerBIReportHandler:
    def __init__(self, database: ExternalManufacturingDatabase):
        self.database = database

    def generate_powerbi_report(
        self,
        report_type: str = "",
        period: str = "",
        metrics: List[str] = [],
        format: str = "",
        data: str = "",
        partner_id: str = "",
        dashboard_access_url: str = "",
    ) -> PowerBIReportResult:
        where_clauses = []
        params = []
        if report_type:
            where_clauses.append("report_type = ?")
            params.append(report_type)
        if period:
            where_clauses.append("period = ?")
            params.append(period)
        if format:
            where_clauses.append("format = ?")
            params.append(format)
        where_sql = " AND ".join(where_clauses) if where_clauses else "1=1"
        query = f"SELECT output_json, metrics FROM power_bi_reports WHERE {where_sql}"
        rows = self.database.fetch_all(query, params)
        for idx, row in enumerate(rows):
            db_metrics = json.loads(row["metrics"])
            if sorted(db_metrics) == sorted(metrics):
                output = json.loads(row["output_json"])
                if not output:
                    raise HTTPException(status_code=404, detail="PowerBI report not found")
                return PowerBIReportResult(**{k: output.get(k, v) for k, v in PowerBIReportResult().dict().items()})
            else:
                raise HTTPException(status_code=404, detail="PowerBI report not found")
        raise HTTPException(status_code=404, detail="PowerBI report not found")
