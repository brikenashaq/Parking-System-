from enum import Enum

# Defines available parking zones
class ParkingZone(str, Enum):
    VIP = "A"        # Senior drivers
    NORMAL = "B"     # Regular drivers
    OVERFLOW = "C"   # Extra capacity
