import sqlite3, os


from .db_manager import db_manager

def get_conn():
    """Get database connection - now uses the shared db_manager"""
    return db_manager.get_connection()
