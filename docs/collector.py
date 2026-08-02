from pathlib import Path
import subprocess
import csv
import datetime

ROOT_DIR = Path(__file__).resolve().parent
DATA_DIR = ROOT_DIR / "data"
OUT_CSV = DATA_DIR / "wifi_points.csv"


def parse_netsh(output):
    networks = []
    ssid = None
    bssid = None
    for line in output.splitlines():
        line = line.strip()
        if not line:
            continue

        if line.startswith("SSID ") and ":" in line:
            ssid = line.split(":", 1)[1].strip()
            bssid = None
        elif line.startswith("BSSID ") and ":" in line:
            bssid = line.split(":", 1)[1].strip()
        elif line.startswith("Signal") and ":" in line:
            signal = line.split(":", 1)[1].strip()
            networks.append({"ssid": ssid, "bssid": bssid, "signal": signal})

    return networks


def scan_and_save(label=None, lat=None, lon=None):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    output = subprocess.check_output(
        ["netsh", "wlan", "show", "networks", "mode=bssid"],
        text=True,
        errors="ignore",
    )
    networks = parse_netsh(output)
    if not networks:
        raise RuntimeError("No WiFi networks were found in the scan.")

    row_time = datetime.datetime.utcnow().isoformat()
    fieldnames = ["time", "label", "lat", "lon", "ssid", "bssid", "signal"]

    with open(OUT_CSV, "a", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        if csv_file.tell() == 0:
            writer.writeheader()
        for network in networks:
            writer.writerow(
                {
                    "time": row_time,
                    "label": label,
                    "lat": lat,
                    "lon": lon,
                    "ssid": network["ssid"],
                    "bssid": network["bssid"],
                    "signal": network["signal"],
                }
            )

    return len(networks)


def parse_coordinates(coords_text):
    if not coords_text:
        return None, None

    parts = coords_text.split(",")
    if len(parts) != 2:
        raise ValueError("Coordinates must be in the format lat,lon")

    return float(parts[0].strip()), float(parts[1].strip())


if __name__ == "__main__":
    print("WiFi Collector")
    location_label = input("Location label (e.g. Library Entrance): ").strip() or None
    coords_input = input("Coordinates (lat,lon) or leave blank: ").strip()
    latitude = longitude = None
    if coords_input:
        try:
            latitude, longitude = parse_coordinates(coords_input)
        except ValueError as exc:
            print(f"Invalid coordinates: {exc}")
            raise SystemExit(1)

    try:
        count = scan_and_save(location_label, latitude, longitude)
        print(f"Saved {count} WiFi scan rows to {OUT_CSV}")
    except subprocess.CalledProcessError as exc:
        print("Failed to run netsh. Make sure this is a Windows machine with WLAN support.")
        print(exc)
        raise SystemExit(1)
    except Exception as exc:
        print(f"Error saving WiFi scan: {exc}")
        raise SystemExit(1)
