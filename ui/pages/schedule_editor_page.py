# ui/pages/schedule_editor_page.py
import customtkinter as ctk
from ui.components.topbar import Topbar
from ui.components.courses_list import CoursesList
from ui.components.timetable_canvas import TimetableCanvas
from controllers.schedule_controller import ScheduleController

class ScheduleEditorPage(ctk.CTkFrame):
    def __init__(self, master, switch_page, import_path=None):
        super().__init__(master)
        self.switch_page = switch_page
        self.controller = ScheduleController()

        if import_path:
            self.controller.clear_schedule()
            imported = self.service.import_json(import_path)
            for entry in imported:
                self.controller.add_course(entry)

        self.topbar = Topbar(self, switch_page=self.switch_page)
        self.topbar.pack(side="top", fill="x")

        container = ctk.CTkFrame(self)
        container.pack(fill="both", expand=True)

        # Left: courses
        self.left_frame = ctk.CTkFrame(container)
        self.left_frame.pack(side="left", fill="y")
        self.left_frame.configure(width=600)
        self.left_frame.pack_propagate(False)  # so that the frame won't shrink or expand

        self.courses_list = CoursesList(self.left_frame, add_callback=self.handle_add_to_timetable)
        self.courses_list.pack(fill="both", expand=True)

        # Right: schedule
        self.right_frame = ctk.CTkFrame(container)
        self.right_frame.pack(side="left", fill="both", expand=True, padx=8, pady=8)

        self.timetable = TimetableCanvas(self.right_frame)
        self.timetable.pack(side="left", fill="both", expand=True)

    def handle_add_to_timetable(self, course):
        return self.timetable.add_entry(course)
