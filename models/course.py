#models/course.py
from dataclasses import dataclass
from typing import Optional, List

@dataclass
class Course:
    id: Optional[int]
    code: str
    subject: str
    units: int
    section: str
    days: List[str]
    time_start: str
    time_end: str
    room: str
    instructor: str
