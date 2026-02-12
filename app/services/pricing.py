from datetime import datetime
import math

# Handles parking price calculation
class PricingService:
    PRICE_PER_HOUR = 1.5
    FREE_MINUTES = 30

    # Calculate parking price based on entry and exit time
    @staticmethod
    def calculate_price(entry_time: datetime, exit_time: datetime) -> float:
        duration = exit_time - entry_time
        minutes = duration.total_seconds() / 60

        # First 30 minutes are free
        if minutes <= PricingService.FREE_MINUTES:
            return 0.0

        # Charge full hour even if partially used
        hours = math.ceil(minutes / 60)
        return hours * PricingService.PRICE_PER_HOUR
