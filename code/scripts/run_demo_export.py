"""Data of the demo page from the saved lists (demo_data_v2.json)."""
from _cli import stage

from src.demo_export import main

if __name__ == "__main__":
    stage(main, "demo-export", __doc__)
