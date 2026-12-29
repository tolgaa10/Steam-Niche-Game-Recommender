"""Twelve threshold settings (Section V-D)."""
from _cli import stage

from src.sensitivity import main

if __name__ == "__main__":
    stage(main, "sensitivity", __doc__)
