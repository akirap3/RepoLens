def calculate_tax(amount: float, rate: float = 0.15) -> float:
    """Calculates the tax for a given amount."""
    return amount * rate

class Database:
    def connect(self):
        print("Connected to DB")
