from dataclasses import dataclass


@dataclass
class Item:
    id: int
    name: str
    price_cents: int
    stock: int

    @property
    def price_display(self) -> str:
        return f"₱{self.price_cents / 100:.2f}"