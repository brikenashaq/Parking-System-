from sqlalchemy.orm import Session
from app.models import ParkingHistory


class StorageService:

    @staticmethod
    def save_ticket(db: Session, ticket):
        record = ParkingHistory(
            registration_number=ticket.get_registration_number(),
            slot=ticket.get_parking_slot(),
            zone=ticket.get_zone(),
            entry_time=ticket.entry_time,
            exit_time=ticket.exit_time,
            price=ticket.price
        )

        db.add(record)
        db.commit()