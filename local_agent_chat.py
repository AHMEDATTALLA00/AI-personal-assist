"""Personal AI OS - local desktop control proof of concept for Windows 11.

This version does not accept network commands. Every action is started by a
human pressing a button on the local machine.
"""

import json
import urllib.request
import subprocess
import threading
import time
import tkinter as tk
from tkinter import messagebox, ttk
import webbrowser

import pyautogui

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.15


def in_background(fn, button):
    """Keep the interface responsive during a desktop test."""
    button.config(state="disabled")

    def worker():
        try:
            fn()
        except Exception as exc:
            root.after(0, lambda msg=str(exc): messagebox.showerror("Action failed", msg))
        finally:
            root.after(0, lambda: button.config(state="normal"))

    threading.Thread(target=worker, daemon=True).start()


def test_notepad():
    if not messagebox.askyesno(
        "Confirm desktop action",
        "Open Windows Notepad and type a test sentence?\n\n"
        "The app will type into the active window after 3 seconds.\n"
        "Do not touch the mouse or keyboard during the test.\n"
        "Move the mouse to the TOP-LEFT corner to trigger emergency stop."
    ):
        return
    subprocess.Popen(["notepad.exe"])
    time.sleep(3)
    pyautogui.write("Hello! Personal AI OS can control this Windows computer.", interval=0.045)


def test_website():
    if not messagebox.askyesno(
        "Confirm browser action", "Open https://example.com in your default browser?"
    ):
        return
    webbrowser.open("https://example.com", new=2)


root = tk.Tk()
root.title("Personal AI OS - Local Agent (Demo)")
root.geometry("620x590")
root.minsize(460, 305)
root.resizable(True, True)

frame = ttk.Frame(root, padding=22)
frame.pack(fill="both", expand=True)
ttk.Label(frame, text="Personal AI OS", font=("Segoe UI", 18, "bold")).pack(anchor="w")
ttk.Label(frame, text="Windows 11 local control — test version", font=("Segoe UI", 10)).pack(anchor="w", pady=(0, 12))
ttk.Label(
    frame,
    text="Every action requires your confirmation. No remote access is enabled.\n"
         "For emergency stop, move the mouse to the top-left corner.",
    wraplength=415, justify="left",
).pack(anchor="w", pady=(0, 15))

notepad_button = ttk.Button(frame, text="1. Open Notepad and type a test message")
notepad_button.config(command=lambda: in_background(test_notepad, notepad_button))
notepad_button.pack(fill="x", pady=5)

website_button = ttk.Button(frame, text="2. Open a safe demo website")
website_button.config(command=lambda: in_background(test_website, website_button))
website_button.pack(fill="x", pady=5)

ttk.Label(frame, text="LM Studio port").pack(anchor="w")
port_entry = ttk.Entry(frame, width=8)
port_entry.insert(0, "1234")
port_entry.pack(anchor="w")

history = []
from pathlib import Path
import sqlite3
from contextlib import closing

memory_file = Path(__file__).resolve().with_name("personal_memory.sqlite3")

def saved_notes(note=None):
    with closing(sqlite3.connect(memory_file)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS notes (text TEXT NOT NULL UNIQUE)")
        if note is not None:
            db.execute("INSERT OR IGNORE INTO notes(text) VALUES (?)", (note,))
        return [row[0] for row in db.execute("SELECT text FROM notes ORDER BY rowid")]


def remember_or_recall(prompt):
    if prompt.startswith("افتكر:"):
        note = prompt.partition(":")[2].strip()
        if not note:
            return "اكتب المعلومة بعد النقطتين."
        saved_notes(note)
        return "حفظت على جهازك: " + note
    if prompt.rstrip("؟? .") == "إيه اللي فاكره عني":
        return "\n".join(saved_notes()) or "لسه مفيش معلومات محفوظة بأمر افتكر."
    return None

def chat_messages(user_message):
    instruction = ("Answer in the user's language. Use earlier messages when answering "
                   "follow-up questions about the user. The following are notes the user "
                   "explicitly saved on this device:\n" + "\n".join(saved_notes()))
    return [{"role": "system", "content": instruction}, *history, user_message]
transcript = tk.Text(frame, wrap="word", height=9, state="disabled")
transcript.pack(fill="both", expand=True, pady=8)
question = ttk.Entry(frame, justify="right")
question.pack(fill="x")

def display(line):
    transcript.config(state="normal")
    transcript.insert("end", line + "\n\n")
    transcript.see("end")
    transcript.config(state="disabled")

def send():
    prompt = question.get().strip()
    if not prompt or send_button.instate(["disabled"]):
        return
    port = port_entry.get().strip()
    if not port.isascii() or not port.isdigit() or not 0 < int(port) < 65536:
        messagebox.showerror("LM Studio", "Enter the port shown in Model Server.")
        return
    base = f"http://127.0.0.1:{port}/v1"
    user_message = {"role": "user", "content": prompt}
    question.delete(0, "end")
    display("أنت: " + prompt)

    try:
        local_reply = remember_or_recall(prompt)
    except sqlite3.Error as exc:
        messagebox.showerror("تعذّر فتح الذاكرة", str(exc))
        return
    if local_reply is not None:
        display("المساعد: " + local_reply)
        return

    def request_reply():
        with urllib.request.urlopen(base + "/models", timeout=10) as response:
            models = json.load(response)["data"]
        model = next((m["id"] for m in models if "qwen" in m["id"].lower()), None)
        if not model:
            raise ValueError("Load Qwen in LM Studio and try again.")
        payload = {"model": model, "messages": chat_messages(user_message), "max_tokens": 768}
        request = urllib.request.Request(base + "/chat/completions",
            data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(request, timeout=180) as response:
            reply = json.load(response)["choices"][0]["message"]["content"]
        history.extend([user_message, {"role": "assistant", "content": reply}])
        root.after(0, lambda: display("المساعد: " + reply))

    in_background(request_reply, send_button)

send_button = ttk.Button(frame, text="إرسال", command=send)
send_button.pack(fill="x", pady=5)
question.bind("<Return>", lambda event: send())
root.mainloop()
