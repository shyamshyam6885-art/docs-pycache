from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans

DATA_CSV = Path(__file__).resolve().parent.parent / "data" / "wifi_points.csv"


def idw_predict(lat, lon, pts, power=2.0, eps=1e-6):
    d2 = (pts[:, 0] - lat) ** 2 + (pts[:, 1] - lon) ** 2
    w = 1.0 / (d2 + eps) ** (power / 2)
    return np.sum(w * pts[:, 2]) / np.sum(w)


def main():
    df = pd.read_csv(DATA_CSV)
    df = df.dropna(subset=["lat", "lon", "signal"])
    if df.empty:
        raise ValueError(f"No valid scan records found in {DATA_CSV}")

    df["rssi"] = df["signal"].str.rstrip("%").astype(float)
    lat_min, lat_max = df.lat.min(), df.lat.max()
    lon_min, lon_max = df.lon.min(), df.lon.max()
    grid_lat = np.linspace(lat_min, lat_max, 40)
    grid_lon = np.linspace(lon_min, lon_max, 40)

    pts = df[["lat", "lon", "rssi"]].to_numpy()
    best = []
    for la in grid_lat:
        for lo in grid_lon:
            pred = idw_predict(la, lo, pts)
            best.append((pred, la, lo))

    best.sort(reverse=True)
    top = best[:5]

    print("Top candidate positions (predicted RSSI, lat, lon):")
    for pred, la, lo in top:
        print(f"{pred:.2f}, {la:.6f}, {lo:.6f}")

    low = df[df.rssi < df.rssi.quantile(0.3)][["lat", "lon"]]
    if len(low) >= 3:
        k = min(3, len(low))
        km = KMeans(n_clusters=k, random_state=0).fit(low)
        centers = km.cluster_centers_
        print("\nWeak-signal cluster centers (lat, lon):")
        for c in centers:
            print(f"{c[0]:.6f}, {c[1]:.6f}")


if __name__ == "__main__":
    main()
