import runpy
import sys

ENTRYPOINTS = {
    "collector": "Capture a WiFi scan from the command line.",
    "gui_collector": "Launch the Tkinter field data collector UI.",
    "heatmap": "Generate a Folium heatmap from collected scan data.",
    "router_optimizer": "Analyze coverage and suggest router placement.",
    "llm_suggester": "Build a prompt for AI-based placement recommendations.",
}


def show_help():
    print("Usage: python -m src <module>\n")
    print("Available modules:")
    for name, desc in ENTRYPOINTS.items():
        print(f"  {name:<15} {desc}")
    print("\nExample:\n  python -m src gui_collector")


def main():
    if len(sys.argv) != 2:
        show_help()
        return

    module = sys.argv[1]
    if module not in ENTRYPOINTS:
        print(f"Unknown module: {module}\n")
        show_help()
        sys.exit(1)

    runpy.run_module(f"src.{module}", run_name="__main__", alter_sys=True)


if __name__ == "__main__":
    main()
