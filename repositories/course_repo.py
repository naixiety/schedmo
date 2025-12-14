# repositories/course_repo.py
from core.db import get_connection
from models.course import Course
import json

class CourseRepo:
    def __init__(self):
        self.conn = get_connection()

    #CREATE
    def add(self, course: Course):
        cur = self.conn.cursor()
        cur.execute("""
            INSERT INTO courses (code, subject, units, section, days, time_start, time_end, room, instructor)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            course.code,
            course.subject,
            course.units,
            course.section,
            json.dumps(course.days),
            course.time_start,
            course.time_end,
            course.room,
            course.instructor
        ))
        self.conn.commit()
        return cur.lastrowid

    #READ
    def get_all(self):
        cur = self.conn.cursor()
        cur.execute("SELECT * FROM courses ORDER BY subject COLLATE NOCASE")
        rows = cur.fetchall()
        return [
            {
                **row,
                "days": json.loads(row["days"])  # Deserialize JSON string to list
            }
            for row in rows
        ]

    def get_unique_subjects(self): # for the dropdown filter
        cur = self.conn.cursor()
        cur.execute("SELECT DISTINCT subject FROM courses ORDER BY subject COLLATE NOCASE")
        return [r["subject"] for r in cur.fetchall()]

    #UPDATE
    def update_course(self, course_id: int, updated_data: dict):
        cur = self.conn.cursor()
        cur.execute("""
        UPDATE courses
            SET code = ?, subject = ?, units = ?, section = ?, days = ?, time_start = ?, time_end = ?, room = ?, instructor = ?
            WHERE id = ?
        """, (
            updated_data['code'],
            updated_data['subject'],
            updated_data['units'],
            updated_data['section'],
            json.dumps(updated_data['days']),
            updated_data['time_start'],
            updated_data['time_end'],
            updated_data['room'],
            updated_data['instructor'],
            course_id
        ))
        self.conn.commit()

    #DELETE
    def delete(self, course_id: int):
        cur = self.conn.cursor()
        cur.execute("DELETE FROM courses WHERE id = ?", (course_id,))
        self.conn.commit()

    def delete_all(self):
        cur = self.conn.cursor()
        cur.execute("DELETE FROM courses")
        cur.execute("DELETE FROM sqlite_sequence WHERE name='courses'")  # reset counter id
        self.conn.commit()

    def close(self):
        self.conn.close()