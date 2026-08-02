from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans

DATA_CSV = Path(__file__).resolve().parent / "data" / "wifi_points.csv"
OUTPUT_PATH = Path(__file__).resolve().parent / "router_suggestions.txt"


def idw_predict(lat, lon, pts, power=2.0, eps=1e-6):
    d2 = (pts[:, 0] - lat) ** 2 + (pts[:, 1] - lon) ** 2
    w = 1.0 / (d2 + eps) ** (power / 2)
    return np.sum(w * pts[:, 2]) / np.sum(w)


def main():
    if not DATA_CSV.exists():
        raise FileNotFoundError(f"Expected scan data file not found: {DATA_CSV}")

    df = pd.read_csv(DATA_CSV)
    df = df.dropna(subset=["lat", "lon", "signal"])
    if df.empty:
        raise ValueError(f"No valid scan records found in {DATA_CSV}")

    df["rssi"] = df["signal"].astype(str).str.rstrip("%").astype(float)
    lat_min, lat_max = df["lat"].min(), df["lat"].max()
    lon_min, lon_max = df["lon"].min(), df["lon"].max()
    grid_lat = np.linspace(lat_min, lat_max, 40)
    grid_lon = np.linspace(lon_min, lon_max, 40)

    pts = df[["lat", "lon", "rssi"]].to_numpy()
    best_positions = []
    for la in grid_lat:
        for lo in grid_lon:
            pred = idw_predict(la, lo, pts)
            best_positions.append((pred, la, lo))

    best_positions.sort(reverse=True)
    top = best_positions[:5]

    print("Top candidate positions (predicted RSSI, lat, lon):")
    for pred, la, lo in top:
        print(f"{pred:.2f}, {la:.6f}, {lo:.6f}")

    low_signal = df[df["rssi"] < df["rssi"].quantile(0.3)][["lat", "lon"]]
    weak_centers = []
    if len(low_signal) >= 3:
        k = min(3, len(low_signal))
        km = KMeans(n_clusters=k, random_state=0).fit(low_signal)
        centers = km.cluster_centers_
        weak_centers = [(float(center[0]), float(center[1])) for center in centers]

    lines = ["Top candidate positions (predicted RSSI, lat, lon):"]
    for pred, la, lo in top:
        lines.append(f"{pred:.2f}, {la:.6f}, {lo:.6f}")

    if weak_centers:
        lines.append("\nWeak-signal cluster centers (lat, lon):")
        for center in weak_centers:
            lines.append(f"{center[0]:.6f}, {center[1]:.6f}")

    OUTPUT_PATH.write_text("\n".join(lines), encoding="utf-8")
    print(f"Saved router suggestions to {OUTPUT_PATH}")
    return lines


if __name__ == "__main__":
    main()
