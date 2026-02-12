from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Float, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


# ==============================
# DATABASE MODELS (SQLAlchemy)
# ==============================

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, index=True, nullable=False)
    password = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.now)


class ParkingSlot(Base):
    __tablename__ = "parking_slots"

    id = Column(Integer, primary_key=True, index=True)
    slot_number = Column(Integer, unique=True, index=True, nullable=False)
    zone = Column(String(1), nullable=False)
    is_occupied = Column(Boolean, default=False)

    active_parking = relationship("ActiveParking", back_populates="slot", uselist=False)


class ActiveParking(Base):
    __tablename__ = "active_parking"

    id = Column(Integer, primary_key=True, index=True)
    registration_number = Column(String(50), unique=True, index=True, nullable=False)
    slot_number = Column(Integer, ForeignKey("parking_slots.slot_number"), nullable=False)
    entry_time = Column(DateTime, default=datetime.now)

    slot = relationship("ParkingSlot", back_populates="active_parking")


class ParkingHistory(Base):
    __tablename__ = "parking_history"

    id = Column(Integer, primary_key=True, index=True)
    registration_number = Column(String(50), index=True, nullable=False)
    slot = Column(Integer, nullable=False)
    zone = Column(String(1), nullable=False)
    entry_time = Column(DateTime, nullable=False)
    exit_time = Column(DateTime, nullable=False)
    price = Column(Float, nullable=False)