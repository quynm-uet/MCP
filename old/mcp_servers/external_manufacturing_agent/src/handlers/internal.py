import json
import logging
from typing import List, Optional

from fastapi import HTTPException
from pydantic import BaseModel

from src.database import ExternalManufacturingDatabase

logger = logging.getLogger(__name__)


class InternalLogisticsDisruptionResult(BaseModel):
    delay_reason: str = ""
    avg_delay_days: float = 0
    mitigation_plan: str = ""
    force_majeure: bool = False


class InternalLogisticsDisruptionHandler:
    def __init__(self, database: ExternalManufacturingDatabase):
        self.db = database

    def analyze_logistics_disruption(
        self,
        region: Optional[str],
        shipping_mode: Optional[str],
        product_ids: Optional[List[str]],
        urgency_level: Optional[str],
    ) -> InternalLogisticsDisruptionResult:
        region = region or ""
        shipping_mode = shipping_mode or ""
        urgency_level = urgency_level or ""
        product_ids = product_ids or []
        rows = self.db.fetch_all(
            """
            SELECT * FROM internal_logistics_disruption_cases
            WHERE region = ? AND shipping_mode = ? AND urgency_level = ?
            """,
            (region, shipping_mode, urgency_level),
        )
        logger.debug(f"Found {len(rows)} candidate cases for region={region}, shipping_mode={shipping_mode}, urgency_level={urgency_level}")
        for row in rows:
            case_product_ids = json.loads(row[3])
            if sorted(case_product_ids) == sorted(product_ids):
                logger.info(f"Matched test case {row[0]} for input product_ids={product_ids}")
                return InternalLogisticsDisruptionResult(**json.loads(row[6]))
            else:
                logger.debug(f"Product_ids mismatch: expected {case_product_ids}, got {product_ids}")
        logger.warning(f"No matching logistics disruption test case for input: region={region}, shipping_mode={shipping_mode}, product_ids={product_ids}, urgency_level={urgency_level}")
        raise HTTPException(status_code=404, detail="No matching logistics disruption test case found.")
