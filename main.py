import customtkinter as ctk

from ui.pages.schedule_editor_page import ScheduleEditorPage
from ui.pages.schedule_comparison_page import ScheduleComparisonPage
from ui.pages.home_page import HomePage

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("SchedMo - Visual Class Schedule Maker")
        self.geometry("1400x700")
        self.iconbitmap("ui/assets/schedmo.ico")
        self.resizable(False, False)
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("ui/theme/orange.json")

        self.current_page = None
        self.switch_page("home")

    def switch_page(self, page):
        if self.current_page:
            self.current_page.destroy()

        if isinstance(page, tuple):
            name, data = page
        else:
            name, data = page, None

        if name == "schedule_editor":
            self.current_page = ScheduleEditorPage(self, self.switch_page, import_path=data)
        elif name == "schedule_comparison":
            self.current_page = ScheduleComparisonPage(self, self.switch_page)
        elif name == "home":
            self.current_page = HomePage(self, self.switch_page)

        self.current_page.pack(fill="both", expand=True)

if __name__ == "__main__":
    app = App()
    app.mainloop()