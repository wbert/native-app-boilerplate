# app/core/database.py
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
        print(f"Database connected: {db_path}")

    def _create_tables(self):
        cursor = self.conn.cursor()

        # Users table with roles
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'user',  -- 'admin' or 'user'
                full_name TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_active BOOLEAN DEFAULT 1
            )
        """)

        # Items table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                price_cents INTEGER NOT NULL,
                stock INTEGER NOT NULL DEFAULT 0
            )
        """)

        # Sales table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                item_id INTEGER,
                item_name TEXT,
                price_cents INTEGER,
                quantity INTEGER,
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

        # Drop the note column if it exists from previous versions
        try:
            cursor.execute("ALTER TABLE items DROP COLUMN note")
        except:
            pass  # Column doesn't exist, which is fine

        # Insert default admin user if doesn't exist
        cursor.execute("""
            INSERT OR IGNORE INTO users (username, password_hash, role, full_name) 
            VALUES (?, ?, ?, ?)
        """, ('admin', 'admin123', 'admin', 'System Administrator'))

        # Insert default regular user if doesn't exist
        cursor.execute("""
            INSERT OR IGNORE INTO users (username, password_hash, role, full_name) 
            VALUES (?, ?, ?, ?)
        """, ('user', 'user123', 'user', 'Regular User'))

        self.conn.commit()
        print("✅ Database tables created/verified successfully")
        print("✅ Default users created: admin/admin123, user/user123")

    def get_connection(self):
        """Get a thread-safe database connection"""
        try:
            # Test if connection is still alive
            self.conn.execute("SELECT 1")
            return self.conn
        except sqlite3.Error:
            # Reconnect if connection is dead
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
            print(f"Database error: {e}")
            raise

    def fetch_all(self, query, params=()):
        """Fetch all results"""
        cursor = self.execute_query(query, params)
        return cursor.fetchall()

    def fetch_one(self, query, params=()):
        """Fetch one result"""
        cursor = self.execute_query(query, params)
        return cursor.fetchone()


# Global instance
db_manager = DatabaseManager()