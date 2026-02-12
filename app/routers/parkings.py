from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from pydantic import BaseModel

from app.database import get_db
from app.models import ParkingSlot, ActiveParking, ParkingHistory
from app.services.pricing import PricingService

router = APIRouter(prefix="/parkings", tags=["Parkings"])


# ======================
# Schemas
# ======================

class ParkingCreate(BaseModel):
    capacity: int


class ParkCarRequest(BaseModel):
    registration_number: str
    driver_age: int


# ======================
# Routes
# ======================

@router.post("")
def create_parking(
    data: ParkingCreate,
    db: Session = Depends(get_db),
):
    capacity = data.capacity

    if capacity <= 0:
        raise HTTPException(status_code=400, detail="Capacity must be positive")

    # Prevent recreating parking while cars are still parked
    active = db.query(ActiveParking).count()
    if active > 0:
        raise HTTPException(
            status_code=400,
            detail="Cannot recreate parking while cars are parked"
        )

    db.query(ParkingSlot).delete()
    db.commit()

    vip = int(capacity * 0.3)
    normal = int(capacity * 0.5)
    overflow = capacity - vip - normal

    slot = 1

    for _ in range(vip):
        db.add(ParkingSlot(slot_number=slot, zone="A"))
        slot += 1

    for _ in range(normal):
        db.add(ParkingSlot(slot_number=slot, zone="B"))
        slot += 1

    for _ in range(overflow):
        db.add(ParkingSlot(slot_number=slot, zone="C"))
        slot += 1

    db.commit()

    return {"message": f"Parking created with {capacity} slots"}


@router.post("/active")
def park_car(
    data: ParkCarRequest,
    db: Session = Depends(get_db),
):

    if data.driver_age < 18:
        raise HTTPException(status_code=400, detail="Driver must be at least 18")

    existing = db.query(ActiveParking).filter(
        ActiveParking.registration_number == data.registration_number
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="Car already parked")

    preferred_zone = "A" if data.driver_age >= 60 else "B"

    slot = db.query(ParkingSlot).filter(
        ParkingSlot.zone == preferred_zone,
        ParkingSlot.is_occupied.is_(False)
    ).first()

    if not slot:
        slot = db.query(ParkingSlot).filter(
            ParkingSlot.zone == "C",
            ParkingSlot.is_occupied.is_(False)
        ).first()

    if not slot:
        raise HTTPException(status_code=400, detail="Parking full")

    slot.is_occupied = True

    ticket = ActiveParking(
        registration_number=data.registration_number,
        slot_number=slot.slot_number
    )

    db.add(ticket)
    db.commit()

    return {
        "message": "Car parked successfully",
        "slot": slot.slot_number,
        "zone": slot.zone
    }


@router.delete("/active/{slot}")
def unpark_car(
    slot: int,
    db: Session = Depends(get_db),
):

    ticket = db.query(ActiveParking).filter(
        ActiveParking.slot_number == slot
    ).first()

    if not ticket:
        raise HTTPException(status_code=400, detail="Slot empty")

    slot_obj = db.query(ParkingSlot).filter(
        ParkingSlot.slot_number == slot
    ).first()

    if not slot_obj:
        raise HTTPException(status_code=404, detail="Slot not found")

    slot_obj.is_occupied = False

    price = PricingService.calculate_price(
        ticket.entry_time,
        datetime.now()
    )

    history = ParkingHistory(
        registration_number=ticket.registration_number,
        slot=slot,
        zone=slot_obj.zone,
        entry_time=ticket.entry_time,
        exit_time=datetime.now(),
        price=price
    )

    db.add(history)
    db.delete(ticket)
    db.commit()

    return {
        "message": f"Car removed from slot {slot}",
        "price": price
    }


@router.get("/status")
def parking_status(db: Session = Depends(get_db)):

    total = db.query(ParkingSlot).count()
    occupied = db.query(ParkingSlot).filter(
        ParkingSlot.is_occupied.is_(True)
    ).count()

    return {
        "capacity": total,
        "occupied": occupied,
        "free": total - occupied
    }


@router.get("/history")
def parking_history(db: Session = Depends(get_db)):

    history = db.query(ParkingHistory).all()

    return history


@router.get("/statistics")
def parking_statistics(db: Session = Depends(get_db)):

    history = db.query(ParkingHistory).all()

    if not history:
        return {
            "total_cars": 0,
            "total_revenue": 0,
            "average_duration_minutes": 0,
            "most_used_slot": None
        }

    total_cars = len(history)
    total_revenue = sum(h.price for h in history)

    total_duration = sum(
        (h.exit_time - h.entry_time).total_seconds() / 60
        for h in history
    )

    slot_usage = {}
    for h in history:
        slot_usage[h.slot] = slot_usage.get(h.slot, 0) + 1

    most_used_slot = max(slot_usage, key=slot_usage.get)

    return {
        "total_cars": total_cars,
        "total_revenue": round(total_revenue, 2),
        "average_duration_minutes": round(total_duration / total_cars, 2),
        "most_used_slot": most_used_slot
    }


@router.get("/active")
def active_cars(db: Session = Depends(get_db)):
    cars = db.query(ActiveParking).all()

    return [
        {
            "slot_number": c.slot_number,
            "registration_number": c.registration_number,
            "entry_time": c.entry_time
        }
        for c in cars
    ]