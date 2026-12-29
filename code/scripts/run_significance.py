"""Paired tests from the saved per-player metrics; no dataset needed (Table VII)."""
from _cli import stage

from src.significance import main

if __name__ == "__main__":
    stage(main, "significance", __doc__)
