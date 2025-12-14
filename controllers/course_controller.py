#controllers/course_controller.py
from models.course import Course
from services.course_service import CourseService

class CourseController:
    def __init__(self):
        self.service = CourseService()

    def add_course(self, code, subject, units, section, days, time_start, time_end, room, instructor):
        return self.service.add_course(
            code=code,
            subject=subject,
            units=units,
            section=section,
            days=days,
            time_start=time_start,
            time_end=time_end,
            room=room,
            instructor=instructor,
        )

    def update_course(self, course_id: int, updated_data: dict):
        self.service.update_course(course_id, updated_data)

    def get_all_courses(self):
        return self.service.get_all()

    def get_unique_subjects(self):
        return self.service.get_unique_subjects()

    def delete_course(self, course_id: int):
        self.service.delete_course(course_id)

    def delete_all_courses(self):
        self.service.delete_all()

    def auto_add_from_text(self, raw_text: str):
        return self.service.auto_add_from_text(raw_text)

    def close(self):
        self.service.close()
