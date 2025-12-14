# ui/components/courses_list.py
import customtkinter as ctk
from tkinter import ttk, messagebox
from controllers.course_controller import CourseController

class CoursesList(ctk.CTkFrame):

    def __init__(self, master, add_callback=None):
        super().__init__(master)
        self.add_callback = add_callback
        self.controller = CourseController()

        # Top Buttons
        top = ctk.CTkFrame(self)
        top.pack(fill="x", padx=8, pady=6)

        self.manage_btn = ctk.CTkButton(top, text="Manage Offerings", command=self.open_manage_popup)
        self.manage_btn.pack(side="left", padx=(0,10))

        self.delete_all_btn = ctk.CTkButton(top, text="Delete All Offerings", command=self.delete_all)
        self.delete_all_btn.pack(side="left", padx=(0,10))

        # Subject filter
        ctk.CTkLabel(top, text="Filter by subject:").pack(side="left", padx=(6,0))
        self.subject_var = ctk.StringVar(value="All")
        subjects = ["All"] + self.controller.get_unique_subjects()
        self.filter_combo = ttk.Combobox(top, values=subjects, textvariable=self.subject_var, state="readonly", width=30)
        self.filter_combo.pack(side="left", padx=6)
        self.filter_combo.bind("<<ComboboxSelected>>", lambda e: self.refresh_table())

        # Table
        table_frame = ctk.CTkFrame(self)
        table_frame.pack(fill="both", expand=True, padx=8, pady=6)

        self.tree = ttk.Treeview(table_frame, columns=("code", "subject", "section", "days", "time_start", "time_end", "room", "instr"),
                                 show="headings", selectmode="browse")
        for col, title, w in [("code", "Code", 70),
                              ("subject", "Subject", 220),
                              ("section", "Section", 60),
                              ("days", "Day", 40),
                              ("time_start", "Start Time", 60),
                              ("time_end", "End Time", 60),
                              ("room", "Room", 100),
                              ("instr", "Instructor", 100)]:
            self.tree.heading(col, text=title)
            self.tree.column(col, width=w, anchor="w")
        self.tree.pack(side="left", fill="both", expand=True)

        # vertical scrollbar
        from tkinter import Scrollbar
        scrollbar = Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="left", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)

        # Bottom Buttons
        btm_frame = ctk.CTkFrame(self)
        btm_frame.pack(fill="x", padx=8, pady=6)
        self.delete_btn = ctk.CTkButton(btm_frame, text="X DELETE Selected Offering", command=self.delete_selected)
        self.delete_btn.pack(side="left", padx=8)
        self.edit_btn = ctk.CTkButton(btm_frame, text="EDIT Selected Offering", command=self.edit_selected)
        self.edit_btn.pack(side="left", padx=8)
        self.add_btn = ctk.CTkButton(btm_frame, text="+ ADD selected to timetable", command=self.add_selected)
        self.add_btn.pack(side="right", padx=8)

        self.refresh_table()

    def refresh_table(self):
        # Clear tree
        for r in self.tree.get_children():
            self.tree.delete(r)

        rows = self.controller.get_all_courses()
        f = self.subject_var.get()
        if f and f != "All":
            rows = [r for r in rows if r["subject"] == f]

        for row in rows:
            # Merge days properly without separating T and H
            formatted_days = []
            days_list = row["days"]
            i = 0
            while i < len(days_list):
                if i + 1 < len(days_list) and days_list[i] == "T" and days_list[i + 1] == "H":
                    formatted_days.append("TH")
                    i += 2  # Skip the next day since it's part of "TH"
                else:
                    formatted_days.append(days_list[i])
                    i += 1

            # store id as iid so it can be fetched easily
            self.tree.insert("", "end", iid=row["id"], values=(
                    row["code"],
                    row["subject"],
                    row["section"],
                    ", ".join(formatted_days),  # Convert properly formatted list to a string
                    row["time_start"],
                    row["time_end"],
                    row["room"],
                    row["instructor"],
                ),
            )

    def delete_all(self):
        if messagebox.askyesno("Delete All", "Are you sure you want to delete ALL course offerings?"):
            try:
                self.controller.delete_all_courses()
                self.refresh_table()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete all: {e}")

    def edit_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Edit Offering", "Select a row to edit.")
            return

        rowid = int(sel[0])
        rows = self.controller.get_all_courses()
        row = next((r for r in rows if r["id"] == rowid), None)

        popup = ctk.CTkToplevel(self)
        popup.title("Edit Course Details")
        popup.geometry("600x300")

        popup.transient(self.winfo_toplevel())
        popup.attributes("-topmost", True)
        popup.grab_set()

        container = ctk.CTkFrame(popup)
        container.pack(fill="both", expand=True, padx=12, pady=12)

        entries = {}
        labels = ["code", "subject", "units", "section", "days", "time_start", "time_end", "room", "instructor"]
        for key in labels:
            row_frame = ctk.CTkFrame(container)
            row_frame.pack(fill="x", pady=6)
            lbl = ctk.CTkLabel(row_frame, text=key.capitalize(), width=15)
            lbl.pack(side="left")

            if key == "days":
                # Days will be a multi-line entry to accommodate lists
                ent = ctk.CTkEntry(row_frame)
                ent.pack(side="left", fill="x", expand=True, padx=6)
                ent.insert(0, ", ".join(row[key]))  # Convert days list to string
            else:
                ent = ctk.CTkEntry(row_frame)
                ent.pack(side="left", fill="x", expand=True, padx=6)
                ent.insert(0, row[key])  # Pre-fill current value

            entries[key] = ent

        def save_edit():
            updated_data = {k: entries[k].get().strip() for k in labels}
            if not updated_data["code"] or not updated_data["subject"]:
                messagebox.showwarning("Edit Offering", "Code and Subject are required.")
                return

            # Split days back into a list
            updated_data["days"] = [d.strip() for d in updated_data["days"].split(",")]

            try:
                self.controller.update_course(rowid, updated_data)
                self.refresh_table()
                popup.destroy()
            except Exception as e:
                messagebox.showerror("Edit Error", str(e))

        ctk.CTkButton(container, text="Save Changes", command=save_edit).pack(pady=12)

    def add_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Add to Timetable", "Please select a course offering first.")
            return

        course_id = int(sel[0])
        courses = self.controller.get_all_courses()
        course_details = next((c for c in courses if c["id"] == course_id), None)
        self.add_callback(course_details)

    def delete_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Delete Offering", "Select a row to delete.")
            return
        rowid = int(sel[0])
        if messagebox.askyesno("Delete Offering", "Delete the selected offering?"):
            self.controller.delete_course(rowid)
            self.refresh_table()

    def open_manage_popup(self):
        popup = ctk.CTkToplevel(self)
        popup.title("Manage Course Offerings")
        popup.geometry("600x700")  # portrait style

        popup.transient(self.winfo_toplevel())
        popup.attributes("-topmost", True)
        popup.grab_set()

        # Main container
        container = ctk.CTkFrame(popup)
        container.pack(fill="both", expand=True, padx=12, pady=12)

        # Entry fields frame (manual add)
        entry_frame = ctk.CTkFrame(container)
        entry_frame.pack(fill="x", pady=(0, 10))

        entries = {}
        labels = ["code", "subject", "units", "section", "days", "time start", "time end", "room", "instructor"]
        for key in labels:
            row = ctk.CTkFrame(entry_frame)
            row.pack(fill="x", pady=6)
            lbl = ctk.CTkLabel(row, text=key.capitalize(), width=15)
            lbl.pack(side="left")
            ent = ctk.CTkEntry(row)
            ent.pack(side="left", fill="x", expand=True, padx=6)
            entries[key] = ent

        def manual_add():
            vals = {k: entries[k].get().strip() for k in labels}
            if not vals["code"] or not vals["subject"]:
                messagebox.showwarning("Manual Add", "Code and Subject are required.")
                return
            try:
                self.controller.add_course(
                    vals["code"], vals["subject"], vals["units"], vals["section"],
                    vals["days"], vals["time_start"], vals["time_end"], vals["room"], vals["instructor"]
                )
                self.refresh_table()
                popup.destroy()
            except Exception as e:
                messagebox.showerror("Add Error", str(e))

        manual_btn = ctk.CTkButton(container, text="Manual Add", command=manual_add)
        manual_btn.pack(pady=8)

        # Divider
        ctk.CTkLabel(container, text="— OR —").pack(pady=6)

        # Auto add textarea
        ctk.CTkLabel(container, text="Paste Course Offering Data from myADNU Here:").pack(pady=(4,4))
        text_entry = ctk.CTkTextbox(container, width=560, height=100)
        text_entry.pack(fill="both", expand=True, pady=(0, 8))

        def auto_add():
            raw_text = text_entry.get("1.0", "end").strip()
            if not raw_text:
                messagebox.showwarning("Auto Add", "Paste some text first.")
                return
            added = self.controller.auto_add_from_text(raw_text)
            if added:
                messagebox.showinfo("Auto Add", f"Added {len(added)} offerings.")
                self.refresh_table()
                popup.destroy()
            else:
                messagebox.showinfo("Auto Add", "No valid offerings were found or added.")

        auto_btn = ctk.CTkButton(container, text="Auto Add", command=auto_add)
        auto_btn.pack(pady=6)

    def destroy(self):
        self.controller.close()
        super().destroy()
