import json

from fastapi import HTTPException
from pydantic import BaseModel

from src.database import ExternalManufacturingDatabase


class AlternativeProduct(BaseModel):
    product_id: str | None = None
    product_name: str | None = None
    model: str | None = None
    type: str | None = None
    material: str | None = None
    base_part: str | None = None


class ProductCatalogResult(BaseModel):
    product_id: str | None = None
    product_name: str | None = None
    model: str | None = None
    type: str | None = None
    material: str | None = None
    base_part: str | None = None
    specifications: dict | None = None
    alternatives: list[AlternativeProduct] | None = None
    availability_status: str | None = None
    last_updated: str | None = None
    catalog_url: str | None = None


class QueryInfo(BaseModel):
    query: str | None = None
    model: str | None = None
    type: str | None = None
    material: str | None = None
    base_part: str | None = None


class SharePointProductCatalogResponse(BaseModel):
    results: list[ProductCatalogResult]
    total_results: int
    query_info: QueryInfo
    market_analysis_slides: list[str] | None = None


class SharepointHandler:
    def __init__(self, database: ExternalManufacturingDatabase):
        self.database = database

    def search_sharepoint_product_catalog(
        self,
        query: str | None = None,
        model: str | None = None,
        type: str | None = None,
        material: str | None = None,
        base_part: str | None = None,
    ) -> SharePointProductCatalogResponse:
        input_filter = {
            k: v
            for k, v in {
                "query": query,
                "model": model,
                "type": type,
                "material": material,
                "base_part": base_part,
            }.items()
            if v
        }
        if not input_filter:
            raise ValueError("At least one search parameter must be provided.")

        rows = self.database.execute("SELECT * FROM sharepoint_product_catalog_cases", [])
        for row in rows:
            db_input = json.loads(row["input_json"])
            match = True
            for k, v in input_filter.items():
                if k not in db_input or db_input[k] != v:
                    match = False
                    break
            if match:
                output = json.loads(row["output_json"]) if row["output_json"] else None
                if output is None:
                    raise HTTPException(
                        status_code=404,
                        detail="No matching SharePoint product catalog case found.",
                    )
                output["total_results"] = len(output.get("results", [])) if output.get("results") else 0
                return SharePointProductCatalogResponse.model_validate(output)
        raise HTTPException(status_code=404, detail="No matching SharePoint product catalog case found.")
