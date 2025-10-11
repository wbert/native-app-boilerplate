from typing import List, Optional
from .models import Item

class ItemRepository:
    def __init__(self, conn):
        self.conn = conn

    def add(self, name: str, price_pesos: float, stock: int) -> int:
        """Add new item and return its ID - FIXED: uses price_pesos"""
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                "INSERT INTO items (name, price_pesos, stock) VALUES (?, ?, ?)",
                (name, price_pesos, stock)
            )
            self.conn.commit()
            print(f"✅ Repository: Item '{name}' added successfully - ₱{price_pesos:.2f}")
            return cursor.lastrowid
        except Exception as e:
            print(f"❌ Repository: Add failed - {e}")
            raise

    def get(self, id_: int) -> Optional[Item]:
        """Get item by ID - FIXED: uses price_pesos"""
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                "SELECT id, name, price_pesos, stock FROM items WHERE id = ?",
                (id_,)
            )
            row = cursor.fetchone()
            if row:
                return Item(
                    id=row[0],
                    name=row[1],
                    price_pesos=row[2],  # CHANGED: Use pesos directly
                    stock=row[3]
                )
            return None
        except Exception as e:
            print(f"❌ Repository: Get failed - {e}")
            raise

    def list(self) -> List[Item]:
        """List all items - FIXED: uses price_pesos"""
        try:
            cursor = self.conn.cursor()
            cursor.execute("SELECT id, name, price_pesos, stock FROM items ORDER BY id")
            return [
                Item(
                    id=row[0],
                    name=row[1],
                    price_pesos=row[2],  # CHANGED: Use pesos directly
                    stock=row[3]
                )
                for row in cursor.fetchall()
            ]
        except Exception as e:
            print(f"❌ Repository: List failed - {e}")
            raise

    def update(self, item: Item) -> None:
        """Update existing item - FIXED: uses price_pesos"""
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                "UPDATE items SET name = ?, price_pesos = ?, stock = ? WHERE id = ?",
                (item.name, item.price_pesos, item.stock, item.id)  # CHANGED: Use price_pesos
            )
            self.conn.commit()
            print(f"✅ Repository: Item '{item.name}' updated successfully - ₱{item.price_pesos:.2f}")
        except Exception as e:
            print(f"❌ Repository: Update failed - {e}")
            raise

    def delete(self, id_: int) -> None:
        """Delete item by ID"""
        try:
            cursor = self.conn.cursor()
            cursor.execute("DELETE FROM items WHERE id = ?", (id_,))
            self.conn.commit()
            print(f"✅ Repository: Item {id_} deleted successfully")
        except Exception as e:
            print(f"❌ Repository: Delete failed - {e}")
            raise

    def get_by_name(self, name: str) -> Optional[Item]:
        """Get item by name - FIXED: uses price_pesos"""
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                "SELECT id, name, price_pesos, stock FROM items WHERE name = ?",
                (name,)
            )
            row = cursor.fetchone()
            if row:
                return Item(
                    id=row[0],
                    name=row[1],
                    price_pesos=row[2],  # CHANGED: Use pesos directly
                    stock=row[3]
                )
            return None
        except Exception as e:
            print(f"❌ Repository: Get by name failed - {e}")
            raise