"""Shared command line of the stage scripts (python scripts/run_<stage>.py, from the folder code/)."""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.stdout.reconfigure(encoding="utf-8")

from src.common import Run, load_config, new_run_dir  # noqa: E402


def add_paths(ap):
    ap.add_argument("--data", help="folder of the Kaggle files (default: paths.data of default.yaml)")
    ap.add_argument("--cache", help="cache folder (default: paths.cache of default.yaml)")


def config(a):
    cfg = load_config()
    for k in ("data", "cache"):
        if getattr(a, k):
            cfg["paths"][k] = str(Path(getattr(a, k)).resolve())
    return cfg


def stage(main, slug, doc):
    ap = argparse.ArgumentParser(description=doc, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--smoke", action="store_true", help="about 2%% of the players, to test the code")
    ap.add_argument("--resume", metavar="FOLDER", help="continue an interrupted run folder")
    ap.add_argument("--source", action="append", default=[], metavar="STAGE=FOLDER",
                    help="read an earlier stage from another run folder (stages: see `sources` in default.yaml)")
    add_paths(ap)
    a = ap.parse_args()
    cfg = config(a)
    for s in a.source:
        k, _, v = s.partition("=")
        if k not in cfg["sources"]:
            ap.error(f"unknown stage {k}")
        cfg["sources"][k] = str(Path(v).resolve())
    main(cfg, Run(cfg, a.resume or new_run_dir(cfg, ("smoke-" if a.smoke else "") + slug), a.smoke))
