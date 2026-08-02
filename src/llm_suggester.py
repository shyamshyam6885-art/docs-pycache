from pathlib import Path
import pandas as pd

DATA_CSV = Path(__file__).resolve().parent.parent / "data" / "wifi_points.csv"


def make_prompt(csv_path=DATA_CSV):
    df = pd.read_csv(csv_path)
    summary = df.signal.value_counts(dropna=True).to_dict()
    weak = df[df.signal.str.rstrip("%").astype(float) < 40]
    example_weak = weak.head(5)[["lat", "lon", "signal", "label"]].to_dict(orient="records")
    prompt = f"""
We have WiFi scans (fields: time,label,lat,lon,ssid,bssid,signal).
Summary counts: {summary}
Example weak points: {example_weak}
Suggest 3 router placement strategies to maximize campus coverage, considering obstacles, antenna height, and user density. Prioritize low-cost fixes first.
"""
    return prompt


if __name__ == "__main__":
    print(make_prompt())
    print("\nCopy this prompt into your LLM provider of choice for router placement recommendations.")
