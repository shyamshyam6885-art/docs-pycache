from pathlib import Path
import pandas as pd

DATA_CSV = Path(__file__).resolve().parent / "data" / "wifi_points.csv"
OUTPUT_PATH = Path(__file__).resolve().parent / "llm_prompt.txt"


def make_prompt(csv_path=DATA_CSV):
    if not csv_path.exists():
        raise FileNotFoundError(f"Expected scan data file not found: {csv_path}")

    df = pd.read_csv(csv_path)
    if df.empty:
        raise ValueError(f"No scan data found in {csv_path}")

    df["rssi"] = df["signal"].astype(str).str.rstrip("%").astype(float)
    summary = df["signal"].value_counts(dropna=True).to_dict()
    weak_points = df[df["rssi"] < 40].head(5)
    example_weak = weak_points[["lat", "lon", "signal", "label"]].to_dict(orient="records")

    prompt = (
        "We have WiFi scans with fields: time, label, lat, lon, ssid, bssid, signal.\n"
        f"Summary counts: {summary}\n"
        f"Example weak points: {example_weak}\n"
        "Suggest 3 router placement strategies to maximize campus coverage, taking into account obstacles, antenna height, user density, and low-cost improvements first."
    )
    return prompt


def save_prompt(prompt: str, path: Path = OUTPUT_PATH):
    path.write_text(prompt, encoding="utf-8")
    return path


if __name__ == "__main__":
    prompt_text = make_prompt()
    save_prompt(prompt_text)
    print(prompt_text)
    print(f"\nSaved prompt to {OUTPUT_PATH}")
    print("\nCopy this prompt into your LLM provider of choice for router placement recommendations.")
