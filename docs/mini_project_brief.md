# Campus WiFi Strength Mapping Mini-Project Brief

## Project Name
Campus WiFi Strength Mapping

## Objective
Build an integrated mini-project that combines Physics, Engineering, Programming, and IT Workshop skills to map WiFi signal strength across a campus. Use Python for data capture, simple GUI interaction, signal visualization, and AI/LLM-assisted router placement recommendations.

## Learning Themes
- Physics: WiFi signal propagation, signal strength gradients, and analogies to sound waves.
- Engineering: optimal router placement, coverage planning, and low-cost campus networking.
- Programming: Python scripting, `os` module usage, CSV handling, GUI creation, and heatmap visualization.
- IT Workshop: WiFi scanning tools, data collection, mapping, and practical campus deployment.

## Components
- `collector.py` - Capture WiFi scan data using `netsh` and save to CSV.
- `gui_collector.py` - Simple Tkinter-based interface for field data collection.
- `heatmap.py` - Convert collected scan points to a Folium heatmap for coverage visualization.
- `router_optimizer.py` - Use spatial interpolation and clustering to suggest stronger coverage zones.
- `llm_suggester.py` - Build an LLM prompt from data to get AI-based placement and coverage advice.

## Outcome
- A campus coverage heatmap showing strong and weak WiFi zones.
- Data-driven suggestions for router placement and signal improvement.
- Workshop-ready documentation that links Physics principles to real-world IT planning.

## Notes
- The project is aligned with Sem-I Physics + IT Workshop outcomes.
- Use this brief as the foundational document for reports, presentations, and practical exercises.
