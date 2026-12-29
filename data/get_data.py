"""Downloads the Kaggle dataset and checks size and SHA-256 of the files.

    python get_data.py [--check] [--to FOLDER]     (default folder: dataset/ in the repository)
"""
import argparse
import hashlib
import os
import sys
from pathlib import Path

DATASET = "antonkozyriev/game-recommendations-on-steam"
FILES = {
    "recommendations.csv": (2023223067, "18731b9e253b63ad8642dde48c212620621c33080d7609fa092a308caaffbb34"),
    "games.csv": (4863790, "8886585fefd521f43a92d1018cd944a7265e82c0c509f0abb6103d38ae10072a"),
    "games_metadata.json": (17548605, "35145f380dac78173aa8f5eca578db5614f28d5e869c33457b11e7f23d42e21d"),
    "users.csv": (193068018, "91b7fc59f266b75fb8972eb891be32aefce20f75c379dbbb0b3022d87c2d4dfc")}
NOT_NEEDED = {"users.csv"}
HELP = f"""No Kaggle API credentials were found. Either
  1. sign in at https://www.kaggle.com, open Settings > API, create a token and store it as described there
     (file kaggle.json in {Path.home() / '.kaggle'}, or the environment variables KAGGLE_USERNAME and KAGGLE_KEY),
     then run this script again; or
  2. download the files by hand from https://www.kaggle.com/datasets/{DATASET},
     unpack them into the folder below and run: python get_data.py --check"""


def check(folder):
    ok = True
    for name, (size, sha) in FILES.items():
        p = folder / name
        if not p.exists():
            print(f"{name}: missing" + (" (not needed by the code)" if name in NOT_NEEDED else ""))
            ok &= name in NOT_NEEDED
            continue
        h = hashlib.sha256()
        with open(p, "rb") as f:
            while block := f.read(1 << 24):
                h.update(block)
        same = p.stat().st_size == size and h.hexdigest() == sha
        print(f"{name}: {'OK' if same else 'DIFFERENT from the file used in the report'}")
        ok &= same
    return ok


def has_credentials():
    home = Path(os.environ.get("KAGGLE_CONFIG_DIR", Path.home() / ".kaggle"))
    return (bool(os.environ.get("KAGGLE_API_TOKEN")) or bool(os.environ.get("KAGGLE_USERNAME") and os.environ.get("KAGGLE_KEY"))
            or any((home / n).exists() for n in ("kaggle.json", "access_token")))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="check only, no download")
    ap.add_argument("--to", type=Path, default=Path(__file__).resolve().parents[1] / "dataset")
    a = ap.parse_args()
    if not a.check and not all((a.to / n).exists() for n in FILES if n not in NOT_NEEDED):
        if not has_credentials():
            sys.exit(f"{HELP}\n\nFolder: {a.to}")
        from kaggle.api.kaggle_api_extended import KaggleApi
        api = KaggleApi()
        api.authenticate()
        a.to.mkdir(parents=True, exist_ok=True)
        print(f"downloading {DATASET} to {a.to} (about 2.2 GB unpacked)")
        api.dataset_download_files(DATASET, path=str(a.to), unzip=True, quiet=False)
    print(f"checking {a.to}")
    sys.exit(0 if check(a.to) else 1)


if __name__ == "__main__":
    main()
