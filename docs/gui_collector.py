import tkinter as tk
from tkinter import simpledialog, messagebox
from pathlib import Path
import csv
import os
import subprocess
import shutil
import webbrowser
from urllib.parse import quote

from collector import scan_and_save
from heatmap import main as generate_heatmap
from router_optimizer import main as optimize_router
from router_optimizer import OUTPUT_PATH as ROUTER_OUTPUT_PATH
from llm_suggester import make_prompt, save_prompt
from llm_suggester import OUTPUT_PATH as LLM_OUTPUT_PATH


def prompt_scan():
    label = simpledialog.askstring("Location label", "Enter a descriptive location label")
    if label is None:
        return

    coords = simpledialog.askstring("Coordinates", "Enter coordinates as lat,lon (optional)")
    latitude = longitude = None
    if coords:
        try:
            latitude, longitude = [float(value.strip()) for value in coords.split(",")]
        except ValueError:
            messagebox.showerror("Invalid coordinates", "Please enter coordinates in lat,lon format.")
            return

    try:
        count = scan_and_save(label=label, lat=latitude, lon=longitude)
        messagebox.showinfo("Scan saved", f"Saved {count} WiFi scan rows.")
    except Exception as exc:
        messagebox.showerror("Scan failed", f"Error while saving WiFi scan:\n{exc}")


def prompt_heatmap():
    try:
        generate_heatmap()
        map_path = Path(__file__).resolve().parent / "map.html"
        if not map_path.exists():
            messagebox.showerror("Heatmap failed", f"Heatmap was generated, but {map_path.name} could not be found.")
            return

        opened = False
        vscode_path = shutil.which("code")
        if vscode_path:
            try:
                url = quote(str(map_path.resolve()).replace('\\', '/'), safe=':/')
                subprocess.run([vscode_path, "--reuse-window", "--new-window", f"{str(map_path)}"], check=True)
                opened = True
            except Exception:
                opened = False

        if not opened:
            try:
                opened = webbrowser.open(map_path.as_uri(), new=2)
            except Exception:
                opened = False

        if not opened:
            try:
                os.startfile(str(map_path))
                opened = True
            except Exception:
                opened = False

        if opened:
            messagebox.showinfo("Heatmap generated", f"Heatmap saved to {map_path.name} and opened in VS Code or the system browser.")
        else:
            messagebox.showwarning("Heatmap generated", f"Heatmap saved to {map_path.name}, but could not be opened automatically.")
    except Exception as exc:
        messagebox.showerror("Heatmap failed", f"Error while generating heatmap:\n{exc}")


def get_latest_coordinates():
    rows = load_saved_scans()
    for row in reversed(rows):
        lat = row.get("lat")
        lon = row.get("lon")
        if lat and lon:
            try:
                return float(lat), float(lon)
            except ValueError:
                continue
    return None, None


def show_google_maps_location():
    latitude, longitude = get_latest_coordinates()
    if latitude is None or longitude is None:
        messagebox.showerror(
            "No device location",
            "No saved scan coordinates were found. Please run a WiFi scan first."
        )
        return

    try:
        url = f"https://www.google.com/maps/place/{latitude},{longitude}"
        opened = webbrowser.open(url, new=2)
        if not opened:
            raise RuntimeError("Could not open Google Maps in the default browser.")
        run_path = Path(__file__).resolve().parent
        messagebox.showinfo(
            "Google Maps",
            f"Opening Google Maps at exact device location:\nLatitude: {latitude}\nLongitude: {longitude}\n\nGUI run directory:\n{run_path}"
        )
    except Exception as exc:
        messagebox.showerror("Google Maps failed", f"Error opening Google Maps:\n{exc}")


def run_full_workflow():
    label = simpledialog.askstring("Location label", "Enter a descriptive location label")
    if label is None:
        return

    coords = simpledialog.askstring("Coordinates", "Enter coordinates as lat,lon (optional)")
    latitude = longitude = None
    if coords:
        try:
            latitude, longitude = [float(value.strip()) for value in coords.split(",")]
        except ValueError:
            messagebox.showerror("Invalid coordinates", "Please enter coordinates in lat,lon format.")
            return

    try:
        count = scan_and_save(label=label, lat=latitude, lon=longitude)
        generate_heatmap()
        optimize_router()
        prompt_text = make_prompt()
        output_path = Path(__file__).resolve().parent / "workflow_prompt.txt"
        output_path.write_text(prompt_text, encoding="utf-8")

        messagebox.showinfo(
            "Workflow complete",
            f"Saved {count} WiFi scan rows.\nHeatmap saved to map.html.\nPrompt saved to {output_path.name}.\nSee terminal for optimizer output."
        )
    except Exception as exc:
        messagebox.showerror("Workflow failed", f"Error while running full workflow:\n{exc}")


def clear_saved_data():
    confirm = messagebox.askyesno(
        "Confirm clear",
        "This will delete saved scans and generated outputs (wifi_points.csv, map.html, router_suggestions.txt, workflow_prompt.txt). Continue?",
    )
    if not confirm:
        return

    base = Path(__file__).resolve().parent
    paths = [
        base / "data" / "wifi_points.csv",
        base / "map.html",
        base / "router_suggestions.txt",
        base / "workflow_prompt.txt",
    ]

    errors = []
    for p in paths:
        try:
            if p.exists():
                p.unlink()
        except Exception as exc:
            errors.append(f"{p.name}: {exc}")

    if errors:
        messagebox.showerror("Clear failed", "Some files could not be removed:\n" + "\n".join(errors))
    else:
        messagebox.showinfo("Cleared", "All saved scans and generated outputs were removed.")


DATA_CSV = Path(__file__).resolve().parent / "data" / "wifi_points.csv"


def load_saved_scans():
    if not DATA_CSV.exists():
        return []
    try:
        with open(DATA_CSV, newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            return list(reader)
    except Exception:
        return []


def load_router_suggestions():
    try:
        with open(ROUTER_OUTPUT_PATH, encoding='utf-8') as f:
            return f.read().splitlines()
    except Exception:
        return []


def load_llm_prompt():
    try:
        with open(LLM_OUTPUT_PATH, encoding='utf-8') as f:
            return f.read().splitlines()
    except Exception:
        return []


def show_saved_scans():
    rows = load_saved_scans()
    w = tk.Toplevel()
    w.title("Saved WiFi Scans")
    w.geometry("800x400")

    frame = tk.Frame(w)
    frame.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

    lb = tk.Listbox(frame)
    lb.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    sb = tk.Scrollbar(frame, orient=tk.VERTICAL, command=lb.yview)
    sb.pack(side=tk.LEFT, fill=tk.Y)
    lb.config(yscrollcommand=sb.set)

    detail = tk.Text(w, height=8)
    detail.pack(fill=tk.X, padx=8, pady=(0,8))

    def populate():
        lb.delete(0, tk.END)
        if not rows:
            lb.insert(tk.END, "No saved scans found")
            return
        for r in rows:
            time = r.get('time','')
            label = r.get('label','') or ''
            lat = r.get('lat','')
            lon = r.get('lon','')
            ssid = r.get('ssid','')
            sig = r.get('signal','')
            lb.insert(tk.END, f"{time} | {label} | {lat},{lon} | {ssid} | {sig}")

    def on_select(evt):
        sel = lb.curselection()
        if not sel:
            return
        idx = sel[0]
        if idx >= len(rows):
            return
        r = rows[idx]
        detail.delete('1.0', tk.END)
        detail.insert(tk.END, "\n".join([f"{k}: {v}" for k,v in r.items()]))

    lb.bind('<<ListboxSelect>>', on_select)
    populate()
    btn_close = tk.Button(w, text="Close", command=w.destroy)
    btn_close.pack(pady=(0,8))


def show_llm_prompt():
    try:
        prompt_text = make_prompt()
        save_prompt(prompt_text)
    except Exception as exc:
        messagebox.showerror("LLM Prompt failed", f"Error while generating LLM prompt:\n{exc}")
        return

    lines = load_llm_prompt()
    w = tk.Toplevel()
    w.title("LLM Prompt Suggestion")
    w.geometry("700x400")

    text = tk.Text(w, wrap=tk.WORD)
    text.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)
    if lines:
        text.insert(tk.END, "\n".join(lines))
    else:
        text.insert(tk.END, "No LLM prompt found after generation.")

    btn_close = tk.Button(w, text="Close", command=w.destroy)
    btn_close.pack(pady=(0,8))


def generate_llm_prompt():
    try:
        prompt_text = make_prompt()
        save_prompt(prompt_text)
        messagebox.showinfo("LLM Prompt", f"LLM prompt saved to {LLM_OUTPUT_PATH.name}.")
    except Exception as exc:
        messagebox.showerror("LLM Prompt failed", f"Error while generating LLM prompt:\n{exc}")


def show_router_suggestions():
    try:
        optimize_router()
    except Exception as exc:
        messagebox.showerror("Router Optimizer failed", f"Error while optimizing router placement:\n{exc}")
        return

    lines = load_router_suggestions()
    w = tk.Toplevel()
    w.title("Router Optimizer Suggestions")
    w.geometry("700x400")

    text = tk.Text(w, wrap=tk.WORD)
    text.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)
    if lines:
        text.insert(tk.END, "\n".join(lines))
    else:
        text.insert(tk.END, "No router optimization suggestions found after running the optimizer.")

    btn_close = tk.Button(w, text="Close", command=w.destroy)
    btn_close.pack(pady=(0,8))


def main():
    root = tk.Tk()
    root.title("Campus WiFi Strength Mapping")
    try:
        root.state('zoomed')  # maximize window on Windows
    except Exception:
        root.attributes('-fullscreen', False)
    root.resizable(True, True)

    heading = tk.Label(root, text="Campus WiFi Strength Mapping", font=(None, 14, "bold"))
    heading.pack(pady=(12, 6))

    show_button = tk.Button(root, text="Show Saved Scans", width=18, command=show_saved_scans)
    show_button.pack(pady=(0,8))

    scan_button = tk.Button(root, text="Scan WiFi and Save", width=24, command=prompt_scan)
    scan_button.pack(pady=6)

    heatmap_button = tk.Button(root, text="Generate Heatmap", width=24, command=prompt_heatmap)
    heatmap_button.pack(pady=6)

    workflow_button = tk.Button(root, text="Run Full Workflow", width=24, command=run_full_workflow)
    workflow_button.pack(pady=6)

    show_router_button = tk.Button(root, text="Show Router Suggestions", width=24, command=show_router_suggestions)
    show_router_button.pack(pady=6)

    show_llm_button = tk.Button(root, text="Show LLM Prompt", width=24, command=show_llm_prompt)
    show_llm_button.pack(pady=6)

    google_maps_button = tk.Button(root, text="Show Google Maps Location", width=24, command=show_google_maps_location)
    google_maps_button.pack(pady=6)

    clear_button = tk.Button(root, text="Clear Saved Data", width=24, command=clear_saved_data)
    clear_button.pack(pady=6)

    quit_button = tk.Button(root, text="Quit", width=24, command=root.destroy)
    quit_button.pack(pady=(0, 12))

    root.mainloop()


if __name__ == "__main__":
    main()
