from typing import List, Optional
from .models import Item

class ItemRepository:
    def __init__(self, conn):
        self.conn = conn

    def add(self, name: str, price_cents: int, stock: int) -> int:
        """Add new item and return its ID"""
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                "INSERT INTO items (name, price_cents, stock) VALUES (?, ?, ?)",
                (name, price_cents, stock)
            )
            self.conn.commit()
            print(f"✅ Repository: Item '{name}' added successfully")
            return cursor.lastrowid
        except Exception as e:
            print(f"❌ Repository: Add failed - {e}")
            raise

    def get(self, id_: int) -> Optional[Item]:
        """Get item by ID"""
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                "SELECT id, name, price_cents, stock FROM items WHERE id = ?",
                (id_,)
            )
            row = cursor.fetchone()
            if row:
                return Item(
                    id=row[0],
                    name=row[1],
                    price_cents=row[2],
                    stock=row[3]
                )
            return None
        except Exception as e:
            print(f"❌ Repository: Get failed - {e}")
            raise

    def list(self) -> List[Item]:
        """List all items"""
        try:
            cursor = self.conn.cursor()
            cursor.execute("SELECT id, name, price_cents, stock FROM items ORDER BY id")
            return [
                Item(
                    id=row[0],
                    name=row[1],
                    price_cents=row[2],
                    stock=row[3]
                )
                for row in cursor.fetchall()
            ]
        except Exception as e:
            print(f"❌ Repository: List failed - {e}")
            raise

    def update(self, item: Item) -> None:
        """Update existing item"""
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                "UPDATE items SET name = ?, price_cents = ?, stock = ? WHERE id = ?",
                (item.name, item.price_cents, item.stock, item.id)
            )
            self.conn.commit()
            print(f"✅ Repository: Item '{item.name}' updated successfully")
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