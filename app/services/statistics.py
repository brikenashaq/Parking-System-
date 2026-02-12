class StatisticsService:

    @staticmethod
    def calculate(history):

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