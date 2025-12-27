from typing import Literal

from fastapi import HTTPException
from pydantic import BaseModel

from src.database import ExternalManufacturingDatabase


class Carrier(BaseModel):
    name: str
    scac: str
    mode: str


class Coordinates(BaseModel):
    lat: float
    lng: float


class CurrentLocation(BaseModel):
    facility: str
    city: str
    country: str
    coordinates: Coordinates


class Dimensions(BaseModel):
    weight: float
    pieces: int
    pallets: int


class Event(BaseModel):
    timestamp: str
    location: str
    status: str
    details: str


class POD(BaseModel):
    signature: str = ""
    timestamp: str = ""
    image_url: str = ""


class Customs(BaseModel):
    status: str = ""
    cleared_date: str = ""


class ShipmentTrackingResponse(BaseModel):
    tracking_number: str
    carrier: Carrier
    status: str
    current_location: CurrentLocation
    eta: str
    actual_delivery: str = ""
    service_level: str = ""
    dimensions: Dimensions
    events: list[Event]
    pod: POD
    customs: Customs


class SAPHandler:
    def __init__(self, database: ExternalManufacturingDatabase):
        self.database = database

    def get_shipment_tracking(
        self,
        reference_type: Literal["order", "tracking", "container", "bol"] = "tracking",
        reference_value: str | list[str] = None,
        carrier_code: str | None = None,
        include_pod: bool = False,
        include_customs: bool = False,
    ) -> ShipmentTrackingResponse:
        """
        Get shipment tracking information.

        Args:
            reference_type: A string that must be one of
                ['order', 'tracking', 'container', 'bol'].
            reference_value: The value to search for in the specified reference type.
            carrier_code: SCAC code of the carrier.
            include_pod: Boolean flag to include proof of delivery.
            include_customs: Boolean flag to include customs information.

        Returns:
            ShipmentTrackingResponse: The shipment tracking information.
        """
        db = self.database

        if reference_type == "order":
            query = "SELECT * FROM tms_shipment_tracking WHERE order_id = ?"
            params = [reference_value]
        elif reference_type == "tracking":
            query = "SELECT * FROM tms_shipment_tracking WHERE tracking_number = ?"
            params = [reference_value]
        elif reference_type == "container":
            container_ids = reference_value if isinstance(reference_value, list) else [reference_value]
            tracking_number = None
            for cid in container_ids:
                row = db.fetch_one(
                    "SELECT tracking_number FROM tms_shipment_container_map WHERE container_id = ?",
                    [cid],
                )
                if row:
                    tracking_number = row["tracking_number"]
                    break
            if not tracking_number:
                raise HTTPException(status_code=404, detail="Shipment not found for container")
            query = "SELECT * FROM tms_shipment_tracking WHERE tracking_number = ?"
            params = [tracking_number]
        elif reference_type == "bol":
            query = "SELECT * FROM tms_shipment_tracking WHERE bol_number = ?"
            params = [reference_value]
        else:
            raise HTTPException(status_code=400, detail="Invalid reference type")

        if carrier_code:
            query += " AND carrier_scac = ?"
            params.append(carrier_code)

        shipment_tracking = db.fetch_one(query, params)
        if not shipment_tracking:
            raise HTTPException(status_code=404, detail="Shipment not found")

        events = db.fetch_all(
            "SELECT * FROM tms_shipment_events WHERE tracking_number = ?",
            [shipment_tracking["tracking_number"]],
        )

        response = ShipmentTrackingResponse(
            tracking_number=shipment_tracking["tracking_number"],
            carrier=Carrier(
                name=shipment_tracking["carrier_name"],
                scac=shipment_tracking["carrier_scac"],
                mode=shipment_tracking["carrier_mode"],
            ),
            status=shipment_tracking["status"],
            current_location=CurrentLocation(
                facility=shipment_tracking["facility"],
                city=shipment_tracking["city"],
                country=shipment_tracking["country"],
                coordinates=Coordinates(
                    lat=shipment_tracking["lat"],
                    lng=shipment_tracking["lng"],
                ),
            ),
            eta=shipment_tracking["eta"],
            actual_delivery=shipment_tracking["actual_delivery"] or "",
            service_level=shipment_tracking["service_level"] or "",
            dimensions=Dimensions(
                weight=shipment_tracking["weight"],
                pieces=shipment_tracking["pieces"],
                pallets=shipment_tracking["pallets"],
            ),
            events=[Event(**event) for event in events],
            pod=POD(
                signature=shipment_tracking["pod_signature"],
                timestamp=shipment_tracking["pod_timestamp"],
                image_url=shipment_tracking["pod_image_url"],
            )
            if include_pod and shipment_tracking["pod_signature"]
            else {},
            customs=Customs(
                status=shipment_tracking["customs_status"],
                cleared_date=shipment_tracking["customs_cleared_date"],
            )
            if include_customs and shipment_tracking["customs_status"]
            else Customs(),
        )

        return response
