import base64
import threading
import os
from socket import socket, AF_INET, SOCK_STREAM
from customtkinter import *
from tkinter import filedialog
from PIL import Image
set_appearance_mode("Light")
set_default_color_theme("blue")
class MainWindow(CTk):
    def __init__(self):
        super().__init__()
        self.geometry("500x500")
        self.title("Chat Client")
        self.username = "User"
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.menu_frame = CTkFrame(self, width=200, corner_radius=0)
        self.menu_frame.grid(row=0, column=0, rowspan=2, sticky="ns")
        self.menu_frame.grid_propagate(False)
        self.menu_frame.grid_remove()
        self.is_show_menu = False
        self.chat_field = CTkScrollableFrame(self)
        self.chat_field.grid(row=0, column=1, padx=10, pady=(40, 10), sticky="nsew")
        self.input_frame = CTkFrame(self, fg_color="transparent")
        self.input_frame.grid(row=1, column=1, padx=10, pady=10, sticky="ew")
        self.input_frame.grid_columnconfigure(0, weight=1)
        self.message_entry = CTkEntry(
            self.input_frame,
            placeholder_text="Введіть повідомлення:",
            height=40
        )
        self.message_entry.grid(row=0, column=0, padx=(0, 5), sticky="ew")

        self.open_img_button = CTkButton(
            self.input_frame, text="📂", width=40, command=self.open_image
        )
        self.open_img_button.grid(row=0, column=1, padx=5)

        self.send_button = CTkButton(
            self.input_frame, text=">", width=40, command=self.send_message
        )
        self.send_button.grid(row=0, column=2)
        self.menu_btn = CTkButton(self, text="▶️", width=30, command=self.toggle_menu)
        self.menu_btn.place(x=5, y=5)
        self.menu_label = CTkLabel(self.menu_frame, text="Налаштування", font=("Arial", 18))
        self.menu_label.pack(pady=(40, 10))
        self.name_entry = CTkEntry(self.menu_frame, placeholder_text="Ваш нік")
        self.name_entry.pack(pady=10, padx=10)
        self.save_button = CTkButton(self.menu_frame, text="Зберегти нік", command=self.save_name)
        self.save_button.pack(pady=10)
        self.theme_switch = CTkSwitch(self.menu_frame, text="Темна тема", command=self.switch_theme)
        self.theme_switch.pack(pady=20)
        threading.Thread(target=self.safe_connect, daemon=True).start()
    def toggle_menu(self):
        if self.is_show_menu:
            self.menu_frame.grid_remove()
            self.menu_btn.configure(text="▶️")
        else:
            self.menu_frame.grid()
            self.menu_btn.configure(text="◀️")
        self.is_show_menu = not self.is_show_menu
    def switch_theme(self):
        if self.theme_switch.get() == 1:
            set_appearance_mode("Dark")
        else:
            set_appearance_mode("Light")
    def add_message(self, message, img=None):
        msg_frame = CTkFrame(self.chat_field)
        msg_frame.pack(pady=5, padx=5, anchor="w", fill="x")
        if img:
            lbl = CTkLabel(msg_frame, text=message, image=img, compound="top", justify="left")
            lbl.image = img
        else:
            lbl = CTkLabel(msg_frame, text=message, wraplength=350, justify="left")
        lbl.pack(padx=10, pady=5)
    def send_message(self):
        msg = self.message_entry.get()
        if not msg:
            return
        self.add_message(f"Ви: {msg}")
        try:
            self.sock.sendall(f"TEXT@{self.username}@{msg}\n".encode())
        except:
            pass
        self.message_entry.delete(0, END)
    def open_image(self):
        path = filedialog.askopenfilename()
        if not path:
            return
        try:
            with open(path, "rb") as f:
                b64 = base64.b64encode(f.read()).decode()
            self.sock.sendall(f"IMAGE@{self.username}@{os.path.basename(path)}@{b64}\n".encode())
            img = CTkImage(Image.open(path), size=(200, 200))
            self.add_message("Ви надіслали фото:", img)
        except Exception as e:
            self.add_message(f"Помилка: {e}")
    def save_name(self):
        if self.name_entry.get():
            self.username = self.name_entry.get()
            self.add_message(f"Нік змінено на: {self.username}")
    def safe_connect(self):
        try:
            self.sock = socket(AF_INET, SOCK_STREAM)
            self.sock.connect(("localhost", 8080))
            self.sock.send(f"TEXT@{self.username}@[SYSTEM] Приєднався до чату\n".encode())
        except:
            self.add_message("Система: офлайн-режим")
if __name__ == "__main__":
    app = MainWindow()
    app.mainloop()