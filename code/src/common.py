"""Configuration, run folders, logging, time and memory, Markdown tables.

All settings come from code/configs/*.yaml (load_config). A run folder is runs/<YYMMDDHHMM>-<slug>/ with config.yaml,
log.txt, steps.json (seconds and peak memory of every step) and the results of the stage.
"""
import json
import platform
import sys
import threading
import time
from contextlib import contextmanager
from pathlib import Path

import numpy as np
import pandas as pd
import psutil
import yaml

CODE_DIR = Path(__file__).resolve().parents[1]
PACKAGE = CODE_DIR.parent  # repository root
CONFIGS = CODE_DIR / "configs"
GROUPS = [("explorer", "Explorers"), ("mainstream", "Mainstream")]


# ----------------------------------------------------------------------------------------------
# configuration and paths
# ----------------------------------------------------------------------------------------------
def read_yaml(name):
    return yaml.safe_load((CONFIGS / name).read_text(encoding="utf-8"))


def load_config():
    """default.yaml with the settings of sensitivity.yaml under the key `sensitivity`."""
    cfg = read_yaml("default.yaml")
    cfg["sensitivity"] = read_yaml("sensitivity.yaml")
    return cfg


def resolve(cfg, key):
    return (PACKAGE / cfg["paths"][key]).resolve()


def source_dir(cfg, key):
    """Run folder of a finished stage (cfg.sources: a folder name in runs/ or an absolute path)."""
    d = resolve(cfg, "runs") / cfg["sources"][key]
    if not d.exists():
        sys.exit(f"missing run folder for '{key}': {d}")
    return d


def cache_dir(cfg, smoke):
    """Cleaned reviews and the game catalog."""
    d = resolve(cfg, "cache") / ("smoke" if smoke else "full")
    d.mkdir(parents=True, exist_ok=True)
    return d


def rule_cache_dir(cfg):
    return resolve(cfg, "cache") / cfg["candidate_rule"]


def phase_cache_dir(cfg, smoke):
    """Phase tables and CF matrices of the active candidate rule."""
    d = rule_cache_dir(cfg) / ("smoke" if smoke else "full")
    d.mkdir(parents=True, exist_ok=True)
    return d


def grid(cfg, model, smoke):
    return list(cfg["smoke"]["grids"][model]) if smoke else list(cfg["grids"][model]["values"])


# ----------------------------------------------------------------------------------------------
# run folders
# ----------------------------------------------------------------------------------------------
class MemSampler:
    """Samples the resident memory of this process in a background thread to get a step's peak."""

    def __init__(self, interval=0.25):
        self.proc = psutil.Process()
        self.interval = interval
        self.peak = 0
        self._stop = threading.Event()
        self._t = None

    def __enter__(self):
        self.peak = self.proc.memory_info().rss
        self._t = threading.Thread(target=self._run, daemon=True)
        self._t.start()
        return self

    def _run(self):
        while not self._stop.is_set():
            self.peak = max(self.peak, self.proc.memory_info().rss)
            time.sleep(self.interval)

    def __exit__(self, *a):
        self._stop.set()
        self._t.join()
        self.peak = max(self.peak, self.proc.memory_info().rss)


def new_run_dir(cfg, slug):
    """runs/<YYMMDDHHMM>-<slug>; a counter is added when the folder exists already."""
    base = resolve(cfg, "runs") / f"{time.strftime('%y%m%d%H%M')}-{slug}"
    d, i = base, 2
    while d.exists():
        d, i = base.with_name(f"{base.name}-{i}"), i + 1
    return d


class Run:
    """A run folder with config copy, log and step timings; an existing folder is continued."""

    def __init__(self, cfg, directory, smoke=False):
        self.cfg, self.smoke, self.dir = cfg, smoke, Path(directory).resolve()
        self.dir.mkdir(parents=True, exist_ok=True)
        cpath = self.dir / "config.yaml"
        if not cpath.exists():
            cpath.write_text(yaml.safe_dump(cfg, sort_keys=False, allow_unicode=True), encoding="utf-8")
        self.t0 = time.time()
        self._log = open(self.dir / "log.txt", "a", encoding="utf-8")
        spath = self.dir / "steps.json"
        self.steps = json.loads(spath.read_text()) if spath.exists() else []
        self.log(f"run folder: {self.dir.name}  (smoke={smoke})")

    def log(self, msg):
        line = f"[{time.strftime('%H:%M:%S')} {time.time() - self.t0:8.1f}s {mem_gb():5.2f}GB] {msg}"
        print(line, flush=True)
        self._log.write(line + "\n")
        self._log.flush()

    def close(self):
        self._log.close()

    @contextmanager
    def step(self, name):
        t = time.time()
        self.log(f"--> {name}")
        with MemSampler() as ms:
            yield
        rec = {"step": name, "seconds": round(time.time() - t, 1), "peak_rss_gb": round(ms.peak / 2**30, 2)}
        self.steps.append(rec)
        (self.dir / "steps.json").write_text(json.dumps(self.steps, indent=2), encoding="utf-8")
        self.log(f"<-- {name}: {rec['seconds']}s, peak {rec['peak_rss_gb']} GB")


def mem_gb():
    return psutil.Process().memory_info().rss / 2**30


def log_memory(log, expected_gb):
    a = psutil.virtual_memory().available / 2**30
    log(f"memory: available {a:.1f} GB; expected peak of the full stage about {expected_gb} GB"
        + ("  (WARNING: the peak is close to the free memory; the run may page)" if a < expected_gb + 0.5 else ""))


def finish_checks(run, checks):
    """Writes checks.json; stops when a check is False (numbers and texts are for information)."""
    (run.dir / "checks.json").write_text(json.dumps(checks, indent=2, ensure_ascii=False), encoding="utf-8")
    bad = [k for k, v in checks.items() if v is False]
    for k, v in checks.items():
        run.log(f"  check {k}: {v}")
    if bad:
        run.log(f"CHECKS FAILED: {bad}")
        sys.exit(1)
    run.log(f"checks: {len(checks)} run, 0 failed")


def environment():
    """Operating system, processor, memory, Python and package versions."""
    import importlib
    try:
        import winreg
        k = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0")
        cpu = winreg.QueryValueEx(k, "ProcessorNameString")[0].strip()
    except Exception:
        cpu = platform.processor()
    return {"os": platform.platform(), "cpu": cpu, "cores_physical": psutil.cpu_count(logical=False),
            "cores_logical": psutil.cpu_count(), "ram_gb": round(psutil.virtual_memory().total / 2**30, 1),
            "python": sys.version.split()[0],
            "packages": {p: importlib.import_module(m).__version__ for p, m in
                         (("pandas", "pandas"), ("numpy", "numpy"), ("scipy", "scipy"), ("scikit-learn", "sklearn"),
                          ("pyarrow", "pyarrow"), ("matplotlib", "matplotlib"), ("psutil", "psutil"), ("PyYAML", "yaml"))}}


# ----------------------------------------------------------------------------------------------
# text tables
# ----------------------------------------------------------------------------------------------
def fmt(m, s, nd=4):
    if pd.isna(m):
        return "–"
    return f"{m:.{nd}f} ± {s:.{nd}f}"


def md_table(df):
    cols = list(df.columns)
    out = ["| " + " | ".join(str(c) for c in cols) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        out.append("| " + " | ".join(str(v) for v in r.values) + " |")
    return "\n".join(out) + "\n"


def sig3(x):
    """Three significant digits."""
    if pd.isna(x):
        return "–"
    if x == 0:
        return "0"
    x = float(x)
    d = max(0, 2 - int(np.floor(np.log10(abs(x)))))
    r = round(x, d)
    if r != 0 and abs(r) >= 10 ** (3 - d):  # rounding added a digit (e.g. 0.09996 -> 0.1000)
        d = max(0, d - 1)
    return f"{x:.{d}f}"
