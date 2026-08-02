# Campus WiFi Strength Mapping

This mini-project maps campus WiFi signal strength using Python scripts and simple GUI tools.

## Project structure

- `src/` - source code for scanning, visualization, optimization, and prompt generation
- `data/` - collected WiFi scan results and generated outputs
- `notebooks/` - analysis notebooks and demonstrations
- `docs/` - project documentation and learning materials

## Scripts

- `src/collector.py` - capture WiFi scan data from Windows `netsh` and save to `data/wifi_points.csv`
- `src/gui_collector.py` - simple Tkinter interface for field data collection
- `src/heatmap.py` - build a Folium heatmap from collected points and save `map.html`
- `src/router_optimizer.py` - analyze scan data and suggest candidate placement zones
- `src/llm_suggester.py` - generate an AI prompt for router placement advice

## Setup

1. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
2. Run the GUI collector:
   ```powershell
   python src/gui_collector.py
   ```
3. Generate the coverage heatmap:
   ```powershell
   python src/heatmap.py
   ```
4. Examine router coverage suggestions:
   ```powershell
   python src/router_optimizer.py
   ```
5. Create an AI prompt for placement advice:
   ```powershell
   python src/llm_suggester.py
   ```

## Package-style usage

If you prefer package-style execution, run any module through the package namespace:

```powershell
python -m src.gui_collector
python -m src.heatmap
python -m src.router_optimizer
python -m src.llm_suggester
```

## Import-based usage

You can also import helpers from `src` in a Python script or notebook:

```python
from src import scan_and_save, generate_heatmap, optimize_router, make_prompt

# collect a scan with metadata
scan_and_save("Library Entrance", 12.9716, 77.5946)

# generate heatmap from data/wifi_points.csv
generate_heatmap()

# print router placement recommendations
optimize_router()

# build an LLM prompt
print(make_prompt())
```

## Notes

- The collector relies on Windows `netsh wlan show networks mode=bssid`.
- Collected scan data is stored in `data/wifi_points.csv`.
- Use `notebooks/` for additional analysis, demos, or classroom reports.
