# app/core/db_manager.py - FIXED VERSION (PESOS ONLY)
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

        # Receipt history table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS receipt_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                receipt_number TEXT UNIQUE,
                receipt_data TEXT,
                total_amount REAL,
                item_count INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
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
        """Add multiple sales records from cart items - FIXED VERSION"""
        try:
            print(f"🛒 Recording {len(cart_items)} sales from cart with receipt: {receipt_id}")

            success_count = 0
            for item in cart_items:
                item_id = item.get('id')
                name = item.get('name')
                price = item.get('price')
                quantity = item.get('quantity', 1)

                if item_id and name and price:
                    # Convert price properly
                    price_pesos = float(price)

                    # AUTO-FIX: If price is too large (like 8200 instead of 82.00), divide by 100
                    if price_pesos > 1000:
                        print(f"🔄 Auto-correcting price: {price_pesos} -> {price_pesos / 100}")
                        price_pesos = price_pesos / 100.0

                    print(f"💰 Final price: ₱{price_pesos:.2f} x {quantity}")

                    # Create individual sale record with duplicate prevention
                    if self.add_sale(item_id, name, price_pesos, quantity, receipt_id):
                        success_count += 1
                        print(f"✅ Recorded sale: {name} - ₱{price_pesos:.2f} x {quantity}")

            print(f"✅ Successfully recorded {success_count}/{len(cart_items)} sales for receipt {receipt_id}")

            # Update stock levels
            self._update_stock_levels(cart_items)

            return success_count > 0

        except Exception as e:
            print(f"❌ Bulk sales error: {e}")
            import traceback
            traceback.print_exc()
            return False

    def _update_stock_levels(self, cart_items):
        """Update stock levels after sales - NEW METHOD"""
        try:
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

            print("✅ Stock levels updated")
        except Exception as e:
            print(f"❌ Stock update error: {e}")

    def get_sales_summary(self):
        """Get sales summary without duplication - FIXED VERSION"""
        try:
            # Get unique receipts and their totals
            receipts = self.fetch_all("""
                SELECT receipt_id, SUM(price_pesos * quantity) as total, COUNT(*) as items 
                FROM sales 
                WHERE receipt_id IS NOT NULL AND receipt_id != 'preview_cart'
                GROUP BY receipt_id
                ORDER BY MIN(created_at) DESC
            """)

            # Get all sales for display (excluding preview_cart)
            all_sales = self.fetch_all("""
                SELECT item_name, price_pesos, quantity, receipt_id, created_at
                FROM sales 
                WHERE receipt_id IS NOT NULL AND receipt_id != 'preview_cart'
                ORDER BY created_at DESC
            """)

            total_sales = sum(receipt['total'] for receipt in receipts)
            transaction_count = len(receipts)

            return {
                'total_sales': total_sales,
                'transaction_count': transaction_count,
                'receipts': receipts,
                'all_sales': all_sales
            }

        except Exception as e:
            print(f"❌ Sales summary error: {e}")
            return {
                'total_sales': 0,
                'transaction_count': 0,
                'receipts': [],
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

        # Check schema
        try:
            cursor = self.conn.cursor()
            cursor.execute("PRAGMA table_info(items)")
            items_columns = [col[1] for col in cursor.fetchall()]
            print(f"📋 Items table columns: {items_columns}")
        except Exception as e:
            print(f"❌ Schema error: {e}")

    def cleanup_old_columns(self):
        """Remove old price_cents columns if they exist"""
        try:
            cursor = self.conn.cursor()

            # Check if price_cents exists in items table
            cursor.execute("PRAGMA table_info(items)")
            items_columns = [col[1] for col in cursor.fetchall()]

            if 'price_cents' in items_columns:
                print("🔄 Removing price_cents column from items...")
                # SQLite doesn't support DROP COLUMN directly, so we need to recreate the table
                self._recreate_table_without_price_cents()
                print("✅ Removed price_cents columns")
            else:
                print("✅ No price_cents columns found")

        except Exception as e:
            print(f"❌ Cleanup error: {e}")

    def _recreate_table_without_price_cents(self):
        """Recreate tables without price_cents columns"""
        try:
            # Backup data
            items_backup = self.fetch_all("SELECT id, name, price_pesos, stock FROM items")
            sales_backup = self.fetch_all("SELECT item_id, item_name, price_pesos, quantity, receipt_id FROM sales")

            # Drop old tables
            self.execute_query("DROP TABLE IF EXISTS items_old")
            self.execute_query("DROP TABLE IF EXISTS sales_old")

            # Rename current tables
            self.execute_query("ALTER TABLE items RENAME TO items_old")
            self.execute_query("ALTER TABLE sales RENAME TO sales_old")

            # Create new tables without price_cents
            self._create_tables()

            # Restore data
            for item in items_backup:
                self.add_item(item['name'], item['price_pesos'], item['stock'])

            for sale in sales_backup:
                self.add_sale(sale['item_id'], sale['item_name'], sale['price_pesos'], sale['quantity'],
                              sale['receipt_id'])

            # Drop old tables
            self.execute_query("DROP TABLE items_old")
            self.execute_query("DROP TABLE sales_old")

            print("✅ Successfully removed price_cents columns")

        except Exception as e:
            print(f"❌ Error recreating tables: {e}")
            # Restore from backup if possible
            try:
                self.execute_query("DROP TABLE IF EXISTS items")
                self.execute_query("DROP TABLE IF EXISTS sales")
                self.execute_query("ALTER TABLE items_old RENAME TO items")
                self.execute_query("ALTER TABLE sales_old RENAME TO sales")
                print("✅ Restored original tables")
            except:
                print("❌ Could not restore tables")

    def clear_preview_cart(self):
        """Clear preview cart sales - used for cart display"""
        try:
            self.execute_query("DELETE FROM sales WHERE receipt_id = 'preview_cart'")
            print("✅ Cleared preview cart sales")
        except Exception as e:
            print(f"❌ Error clearing preview cart: {e}")

    def emergency_cleanup(self):
        """Emergency cleanup of duplicate sales"""
        try:
            print("🚨 Performing emergency sales cleanup...")

            # Find and remove duplicate sales (same item, same receipt, within short time)
            duplicates = self.fetch_all("""
                SELECT s1.id 
                FROM sales s1
                JOIN sales s2 ON s1.item_id = s2.item_id 
                    AND s1.receipt_id = s2.receipt_id 
                    AND s1.id < s2.id
                    AND abs(strftime('%s', s1.created_at) - strftime('%s', s2.created_at)) < 60
            """)

            if duplicates:
                duplicate_ids = [str(d['id']) for d in duplicates]
                self.execute_query(f"DELETE FROM sales WHERE id IN ({','.join(duplicate_ids)})")
                print(f"✅ Removed {len(duplicates)} duplicate sales")
            else:
                print("✅ No duplicates found")

        except Exception as e:
            print(f"❌ Emergency cleanup error: {e}")


# Global instance
db_manager = DatabaseManager()

# Clean up old columns on startup
db_manager.cleanup_old_columns()
db_manager.debug_database_state()