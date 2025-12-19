import customtkinter as ctk
from tkinter import messagebox
from tkcalendar import Calendar
import datetime
import json
import os
import shutil
import sys

# ================= PATH AMAN =================
if getattr(sys, 'frozen', False):
    APP_DIR = os.path.join(os.getenv('LOCALAPPDATA'), "MyTodoApp")
else:
    APP_DIR = os.path.dirname(os.path.abspath(__file__))

os.makedirs(APP_DIR, exist_ok=True)
DATA_FILE = os.path.join(APP_DIR, "data.json")
BACKUP_FILE = os.path.join(APP_DIR, "data_backup.json")


class TodoApp:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("Pastel Purple To-Do List 🐱")
        self.root.geometry("760x780")
        self.root.configure(fg_color="#F5E6FF")
        ctk.set_appearance_mode("light")

        # ================= HEADER =================
        header = ctk.CTkFrame(self.root, fg_color="#D7B6F7", corner_radius=25)
        header.pack(fill="x", pady=10, padx=20)

        ctk.CTkLabel(
            header,
            text="🐱  My To-Do List",
            font=("Poppins", 28, "bold"),
            text_color="white"
        ).pack(pady=14)

        # ================= INPUT AREA =================
        input_frame = ctk.CTkFrame(self.root, fg_color="#FFFFFF", corner_radius=20)
        input_frame.pack(padx=20, pady=10, fill="x")
        input_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.entry_task = ctk.CTkEntry(
            input_frame,
            placeholder_text="Tulis tugasnya di sini...",
            font=("Poppins", 14)
        )
        self.entry_task.grid(row=0, column=0, padx=8, pady=15, sticky="ew")

        self.selected_deadline = None
        self.priority_var = ctk.StringVar(value="Medium")

        ctk.CTkButton(
            input_frame,
            text="📅 Deadline",
            fg_color="#CBA0FF",
            hover_color="#A979FF",
            command=self.open_calendar
        ).grid(row=0, column=1, padx=5, sticky="ew")

        ctk.CTkOptionMenu(
            input_frame,
            values=["Urgent", "High", "Medium", "Low"],
            variable=self.priority_var,
            fg_color="#B57EFF",
            button_color="#9F63E8"
        ).grid(row=0, column=2, padx=5, sticky="ew")

        ctk.CTkButton(
            input_frame,
            text="Tambah 🐾",
            fg_color="#B57EFF",
            hover_color="#9F63E8",
            command=self.add_task
        ).grid(row=0, column=3, padx=8, sticky="ew")

        # ================= STATUS PANEL =================
        self.status_frame = ctk.CTkFrame(self.root, fg_color="#FFFFFF", corner_radius=20)
        self.status_frame.pack(padx=20, pady=8, fill="x")

        ctk.CTkLabel(
            self.status_frame,
            text="📊 Status Tugas",
            font=("Poppins", 18, "bold"),
            text_color="#6A3EA1"
        ).pack(pady=(12, 6))

        self.status_grid = ctk.CTkFrame(self.status_frame, fg_color="transparent")
        self.status_grid.pack(padx=20, pady=10, fill="x")

        for i in range(5):
            self.status_grid.grid_columnconfigure(i, weight=1)

        self.status_boxes = {}

        def make_status_box(col, title):
            box = ctk.CTkFrame(self.status_grid, fg_color="#F3E8FF", corner_radius=15)
            box.grid(row=0, column=col, padx=6, sticky="ew")

            ctk.CTkLabel(
                box,
                text=title,
                font=("Poppins", 12),
                text_color="#6A3EA1"
            ).pack(pady=(8, 2))

            value = ctk.CTkLabel(
                box,
                text="0",
                font=("Poppins", 20, "bold"),
                text_color="#4A2C6E"
            )
            value.pack(pady=(0, 8))
            self.status_boxes[title] = value

        make_status_box(0, "Total")
        make_status_box(1, "If Done")
        make_status_box(2, "In Progress")
        make_status_box(3, "Pending")
        make_status_box(4, "Need Approval")

        # ================= TASK LIST =================
        self.task_frame = ctk.CTkScrollableFrame(
            self.root,
            fg_color="#FFFFFF",
            width=690,
            height=430,
            corner_radius=15
        )
        self.task_frame.pack(pady=10)

        self.tasks = []
        self.load_data()
        self.update_status()
        self.check_deadlines()

        self.root.mainloop()

    # ================= CALENDAR =================
    def open_calendar(self):
        top = ctk.CTkToplevel(self.root)
        top.title("Pilih Deadline")
        top.geometry("300x350")
        top.grab_set()

        cal = Calendar(top, selectmode="day", date_pattern="yyyy-mm-dd")
        cal.pack(pady=20)

        def pilih():
            self.selected_deadline = cal.get_date()
            top.destroy()

        ctk.CTkButton(top, text="Pilih", command=pilih).pack(pady=10)

    # ================= ADD TASK =================
    def add_task(self):
        text = self.entry_task.get().strip()
        if not text or not self.selected_deadline:
            messagebox.showwarning("Warning", "Isi tugas dan deadline!")
            return

        self.create_task(
            text,
            self.selected_deadline,
            self.priority_var.get()
        )
        self.save_data()
        self.update_status()

        self.entry_task.delete(0, "end")
        self.selected_deadline = None

    # ================= CREATE TASK =================
    def create_task(self, text, deadline, priority, checked=False):
        row = ctk.CTkFrame(self.task_frame, fg_color="#F8F0FF", corner_radius=12)
        row.pack(fill="x", pady=6, padx=10)

        label = f"[{priority}] {text} (Deadline: {deadline})"

        checkbox = ctk.CTkCheckBox(
            row,
            text=label,
            font=("Poppins", 14),
            fg_color="#B57EFF",
            hover_color="#9F63E8",
            command=lambda: [self.save_data(), self.update_status()]
        )
        checkbox.pack(side="left", padx=12)

        if checked:
            checkbox.select()

        ctk.CTkButton(
            row,
            text="Deleted",
            width=60,
            fg_color="#FF7B9C",
            hover_color="#FF547C",
            command=lambda: self.delete_task(row)
        ).pack(side="right", padx=10)

        self.tasks.append((row, checkbox, text, deadline, priority))

    # ================= DELETE =================
    def delete_task(self, frame):
        self.tasks = [t for t in self.tasks if t[0] != frame]
        frame.destroy()
        self.save_data()
        self.update_status()

    # ================= SAVE / LOAD =================
    def save_data(self):
        data = []
        for _, checkbox, text, deadline, priority in self.tasks:
            data.append({
                "text": text,
                "deadline": deadline,
                "priority": priority,
                "done": int(checkbox.get())
            })
        if os.path.exists(DATA_FILE):
            shutil.copyfile(DATA_FILE, BACKUP_FILE)
        with open(DATA_FILE, "w") as f:
            json.dump(data, f, indent=4)

    def load_data(self):
        if not os.path.exists(DATA_FILE):
            return
        with open(DATA_FILE, "r") as f:
            data = json.load(f)

        for item in data:
            self.create_task(
                item.get("text", ""),
                item.get("deadline", ""),
                item.get("priority", "Medium"),
                item.get("done", 0) == 1
            )

    # ================= STATUS =================
    def update_status(self):
        total = len(self.tasks)
        done = sum(1 for _, c, *_ in self.tasks if c.get() == 1)
        pending = total - done

        self.status_boxes["Total"].configure(text=str(total))
        self.status_boxes["If Done"].configure(text=str(done))
        self.status_boxes["In Progress"].configure(text=str(pending))
        self.status_boxes["Pending"].configure(text=str(pending))
        self.status_boxes["Need Approval"].configure(text="0")

    # ================= DEADLINE REMINDER =================
    def check_deadlines(self):
        today = datetime.date.today()
        for _, checkbox, text, deadline, _ in self.tasks:
            try:
                d = datetime.datetime.strptime(deadline, "%Y-%m-%d").date()
                sisa = (d - today).days
                if 0 <= sisa <= 3 and checkbox.get() == 0:
                    messagebox.showinfo(
                        "Meong Reminder 🐱",
                        f"Tugas: {text}\nDeadline tinggal {sisa} hari!"
                    )
            except:
                pass
        self.root.after(60000, self.check_deadlines)


TodoApp()
