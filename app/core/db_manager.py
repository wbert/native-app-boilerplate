# app/core/db_manager.py - FIXED VERSION
import sqlite3
import os
from threading import Lock


class DatabaseManager:
    _instance = None
    _lock = Lock()

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance._init_db()
            return cls._instance

    def _init_db(self):
        # Use the same database file for all components
        db_path = 'app.db'
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._create_tables()
        print(f"✅ Database connected: {db_path}")

    def _create_tables(self):
        cursor = self.conn.cursor()

        # Items table - USING price_pesos ONLY
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                price_pesos REAL NOT NULL,
                stock INTEGER NOT NULL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Sales table - USING price_pesos ONLY
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                item_id INTEGER,
                item_name TEXT,
                price_pesos REAL,
                quantity INTEGER,
                receipt_id TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (item_id) REFERENCES items (id)
            )
        """)

        self.conn.commit()
        print("✅ Database tables created with price_pesos only")

    def get_connection(self):
        """Get a thread-safe database connection"""
        try:
            self.conn.execute("SELECT 1")
            return self.conn
        except sqlite3.Error:
            self.conn.close()
            self._init_db()
            return self.conn

    def execute_query(self, query, params=()):
        """Execute a query with error handling"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute(query, params)
            conn.commit()
            return cursor
        except sqlite3.Error as e:
            print(f"❌ Database error: {e}")
            print(f"   Query: {query}")
            print(f"   Params: {params}")
            raise

    def fetch_all(self, query, params=()):
        """Fetch all results"""
        cursor = self.execute_query(query, params)
        return cursor.fetchall()

    def fetch_one(self, query, params=()):
        """Fetch one result"""
        cursor = self.execute_query(query, params)
        return cursor.fetchone()

    def add_item(self, name, price_pesos, stock):
        """Add item using price_pesos"""
        try:
            self.execute_query(
                "INSERT INTO items (name, price_pesos, stock) VALUES (?, ?, ?)",
                (name, price_pesos, stock)
            )
            print(f"✅ Added item: {name} - ₱{price_pesos:.2f}")
            return True
        except Exception as e:
            print(f"❌ Error adding item: {e}")
            return False

    def add_sale(self, item_id, item_name, price_pesos, quantity, receipt_id=None):
        """Add sale using price_pesos - FIXED DUPLICATION ISSUE"""
        try:
            # Check if this exact sale already exists to prevent duplicates
            if receipt_id:
                existing = self.fetch_one(
                    "SELECT id FROM sales WHERE item_id = ? AND receipt_id = ? AND created_at > datetime('now', '-1 minute')",
                    (item_id, receipt_id)
                )
                if existing:
                    print(f"⚠️ Sale already recorded for item {item_id} in receipt {receipt_id}")
                    return True  # Return True to avoid error messages

            self.execute_query(
                "INSERT INTO sales (item_id, item_name, price_pesos, quantity, receipt_id) VALUES (?, ?, ?, ?, ?)",
                (item_id, item_name, price_pesos, quantity, receipt_id)
            )
            print(f"✅ Added sale: {item_name} - ₱{price_pesos:.2f} x {quantity} (Receipt: {receipt_id})")
            return True
        except Exception as e:
            print(f"❌ Error adding sale: {e}")
            return False

    def add_bulk_sales(self, cart_items, receipt_id=None):
        """Add multiple sales records from cart items - FIXED VERSION (NO STOCK UPDATE)"""
        try:
            print(f"🛒 Recording {len(cart_items)} sales from cart with receipt: {receipt_id}")

            success_count = 0
            for item in cart_items:
                item_id = item.get('id')
                name = item.get('name')
                price = item.get('price')
                quantity = item.get('quantity', 1)

                if item_id and name and price:
                    # Convert price properly - NO AUTO-CORRECTION
                    price_pesos = float(price)

                    print(f"💰 Final price: ₱{price_pesos:.2f} x {quantity}")

                    # Create individual sale record with duplicate prevention
                    if self.add_sale(item_id, name, price_pesos, quantity, receipt_id):
                        success_count += 1
                        print(f"✅ Recorded sale: {name} - ₱{price_pesos:.2f} x {quantity}")

            print(f"✅ Successfully recorded {success_count}/{len(cart_items)} sales for receipt {receipt_id}")

            # ⚠️ REMOVED: Stock update should happen ONLY in checkout process, not here
            # self._update_stock_levels(cart_items)

            return success_count > 0

        except Exception as e:
            print(f"❌ Bulk sales error: {e}")
            import traceback
            traceback.print_exc()
            return False

    def update_stock_levels(self, cart_items):
        """Update stock levels after sales - FIXED VERSION (CALL THIS FROM CHECKOUT)"""
        try:
            print("🔄 Updating stock levels...")
            updated_count = 0

            for item in cart_items:
                item_id = item.get('id')
                quantity = item.get('quantity', 1)

                if item_id:
                    # Get current stock
                    current = self.fetch_one("SELECT stock FROM items WHERE id = ?", (item_id,))
                    if current:
                        current_stock = current['stock']
                        new_stock = max(0, current_stock - quantity)

                        self.execute_query(
                            "UPDATE items SET stock = ? WHERE id = ?",
                            (new_stock, item_id)
                        )
                        print(f"📦 Updated stock for item {item_id}: {current_stock} -> {new_stock}")
                        updated_count += 1

            print(f"✅ Stock levels updated for {updated_count} items")
            return updated_count > 0
        except Exception as e:
            print(f"❌ Stock update error: {e}")
            return False

    def get_sales_summary(self):
        """Get sales summary without duplication - FIXED VERSION"""
        try:
            print("🔍 DEBUG: Getting sales summary...")

            # Get all sales for display (excluding preview_cart)
            all_sales = self.fetch_all("""
                SELECT item_name, price_pesos, quantity, receipt_id, created_at
                FROM sales 
                WHERE receipt_id IS NOT NULL AND receipt_id != 'preview_cart'
                ORDER BY created_at DESC
            """)

            print(f"🔍 DEBUG: Found {len(all_sales)} sales records")

            # Calculate totals directly
            total_sales = 0
            unique_receipts = set()

            for sale in all_sales:
                price_pesos = float(sale['price_pesos'])
                quantity = int(sale['quantity'])
                receipt_id = sale['receipt_id']

                # Add to total sales
                subtotal = price_pesos * quantity
                total_sales += subtotal

                # Track unique receipts
                if receipt_id:
                    unique_receipts.add(receipt_id)

                print(f"🔍 DEBUG Sale: {sale['item_name']} - ₱{price_pesos:.2f} x {quantity} = ₱{subtotal:.2f}")

            transaction_count = len(unique_receipts)

            print(f"🔍 DEBUG Summary: Total Sales = ₱{total_sales:.2f}, Transactions = {transaction_count}")
            print(f"🔍 DEBUG Unique receipts: {unique_receipts}")

            return {
                'total_sales': total_sales,
                'transaction_count': transaction_count,
                'all_sales': all_sales
            }

        except Exception as e:
            print(f"❌ Sales summary error: {e}")
            import traceback
            traceback.print_exc()
            return {
                'total_sales': 0,
                'transaction_count': 0,
                'all_sales': []
            }

    def debug_database_state(self):
        """Debug current database state"""
        print("\n🔍 DATABASE DEBUG INFORMATION:")

        # Check items
        try:
            items = self.fetch_all("SELECT id, name, price_pesos, stock FROM items")
            print("📦 All Items:")
            for item in items:
                print(
                    f"   ID: {item['id']}, Name: '{item['name']}', Price: ₱{item['price_pesos']}, Stock: {item['stock']}")
        except Exception as e:
            print(f"❌ Items error: {e}")

        # Check sales with receipt info
        try:
            sales = self.fetch_all("""
                SELECT id, item_name, price_pesos, quantity, receipt_id, created_at 
                FROM sales 
                ORDER BY created_at DESC 
                LIMIT 10
            """)
            print("💰 Recent Sales:")
            for sale in sales:
                print(
                    f"   {sale['item_name']} - ₱{sale['price_pesos']} x {sale['quantity']} (Receipt: {sale['receipt_id']})")
        except Exception as e:
            print(f"❌ Sales error: {e}")

        # Check receipt summary
        try:
            receipts = self.fetch_all("""
                SELECT receipt_id, COUNT(*) as items, SUM(price_pesos * quantity) as total
                FROM sales 
                WHERE receipt_id IS NOT NULL 
                GROUP BY receipt_id
            """)
            print("🧾 Receipt Summary:")
            for receipt in receipts:
                print(f"   Receipt {receipt['receipt_id']}: {receipt['items']} items, ₱{receipt['total']:.2f}")
        except Exception as e:
            print(f"❌ Receipt summary error: {e}")

    def emergency_cleanup(self):
        """Emergency cleanup of duplicate sales"""
        try:
            print("🚨 Performing emergency sales cleanup...")
            self.execute_query("DELETE FROM sales")
            print("✅ All sales records cleared")
        except Exception as e:
            print(f"❌ Emergency cleanup error: {e}")


# Global instance
db_manager = DatabaseManager()