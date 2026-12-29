"""Test phase: every model once with the selected settings (Table V, Fig. 2, RQ1)."""
from _cli import stage

from src.test_run import main

if __name__ == "__main__":
    stage(main, "test-all", __doc__)
