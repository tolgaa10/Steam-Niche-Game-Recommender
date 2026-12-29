# Dataset

**Game Recommendations on Steam**, by Anton Kozyriev, on Kaggle:
https://www.kaggle.com/datasets/antonkozyriev/game-recommendations-on-steam

| | |
|---|---|
| Licence | CC0: Public Domain (Kaggle page, checked on 28 Dec 2026) |
| Version | The page showed version 28 on 28 Dec 2026 (last updated 2 years earlier, expected update frequency: never). The version number was not written down at download time; the files below are identified by size and SHA-256. |
| Download | 7 Dec 2026 |
| Files in the archive dated | 14 Aug 2024 |

The licence allows sharing the files, but they are not included because of their size (2.2 GB).

| File | Bytes | SHA-256 | Used for |
|---|---|---|---|
| `recommendations.csv` | 2,023,223,067 | `18731b9e253b63ad8642dde48c212620621c33080d7609fa092a308caaffbb34` | reviews: user, game, date, recommended, hours |
| `games.csv` | 4,863,790 | `8886585fefd521f43a92d1018cd944a7265e82c0c509f0abb6103d38ae10072a` | release dates, titles |
| `games_metadata.json` | 17,548,605 | `35145f380dac78173aa8f5eca578db5614f28d5e869c33457b11e7f23d42e21d` | tags |
| `users.csv` | 193,068,018 | `91b7fc59f266b75fb8972eb891be32aefce20f75c379dbbb0b3022d87c2d4dfc` | not used by the code |

## Getting the files

```
python get_data.py            # download with the Kaggle API into ../dataset and check size and SHA-256
python get_data.py --check    # only check files that are already there
```

The download needs a Kaggle account and an API token; without one the script prints what to do. The files can also be downloaded by hand from
the page above and unpacked into the folder `dataset/` at the top of the repository. For another place use `--to FOLDER` here and `--data FOLDER`
with the scripts in `code/scripts/`.

`python scripts/run_all.py` (the default mode) does not need the dataset.
