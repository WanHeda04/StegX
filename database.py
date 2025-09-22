import sqlite3
import datetime
import os

class HistoryDatabase:
    def __init__(self, db_path="stegx_history.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize the database and create tables if they don't exist"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                operation TEXT NOT NULL,
                file_type TEXT NOT NULL,
                file_path TEXT NOT NULL,
                message_length INTEGER,
                status TEXT NOT NULL
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_entry(self, operation, file_type, file_path, message_length=0, status="Success"):
        """Add a new entry to the history"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        cursor.execute('''
            INSERT INTO history (timestamp, operation, file_type, file_path, message_length, status)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (timestamp, operation, file_type, file_path, message_length, status))
        
        conn.commit()
        conn.close()
    
    def get_history(self, limit=50):
        """Get recent history entries"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT timestamp, operation, file_type, file_path, message_length, status
            FROM history
            ORDER BY timestamp DESC
            LIMIT ?
        ''', (limit,))
        
        results = cursor.fetchall()
        conn.close()
        return results
    
    def clear_history(self):
        """Clear all history entries"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM history')
        conn.commit()
        conn.close()