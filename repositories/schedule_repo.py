# repositories/schedule_repo.py
from core.db import get_connection
from models.schedule_entry import ScheduleEntry
import json


class ScheduleRepo:
    def __init__(self):
        self.conn = get_connection()

    # CREATE
    def add(self, entry: ScheduleEntry):
        cur = self.conn.cursor()
        cur.execute(
            """
            INSERT INTO schedule (code, subject, units, section, days, time_start, time_end, room, instructor)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                entry.code,
                entry.subject,
                entry.units,
                entry.section,
                json.dumps(entry.days),  # Serialize days to JSON
                entry.time_start,
                entry.time_end,
                entry.room,
                entry.instructor,
            ),
        )
        self.conn.commit()
        return cur.lastrowid

    # READ
    def get_all(self):
        cur = self.conn.cursor()
        cur.execute("SELECT * FROM schedule ORDER BY subject COLLATE NOCASE")
        rows = cur.fetchall()
        return [
            ScheduleEntry(
                id=row["id"],
                code=row["code"],
                subject=row["subject"],
                units=row["units"],
                section=row["section"],
                days=json.loads(row["days"]),  # Deserialize JSON string back to list
                time_start=row["time_start"],
                time_end=row["time_end"],
                room=row["room"],
                instructor=row["instructor"],
            )
            for row in rows
        ]

    # DELETE
    def delete(self, entry_id: int) -> bool:
        cur = self.conn.cursor()
        cur.execute("DELETE FROM schedule WHERE id = ?", (entry_id,))
        self.conn.commit()
        return cur.rowcount > 0

    def clear_all(self):
        cur = self.conn.cursor()
        cur.execute("DELETE FROM schedule")
        self.conn.commit()

    def close(self):
        self.conn.close()