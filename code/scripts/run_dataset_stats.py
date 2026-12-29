"""Numbers of Table II from the dataset."""
from _cli import stage

from src.dataset_stats import main

if __name__ == "__main__":
    stage(main, "dataset-stats", __doc__)
