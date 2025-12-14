# core/db.py
import sqlite3
from core.config import DB_FILE

def get_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_connection() as conn:
        cur = conn.cursor()

        # COURSES
        cur.execute("""
            CREATE TABLE IF NOT EXISTS courses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT,
                subject TEXT NOT NULL,
                units INTEGER NOT NULL,
                section TEXT NOT NULL,
                days TEXT NOT NULL,
                time_start TEXT NOT NULL,
                time_end TEXT NOT NULL,
                room TEXT NOT NULL,
                instructor TEXT NOT NULL
            );
        """)

        # SCHEDULE
        cur.execute("""
            CREATE TABLE IF NOT EXISTS schedule (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT,
                subject TEXT NOT NULL,
                units INTEGER NOT NULL,
                section TEXT NOT NULL,
                days TEXT NOT NULL,
                time_start TEXT NOT NULL,
                time_end TEXT NOT NULL,
                room TEXT NOT NULL,
                instructor TEXT NOT NULL
            );
        """)

init_db()