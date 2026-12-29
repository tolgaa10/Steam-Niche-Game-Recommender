"""Validation phase: 50 trials x 5 seeds (Table IV)."""
from _cli import stage

from src.tune import main

if __name__ == "__main__":
    stage(main, "tune-5seeds", __doc__)
