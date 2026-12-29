"""Ablation variants A4-A6 on the players of the test run (Table VI)."""
from _cli import stage

from src.ablation import main

if __name__ == "__main__":
    stage(main, "ablation", __doc__)
