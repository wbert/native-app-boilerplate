from typing import List, Optional
from .models import Item
from .repository import ItemRepository

class ItemService:
    def __init__(self, repo: ItemRepository):
        self.repo = repo

    def create(self, name: str, price_cents: int, stock: int) -> int:
        """Create new item"""
        print(f"🎯 Service: Creating item - {name}, {price_cents}, {stock}")
        try:
            return self.repo.add(name, price_cents, stock)
        except Exception as e:
            print(f"❌ Service: Create failed - {e}")
            raise

    def get(self, id_: int) -> Optional[Item]:
        """Get item by ID"""
        try:
            return self.repo.get(id_)
        except Exception as e:
            print(f"❌ Service: Get failed - {e}")
            raise

    def list(self) -> List[Item]:
        """List all items"""
        print("🎯 Service: Listing items")
        try:
            items = self.repo.list()
            print(f"✅ Service: Found {len(items)} items")
            return items
        except Exception as e:
            print(f"❌ Service: List failed - {e}")
            raise

    def update(self, item: Item) -> None:
        """Update existing item"""
        print(f"🎯 Service: Updating item - {item.name}")
        try:
            self.repo.update(item)
        except Exception as e:
            print(f"❌ Service: Update failed - {e}")
            raise

    def delete(self, id_: int) -> None:
        """Delete item by ID"""
        print(f"🎯 Service: Deleting item {id_}")
        try:
            self.repo.delete(id_)
        except Exception as e:
            print(f"❌ Service: Delete failed - {e}")
            raise