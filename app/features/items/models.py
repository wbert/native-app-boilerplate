from dataclasses import dataclass

@dataclass
class Item:
    id: int
    name: str
    price_pesos: float  # CHANGED: price_pesos instead of price_cents
    stock: int

    @property
    def price_display(self) -> str:
        return f"₱{self.price_pesos:.2f}"  # No conversion needed

    @property
    def price_display(self) -> str:
        return f"₱{self.price_pesos:.2f}"  # CHANGED: No conversion needed

    # Optional: Keep backward compatibility if needed
    @property
    def price_cents(self) -> int:
        """For backward compatibility with old code"""
        return int(self.price_pesos * 100)

    @price_cents.setter
    def price_cents(self, value: int):
        """For backward compatibility with old code"""
        self.price_pesos = value / 100.0