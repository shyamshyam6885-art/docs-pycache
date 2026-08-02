from pathlib import Path
import subprocess
import csv
import datetime

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
OUT_CSV = DATA_DIR / "wifi_points.csv"


def parse_netsh(output):
    nets = []
    ssid = None
    bssid = None
    for line in output.splitlines():
        line = line.strip()
        if line.startswith("SSID "):
            ssid = line.split(":", 1)[1].strip()
        elif line.startswith("BSSID "):
            bssid = line.split(":", 1)[1].strip()
        elif line.startswith("Signal"):
            sig = line.split(":", 1)[1].strip()
            nets.append({"ssid": ssid, "bssid": bssid, "signal": sig})
    return nets


def scan_and_save(label=None, lat=None, lon=None):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    out = subprocess.check_output(
        ["netsh", "wlan", "show", "networks", "mode=bssid"],
        text=True, errors="ignore"
    )
    nets = parse_netsh(out)
    now = datetime.datetime.utcnow().isoformat()
    with open(OUT_CSV, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["time", "label", "lat", "lon", "ssid", "bssid", "signal"],
        )
        if f.tell() == 0:
            writer.writeheader()
        for n in nets:
            writer.writerow(
                {
                    "time": now,
                    "label": label,
                    "lat": lat,
                    "lon": lon,
                    "ssid": n["ssid"],
                    "bssid": n["bssid"],
                    "signal": n["signal"],
                }
            )


if __name__ == "__main__":
    label = input("Location label (e.g., Library Entrance): ").strip()
    coords = input("Coordinates (lat,lon) or leave blank: ").strip()
    lat, lon = None, None
    if coords:
        try:
            lat, lon = [float(x.strip()) for x in coords.split(",")]
        except ValueError:
            lat, lon = None, None
    scan_and_save(label, lat, lon)
    print(f"Saved scan to {OUT_CSV}")
