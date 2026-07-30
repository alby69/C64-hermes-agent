import sqlite3
import os

class SQLiteMemoryDB:
    """
    SQLite driver providing persistent store for Short Term Session Memory & logs.
    """
    def __init__(self, db_path: str = "memory/session_memory.db"):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.conn = sqlite3.connect(self.db_path)
        self.create_tables()

    def create_tables(self):
        with self.conn:
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS conversation_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT,
                    sender TEXT,
                    message TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS execution_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    task_id TEXT,
                    step_name TEXT,
                    status TEXT,
                    details TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)

    def add_message(self, session_id: str, sender: str, message: str):
        with self.conn:
            self.conn.execute(
                "INSERT INTO conversation_history (session_id, sender, message) VALUES (?, ?, ?)",
                (session_id, sender, message)
            )

    def log_execution(self, task_id: str, step_name: str, status: str, details: str):
        with self.conn:
            self.conn.execute(
                "INSERT INTO execution_logs (task_id, step_name, status, details) VALUES (?, ?, ?, ?)",
                (task_id, step_name, status, details)
            )

    def get_messages(self, session_id: str):
        cursor = self.conn.cursor()
        cursor.execute("SELECT sender, message, timestamp FROM conversation_history WHERE session_id = ?", (session_id,))
        return cursor.fetchall()

    def close(self):
        self.conn.close()
