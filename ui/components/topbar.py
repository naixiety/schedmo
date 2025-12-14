import customtkinter as ctk
from PIL import Image

class Topbar(ctk.CTkFrame):
    def __init__(self, master, switch_page):
        super().__init__(master)
        self.switch_page = switch_page

        image = ctk.CTkImage(light_image=Image.open("ui/assets/home_icon.png"))
        self.back_btn = ctk.CTkButton(self, text="", image=image, width=50, command=lambda: self.switch_page("home"))
        self.back_btn.pack(side="left")