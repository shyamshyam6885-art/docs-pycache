from pathlib import Path
import pandas as pd
import folium
from folium.plugins import HeatMap, Fullscreen

DATA_CSV = Path(__file__).resolve().parent / "data" / "wifi_points.csv"
OUTPUT_HTML = Path(__file__).resolve().parent / "map.html"


def to_num(value):
    if pd.isna(value):
        return None
    text = str(value).strip().rstrip("%")
    try:
        return float(text)
    except ValueError:
        return None


def main():
    if not DATA_CSV.exists():
        raise FileNotFoundError(f"Expected scan data file not found: {DATA_CSV}")

    df = pd.read_csv(DATA_CSV)
    df["rssi_pct"] = df["signal"].apply(to_num)
    df = df.dropna(subset=["lat", "lon", "rssi_pct"])

    if df.empty:
        raise ValueError(f"No valid WiFi scan points found in {DATA_CSV}")

    heat_data = [[row.lat, row.lon, row.rssi_pct] for row in df.itertuples()]
    center = [df["lat"].mean(), df["lon"].mean()]

    m = folium.Map(location=center, zoom_start=16, control_scale=True)
    HeatMap(heat_data, min_opacity=0.3, radius=25, blur=20).add_to(m)
    Fullscreen(position="topright").add_to(m)

    for row in df.itertuples():
        popup_text = (
            f"{row.label or 'Scan point'}<br>"
            f"SSID: {row.ssid or 'N/A'}<br>"
            f"Signal: {row.signal}"
        )
        folium.CircleMarker(
            location=[row.lat, row.lon],
            radius=5,
            color="blue",
            fill=True,
            fill_opacity=0.7,
            popup=folium.Popup(popup_text, parse_html=True),
        ).add_to(m)

    m.save(OUTPUT_HTML)
    print(f"Saved heatmap to {OUTPUT_HTML}")


if __name__ == "__main__":
    main()
