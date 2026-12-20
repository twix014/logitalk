from customtkinter import *
from tkinter import filedialog
import socket
import threading
import winsound
from queue import Queue
from PIL import Image
import base64
import io

set_appearance_mode("dark")

client = socket.socket()
messages = Queue()
name = ""

win = CTk()
win.geometry("300x250")
win.title("Авторизація")


# Надсилання фотографії
def send_photo():
    path = filedialog.askopenfilename(
        filetypes=[("Зображення", "*.png *.jpg *.jpeg")]
    )

    if path:
        photo = Image.open(path).convert("RGB")
        photo.thumbnail((800, 800))

        buffer = io.BytesIO()
        photo.save(buffer, format="JPEG")

        data = base64.b64encode(buffer.getvalue()).decode()

        message = "PHOTO|" + name + "|" + data
        client.sendall((message + "\n").encode())


# Отримання повідомлень
def receive():
    try:
        for message in client.makefile("rb"):
            messages.put(message.decode().strip())
    except OSError:
        pass


# Надсилання повідомлення
def send():
    text = message_entry.get()

    if text.strip():
        message = name + ": " + text
        client.sendall((message + "\n").encode())
        message_entry.delete(0, END)


# Оновлення чату
def update_chat():
    while not messages.empty():
        text = messages.get()

        if text.startswith("PHOTO|"):
            _, author, data = text.split("|", 2)

            photo = Image.open(io.BytesIO(base64.b64decode(data)))
            photo.thumbnail((250, 250))

            picture = CTkImage(
                light_image=photo, dark_image=photo, size=photo.size
            )

            label = CTkLabel(chat_field, text=author,
                             image=picture, compound="top")
            label.image = picture
            own = author == name

        else:
            own = text.startswith(name + ": ")

            color = "#000000" if own else "#888686"

            label = CTkLabel(chat_field, text=text,
                             fg_color=color, corner_radius=10,
                             padx=10, pady=5, wraplength=300)

        side = "e" if own else "w"
        label.pack(anchor=side, pady=5, padx=5)

        if not own:
            winsound.MessageBeep()

    win.after(100, update_chat)


# Авторизація та відкриття чату
def login():
    global name, chat_field, message_entry

    name = name_entry.get().strip()

    if not name or "|" in name or ":" in name:
        error_label.configure(text="Введіть коректне ім'я!")
        return

    try:
        client.connect(("192.168.1.109", 5555))
    except OSError:
        error_label.configure(text="Сервер недоступний!")
        return

    login_frame.destroy()

    # ===== ДИЗАЙН ЧАТУ =====

    win.geometry("500x400")
    win.title("School Chat")
    win.configure(fg_color="#202020")

    title = CTkLabel(win, text="Вітаємо, " + name + "!",
                     font=("Arial", 20))
    title.pack(pady=10)

    chat_field = CTkScrollableFrame(win, fg_color="#4D4D4D")
    chat_field.pack(fill="both", expand=True, padx=10, pady=5)

    bottom = CTkFrame(win)
    bottom.pack(fill="x", padx=10, pady=10)

    photo_button = CTkButton(bottom, text="📷", width=40,
                            command=send_photo)
    photo_button.pack(side="left", padx=5)

    send_button = CTkButton(bottom, text="➤", width=45,
                           command=send)
    send_button.pack(side="right", padx=5)

    message_entry = CTkEntry(bottom, placeholder_text="Повідомлення...")
    message_entry.pack(side="left", fill="x",
                       expand=True, padx=5, pady=5)

    message_entry.bind("<Return>", lambda event: send())

    threading.Thread(target=receive, daemon=True).start()

    update_chat()


# ===== ДИЗАЙН АВТОРИЗАЦІЇ =====

login_frame = CTkFrame(win)
login_frame.pack(fill="both", expand=True, padx=10, pady=10)

title = CTkLabel(login_frame, text="Авторизація", font=("Arial", 25))
title.pack(pady=20)

name_entry = CTkEntry(login_frame, placeholder_text="Введіть своє ім'я")
name_entry.pack(pady=5)

login_button = CTkButton(login_frame, text="Увійти", command=login)
login_button.pack(pady=10)

error_label = CTkLabel(login_frame, text="", text_color="red")
error_label.pack()

win.mainloop()


