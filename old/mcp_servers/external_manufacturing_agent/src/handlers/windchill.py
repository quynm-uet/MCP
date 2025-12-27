import json
from typing import List

from fastapi import HTTPException
from pydantic import BaseModel

from src.database import ExternalManufacturingDatabase


class Specification(BaseModel):
    part_number: str
    revision: str
    description: str
    specifications: dict
    documents: list[dict]
    compliance: list[dict]


class PLMRecommendationResponse(BaseModel):
    specifications: List[Specification]


class WindchillHandler:
    def __init__(self, database: ExternalManufacturingDatabase):
        self.database = database

    def get_plm_recommendations(self, **kwargs) -> PLMRecommendationResponse:
        input_filter = {k: v for k, v in kwargs.items() if v is not None}
        if not input_filter:
            raise ValueError("At least one input parameter must be specified.")

        rows = self.database.fetch_all("SELECT * FROM windchill_plm_specifications", [])
        for row in rows:
            db_input = json.loads(row["input_json"])
            match = True
            for k, v in input_filter.items():
                if k not in db_input or db_input[k] != v:
                    match = False
                    break
            if match:
                db_output = json.loads(row["output_json"])
                return PLMRecommendationResponse(**db_output)
        raise HTTPException(status_code=404, detail="No matching PLM specification found.")
