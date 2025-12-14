# ui/components/timetable_canvas.py
import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
from controllers.schedule_controller import ScheduleController
from models.schedule_entry import ScheduleEntry

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
HOUR_HEIGHT = 60
COL_WIDTH = 160
HEADER_HEIGHT = 30
LEFT_COL_WIDTH = 70

class TimetableCanvas(ctk.CTkFrame):

    def __init__(self, master):
        super().__init__(master)
        self.controller = ScheduleController()

        # Toolbar
        toolbar = ctk.CTkFrame(self, height=44)
        toolbar.pack(fill="x", pady=4)

        ctk.CTkLabel(
            toolbar,
            text="Schedule Timetable",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(side="left", padx=8)

        export_btn = ctk.CTkButton(toolbar, text="Export JSON", command=self.export_json)
        export_btn.pack(side="right", padx=8)

        # Canvas
        wrapper = ctk.CTkFrame(self)
        wrapper.pack(fill="both", expand=True, padx=8, pady=8)

        self.canvas = tk.Canvas(wrapper, bg="#f7f7f7") #67
        self.canvas.grid(row=0, column=0, sticky="nsew")

        vbar = tk.Scrollbar(wrapper, orient="vertical", command=self.canvas.yview)
        vbar.grid(row=0, column=1, sticky="ns")
        self.canvas.configure(yscrollcommand=vbar.set)

        hbar = tk.Scrollbar(wrapper, orient="horizontal", command=self.canvas.xview)
        hbar.grid(row=1, column=0, sticky="ew")
        self.canvas.configure(xscrollcommand=hbar.set)

        wrapper.grid_rowconfigure(0, weight=1)
        wrapper.grid_columnconfigure(0, weight=1)

        self.canvas.bind("<Configure>", lambda e: self.redraw())
        self.redraw()

    # Drawing

    def redraw(self): # refreshing
        self.canvas.delete("all")
        self.draw_grid()
        for course in self.controller.get_all():
            self.draw_course(course)

        self.canvas.config(scrollregion=self.canvas.bbox("all"))

    def draw_grid(self): # empty template background
        from services.schedule_service import ScheduleService
        s = ScheduleService()

        grid_height = HEADER_HEIGHT + (s.END_HOUR - s.START_HOUR) * HOUR_HEIGHT
        grid_width = LEFT_COL_WIDTH + len(DAYS) * COL_WIDTH
        self.canvas.config(width=grid_width, height=grid_height)

        # Header Row
        for i, day in enumerate(DAYS): # Header Row
            x = LEFT_COL_WIDTH + i * COL_WIDTH
            self.canvas.create_text(x + 80, 15, text=day, font=("Helvetica", 10, "bold"))

        # Hour Markers
        for h in range(s.START_HOUR, s.END_HOUR): # Hour Markers
            y = HEADER_HEIGHT + (h - s.START_HOUR) * HOUR_HEIGHT
            self.canvas.create_text(35, y, text=f"{h % 12 or 12}:00")

        # Vertical grid lines
        for i in range(len(DAYS) + 1):
            x = LEFT_COL_WIDTH + i * COL_WIDTH
            self.canvas.create_line(x, HEADER_HEIGHT, x, grid_height, fill="#cccccc")

        # Horizontal Grid Lines
        for h in range(s.START_HOUR, s.END_HOUR + 1):  # Horizontal grid lines for each hour
            y = HEADER_HEIGHT + (h - s.START_HOUR) * HOUR_HEIGHT
            self.canvas.create_line(LEFT_COL_WIDTH, y, grid_width, y, fill="#cccccc")

            half_y = y + HOUR_HEIGHT / 2
            self.canvas.create_line(LEFT_COL_WIDTH, half_y, grid_width, half_y, fill="#E6E6E6")

    def draw_course(self, course):
        from services.schedule_service import ScheduleService
        from utils.time_parser import TimeParser
        s = ScheduleService()

        day_mapping = {
            "M": "Mon",
            "T": "Tue",
            "W": "Wed",
            "TH": "Thu",
            "F": "Fri",
            "S": "Sat"
        }


        days = getattr(course, "days", [])
        start = TimeParser.parse_time(getattr(course, "time_start", "00:00"))
        end = TimeParser.parse_time(getattr(course, "time_end", "00:00"))

        translated_days = [day_mapping.get(d, d) for d in days]

        for d in translated_days:
            if d not in DAYS:
                print(f"Skipping invalid day: {d}")
                continue

            col = DAYS.index(d)
            x1 = LEFT_COL_WIDTH + col * COL_WIDTH
            y1 = HEADER_HEIGHT + (start - s.START_HOUR) * HOUR_HEIGHT
            x2 = x1 + COL_WIDTH
            y2 = HEADER_HEIGHT + (end - s.START_HOUR) * HOUR_HEIGHT

            rect = self.canvas.create_rectangle(x1, y1, x2, y2, fill="#FF8C42", outline="#000000")
            self.canvas.tag_bind(rect, "<Button-1>", lambda e, c=course: self.show_popup(c))

            self.canvas.create_text(
                (x1 + x2) // 2,
                (y1 + y2) // 2 - 12,
                text=getattr(course, 'code', ''),
                font=("Helvetica", 20, "bold"),
                fill="black"
            )

            self.canvas.create_text(
                (x1 + x2) // 2,
                (y1 + y2) // 2 + 13,
                text=getattr(course, 'section', ''),
                font=("Helvetica", 15),
                fill="black"
            )

    # Actions
    def add_entry(self, course):
        if not self.controller.add_entry(course):
            messagebox.showerror("Conflict", "Schedule conflict detected.")
            return False

        self.redraw()
        return True

    def show_popup(self, schedule: ScheduleEntry):
        win = ctk.CTkToplevel(self)
        win.geometry("360x320")
        win.title("Schedule Entry")

        win.transient(self.winfo_toplevel())
        win.attributes("-topmost", True)
        win.grab_set()

        # Course details
        ctk.CTkLabel(win, text=schedule.code, font=ctk.CTkFont(size=16, weight="bold")).pack(pady=6)
        ctk.CTkLabel(win, text=f"Subject: {schedule.subject}", font=ctk.CTkFont(size=12)).pack(pady=2)
        ctk.CTkLabel(win, text=f"Section: {schedule.section}").pack(pady=2)
        ctk.CTkLabel(win, text=f"Days: {', '.join(schedule.days)}").pack(pady=2)
        ctk.CTkLabel(win, text=f"Time: {schedule.time_start} - {schedule.time_end}").pack(pady=2)
        ctk.CTkLabel(win, text=f"Room: {schedule.room}").pack(pady=2)
        ctk.CTkLabel(win, text=f"Instructor: {schedule.instructor}").pack(pady=2)

        def delete():
            removed = self.controller.remove_entry(schedule.id)
            if removed:
                self.redraw()  # Refresh
                win.destroy()
            else:
                messagebox.showerror("Error", "Failed to delete the schedule entry.")

        btns = ctk.CTkFrame(win)
        btns.pack(pady=10)
        ctk.CTkButton(btns, text="Delete", command=delete).pack(side="left", padx=8)
        ctk.CTkButton(btns, text="Close", command=win.destroy).pack(side="left", padx=8)


    # Export

    def export_json(self):
        path = filedialog.asksaveasfilename(
            title="Export Schedule",
            defaultextension=".json",
            filetypes=[("JSON Files", "*.json")]
        )
        if not path:
            return

        try:
            # Call the controller's export function
            self.controller.export_to_json(path)
            # Notify the user of a successful export
            messagebox.showinfo("Export Successful", "Schedule exported to JSON.")
        except Exception as e:
            messagebox.showerror("Export Error", f"An error occurred while exporting: {e}")
