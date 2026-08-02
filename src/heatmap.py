from pathlib import Path
import pandas as pd
import folium
from folium.plugins import HeatMap

DATA_CSV = Path(__file__).resolve().parent.parent / "data" / "wifi_points.csv"
OUTPUT_HTML = Path(__file__).resolve().parent.parent / "map.html"


def to_num(s):
    if pd.isna(s):
        return None
    s = str(s).strip().rstrip("%")
    try:
        return float(s)
    except ValueError:
        return None


def main():
    df = pd.read_csv(DATA_CSV)
    df["rssi_pct"] = df["signal"].apply(to_num)
    df = df.dropna(subset=["lat", "lon", "rssi_pct"])

    if df.empty:
        raise ValueError(f"No valid scan records found in {DATA_CSV}")

    heat_data = [[row.lat, row.lon, row.rssi_pct] for row in df.itertuples()]
    m = folium.Map(location=[df.lat.mean(), df.lon.mean()], zoom_start=16)
    HeatMap(heat_data, min_opacity=0.3, radius=25, blur=20).add_to(m)
    m.save(OUTPUT_HTML)
    print(f"Saved heatmap to {OUTPUT_HTML}")


if __name__ == "__main__":
    main()
