from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from typing import Optional


app = FastAPI()
carriers = [
    {"id": 1, "code": "GHN", "name": "Giao Hang Nhanh", "max_weight_capacity": 5000, "status": "ACTIVE"},
    {"id": 2, "code": "GHTK", "name": "Giao Hang Tiet Kiem", "max_weight_capacity": 3000, "status": "ACTIVE"},
    {"id": 3, "code": "VTP", "name": "Viettel Post", "max_weight_capacity": 10000, "status": "SUSPENDED"}
]

shipments = [
    {
        "id": 1,
        "carrier_id": 1,
        "order_reference": "ORD-2026-001",
        "total_weight": 4200,
        "dispatch_date": "2026-07-01",
        "shift": "MORNING"
    }
]

class Carriers(BaseModel):
    code: str
    name: str = Field(min_length = 3)
    max_weight_capacity: int = Field(gt = 0)
    status: str

class Shipment(BaseModel):
    carrier_id: int
    order_reference: str
    total_weight: int = Field(gt = 0)
    dispatch_date: str
    shift: str

@app.post("/carriers", status_code = status.HTTP_201_CREATED)
def add_carrier(carrier: Carriers):
    valid_status = ["ACTIVE", "INACTIVE", "SUSPENDED"]
    if carrier.status not in valid_status:
        raise HTTPException(
            status_code = status.HTTP_400_BAD_REQUEST,
            detail = "Invalid status"
        )
    for c in carriers:
        if c["code"] == carrier.code:
            raise HTTPException(
                status_code = status.HTTP_409_CONFLICT,
                detail = "Carrier code already exists"
            )
    new_carrier = {
        "id": len(carriers) + 1,
        **carrier.model_dump()
    }
    carriers.append(new_carrier)
    return new_carrier

@app.get("/carriers")
def get_carriers(
    keyword: Optional[str] = None,
    status: Optional[str] = None,
    min_weight: Optional[int] = None
):
    result = []
    for carrier in carriers:
        if keyword is not None and keyword.lower() not in carrier["code"].lower() and keyword.lower() not in carrier["name"].lower():
            continue
        if status is not None and carrier["status"] != status:
            continue
        if min_weight is not None and carrier["max_weight_capacity"] < min_weight:
            continue
        result.append(carrier) 
    return result

@app.get("/carriers/{carrier_id}")
def get_carrier_detail(carrier_id: int):
    for carrier in carriers:
        if carrier["id"] == carrier_id:
            return carrier
    raise HTTPException(
        status_code = status.HTTP_404_NOT_FOUND,
        detail = "Carrier not found"
    )

@app.put("/carriers/{carrier_id}")
def update_carrier(carrier_id: int, carrier: Carriers):
    valid_status = ["ACTIVE", "INACTIVE", "SUSPENDED"]
    if carrier.status not in valid_status:
        raise HTTPException(
            status_code = status.HTTP_400_BAD_REQUEST,
            detail = "Invalid status"
        )
    for c in carriers:
        if c["code"] == carrier.code and c["id"] != carrier_id:
            raise HTTPException(
                status_code = status.HTTP_409_CONFLICT,
                detail = "Carrier code already exists"
            )
    for c in carriers:
        if c["id"] == carrier_id:
            c.update(carrier.model_dump())
            return c
    raise HTTPException(
        status_code = status.HTTP_404_NOT_FOUND,
        detail = "Carrier not found"
    )

@app.delete("/carriers/{carrier_id}")
def delete_id(carrier_id: int):
    for carrier in carriers:
        if carrier["id"] == carrier_id:
            carriers.remove(carrier)
            return carrier
    raise HTTPException(
        status_code = status.HTTP_404_NOT_FOUND,
        detail = "Carrier not found"
    )

@app.post("/shipments", status_code = status.HTTP_201_CREATED)
def add_shipment(shipment: Shipment):
    valid_shift = ["MORNING", "AFTERNOON", "NIGHT"]
    if shipment.shift not in valid_shift:
        raise HTTPException(
            status_code = status.HTTP_400_BAD_REQUEST,
            detail = "Invalid shift"
        )
    carrier = None
    for c in carriers:
        if c["id"] == shipment.carrier_id:
            carrier = c
            break
    if carrier is None:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Carrier not found"
        )
    if carrier["status"] != "ACTIVE":
        raise HTTPException(
            status_code = status.HTTP_400_BAD_REQUEST,
            detail = "Carrier is not active"
        )
    if shipment.total_weight > carrier["max_weight_capacity"]:
        raise HTTPException(
            status_code = status.HTTP_400_BAD_REQUEST,
            detail = "Weight exceeds carrier capacity"
        )
    for s in shipments:
        if s["carrier_id"] == shipment.carrier_id and s["dispatch_date"] == shipment.dispatch_date and s["shift"] == shipment.shift:
            raise HTTPException(
                status_code = status.HTTP_400_BAD_REQUEST,
                detail = "Carrier already has a shipment in this shift"
            )
    new_shipment = {
        "id": len(shipments) + 1,
        **shipment.model_dump()
    }
    shipments.append(new_shipment)
    return new_shipment

@app.get("/shipments")
def get_shipments():
    return shipments