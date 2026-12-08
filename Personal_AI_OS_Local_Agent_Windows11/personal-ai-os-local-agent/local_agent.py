"""Personal AI OS - local desktop control proof of concept for Windows 11.

This version does not accept network commands. Every action is started by a
human pressing a button on the local machine.
"""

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
root.geometry("470x315")
root.minsize(460, 305)
root.resizable(False, False)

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

ttk.Label(frame, text="Next milestone: secure website-to-PC task connection.", foreground="#555555").pack(anchor="w", pady=(16, 0))
root.mainloop()
