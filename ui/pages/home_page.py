import customtkinter as ctk
from PIL import Image
from tkinter import filedialog, messagebox
from controllers.schedule_controller import ScheduleController

class HomePage(ctk.CTkFrame):
    def __init__(self, master, switch_page):
        super().__init__(master)
        self.switch_page = switch_page
        self.controller = ScheduleController()

        self.configure(fg_color="#fffaed")

        bg_img = ctk.CTkImage(light_image=Image.open("ui/assets/home_bg.png"), size=(1400, 700))
        ctk.CTkLabel(self, text="", image=bg_img).place(x=0, y=0, relwidth=1, relheight=1)

        self.button_frame = ctk.CTkFrame(self, height=300, width=400)
        self.button_frame.pack(side="bottom", pady=100)

        add_img = ctk.CTkImage(light_image=Image.open("ui/assets/add.png"), size=(200, 200))
        edit_img = ctk.CTkImage(light_image=Image.open("ui/assets/edit.png"), size=(200, 200))
        compare_img = ctk.CTkImage(light_image=Image.open("ui/assets/compare.png"), size=(200, 200))

        self.add_btn = ctk.CTkButton(self.button_frame, text="", image=add_img, width=200,
                                      command=lambda: self.switch_page("schedule_editor"))
        self.add_btn.pack(side="left", pady=10, padx=10)

        self.edit_btn = ctk.CTkButton(self.button_frame, text="", image=edit_img, width=200,
                                      command=self.edit_existing_sched)
        self.edit_btn.pack(side="left", pady=10, padx=10)

        self.compare_btn = ctk.CTkButton(self.button_frame, text="", image=compare_img, width=200,
                                         command=lambda: self.switch_page("schedule_comparison"))
        self.compare_btn.pack(side="left", pady=10, padx=10)

    def edit_existing_sched(self):
        if not messagebox.askyesno(
                "Edit Existing Schedule",
                "This will delete the current schedule and load a saved one.\n\nContinue?"
        ):
            return

        path = filedialog.askopenfilename(
            filetypes=[("JSON Files", "*.json")]
        )
        if not path:
            return

        try:
            from controllers.schedule_controller import ScheduleController
            import json
            from models.schedule_entry import ScheduleEntry

            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)

            imported_entries = []

            for entry_data in data:
                imported_entries.append(ScheduleEntry(**entry_data))

            self.controller.clear()
            for entry in imported_entries:
                self.controller.add_entry(entry.__dict__)

            messagebox.showinfo("Import Successful", "Schedule imported successfully.")
            self.switch_page("schedule_editor")

        except Exception as e:
            messagebox.showerror("Import Failed", str(e))