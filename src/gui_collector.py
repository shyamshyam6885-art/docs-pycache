import sys
import tkinter as tk
from tkinter import simpledialog, messagebox

try:
    from .collector import scan_and_save
except ImportError:
    from collector import scan_and_save


def scan():
    label = simpledialog.askstring("Label", "Point label")
    if label is None:
        return

    coords = simpledialog.askstring("Coords", "lat,lon (optional)")
    lat, lon = None, None
    if coords:
        try:
            lat, lon = [float(x.strip()) for x in coords.split(",")]
        except ValueError:
            messagebox.showerror("Coords", "Invalid coordinates format")
            return

    try:
        scan_and_save(label, lat, lon)
        messagebox.showinfo("Saved", "WiFi scan saved successfully")
    except Exception as exc:
        messagebox.showerror("Error", f"Failed to save scan: {exc}")


root = tk.Tk()
root.title("Field Collector")
root.geometry("320x120")
btn = tk.Button(root, text="Scan WiFi and Save", command=scan)
btn.pack(padx=20, pady=30)
root.mainloop()
