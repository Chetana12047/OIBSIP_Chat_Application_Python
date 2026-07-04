import socket
import threading
import tkinter as tk
from tkinter import simpledialog, scrolledtext, messagebox
import sqlite3
import datetime

# ---------------- DATABASE ---------------- #

connection = sqlite3.connect("chat.db")

cursor = connection.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    message TEXT,
    timestamp TEXT
)
""")

connection.commit()

# ---------------- SERVER CONNECTION ---------------- #

HOST = '127.0.0.1'

PORT = 5555

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

client.connect((HOST, PORT))

# ---------------- LOGIN / REGISTER ---------------- #

def register():

    username = username_entry.get().strip()

    password = password_entry.get().strip()

    if username == "" or password == "":

        messagebox.showerror(
            "Error",
            "Please fill all fields."
        )

        return

    try:

        cursor.execute("""
        INSERT INTO users (username, password)
        VALUES (?, ?)
        """, (username, password))

        connection.commit()

        messagebox.showinfo(
            "Success",
            "Registration successful!"
        )

    except:

        messagebox.showerror(
            "Error",
            "Username already exists."
        )

def login():

    global nickname

    username = username_entry.get().strip()

    password = password_entry.get().strip()

    cursor.execute("""
    SELECT * FROM users
    WHERE username = ? AND password = ?
    """, (username, password))

    user = cursor.fetchone()

    if user:

        nickname = username

        login_window.destroy()

        start_chat()

    else:

        messagebox.showerror(
            "Error",
            "Invalid username or password."
        )

# ---------------- START CHAT WINDOW ---------------- #

def start_chat():

    global chat_window

    global text_area

    global input_area

    global send_button

    chat_window = tk.Tk()

    chat_window.title(f"Chat App - {nickname}")

    chat_window.geometry("700x700")

    chat_window.config(bg="#E3F2FD")

    # ---------------- HEADING ---------------- #

    heading = tk.Label(
        chat_window,
        text=f"Welcome, {nickname}",
        font=("Arial", 24, "bold"),
        bg="#E3F2FD",
        fg="#222222"
    )

    heading.pack(pady=15)

    # ---------------- CHAT AREA ---------------- #

    text_area = scrolledtext.ScrolledText(
        chat_window,
        font=("Arial", 13),
        wrap=tk.WORD,
        state='disabled',
        width=70,
        height=25,
        bg="white"
    )

    text_area.pack(padx=20, pady=10)

    # ---------------- LOAD OLD MESSAGES ---------------- #

    cursor.execute("""
    SELECT username, message, timestamp
    FROM messages
    """)

    old_messages = cursor.fetchall()

    text_area.config(state='normal')

    for msg in old_messages:

        text_area.insert(
            tk.END,
            f"[{msg[2]}] {msg[0]}: {msg[1]}\n"
        )

    text_area.config(state='disabled')

    # ---------------- INPUT FRAME ---------------- #

    input_frame = tk.Frame(
        chat_window,
        bg="#E3F2FD"
    )

    input_frame.pack(pady=10)

    # ---------------- INPUT AREA ---------------- #

    input_area = tk.Entry(
        input_frame,
        font=("Arial", 14),
        width=40
    )

    input_area.pack(
        side=tk.LEFT,
        padx=10,
        ipady=6
    )

    # ---------------- SEND BUTTON ---------------- #

    send_button = tk.Button(
        input_frame,
        text="Send",
        font=("Arial", 13, "bold"),
        bg="#4FC3F7",
        fg="black",
        width=10,
        height=1,
        command=write
    )

    send_button.pack(side=tk.LEFT)

    # ---------------- RECEIVE THREAD ---------------- #

    receive_thread = threading.Thread(
        target=receive
    )

    receive_thread.start()

    chat_window.mainloop()

# ---------------- RECEIVE MESSAGES ---------------- #

def receive():

    while True:

        try:

            message = client.recv(1024).decode('utf-8')

            if message == 'NICK':

                client.send(nickname.encode('utf-8'))

            else:

                text_area.config(state='normal')

                text_area.insert(
                    tk.END,
                    message + '\n'
                )

                text_area.yview(tk.END)

                text_area.config(state='disabled')

        except:

            messagebox.showerror(
                "Error",
                "Connection lost."
            )

            client.close()

            break

# ---------------- SEND MESSAGE ---------------- #

def write():

    message = input_area.get().strip()

    if message == "":

        return

    # EMOJI SUPPORT

    emoji_map = {
        ":smile:": "😄",
        ":heart:": "❤️",
        ":laugh:": "😂",
        ":sad:": "😢"
    }

    for key, value in emoji_map.items():

        message = message.replace(key, value)

    timestamp = datetime.datetime.now().strftime(
        "%H:%M"
    )

    full_message = (
        f"[{timestamp}] {nickname}: {message}"
    )

    client.send(full_message.encode('utf-8'))

    # SAVE MESSAGE TO DATABASE

    cursor.execute("""
    INSERT INTO messages
    (username, message, timestamp)
    VALUES (?, ?, ?)
    """, (
        nickname,
        message,
        timestamp
    ))

    connection.commit()

    input_area.delete(0, tk.END)

# ---------------- LOGIN WINDOW ---------------- #

login_window = tk.Tk()

login_window.title("Chat Application Login")

login_window.geometry("500x500")

login_window.config(bg="#E1F5FE")

# ---------------- HEADING ---------------- #

heading = tk.Label(
    login_window,
    text="Advanced Chat Application",
    font=("Arial", 24, "bold"),
    bg="#E1F5FE",
    fg="#222222"
)

heading.pack(pady=30)

# ---------------- USERNAME ---------------- #

username_label = tk.Label(
    login_window,
    text="Username",
    font=("Arial", 14, "bold"),
    bg="#E1F5FE"
)

username_label.pack(pady=10)

username_entry = tk.Entry(
    login_window,
    font=("Arial", 14),
    width=25
)

username_entry.pack(ipady=6)

# ---------------- PASSWORD ---------------- #

password_label = tk.Label(
    login_window,
    text="Password",
    font=("Arial", 14, "bold"),
    bg="#E1F5FE"
)

password_label.pack(pady=10)

password_entry = tk.Entry(
    login_window,
    font=("Arial", 14),
    width=25,
    show="*"
)

password_entry.pack(ipady=6)

# ---------------- LOGIN BUTTON ---------------- #

login_button = tk.Button(
    login_window,
    text="Login",
    font=("Arial", 14, "bold"),
    bg="#4FC3F7",
    fg="black",
    width=15,
    height=2,
    command=login
)

login_button.pack(pady=20)

# ---------------- REGISTER BUTTON ---------------- #

register_button = tk.Button(
    login_window,
    text="Register",
    font=("Arial", 14, "bold"),
    bg="#81C784",
    fg="black",
    width=15,
    height=2,
    command=register
)

register_button.pack(pady=10)

login_window.mainloop()

connection.close()