# Recommending Niche and Newly Released Games to Exploratory Players on Steam

On Steam, the 20% most popular games receive 96.2% of the reviews. Recommenders that learn from reviews therefore keep showing the same popular games, and they cannot suggest a game nobody has reviewed yet.

This project builds and tests a recommender that gives **exploratory players** more niche and new games, and leaves the lists of mainstream players unchanged.

![Demo](docs/images/demo.png)

## How it works

1. **EASE** (collaborative filtering) ranks the games with at least 20 reviews.
2. **Popularity push:** popular games lose points, so lesser-known games move up.
3. **Content slots:** some places in the list go to **Tag-CBF**, which compares game tags and also reaches new games without reviews.
4. **F sets the strength for each player.** F is the share of eligible players with a lower share of niche games among the games they liked. For a player who never liked a niche game, F is 0 and the list is exactly the EASE list.

![System](docs/images/system.png)

## Results

Test period 30 Sep – 31 Dec 2022, exploratory players, top 10, mean over five player samples, values ×100:

| Model | NDCG | Niche recall | New-game recall | Recall, new games without reviews |
|---|---|---|---|---|
| EASE | 3.00 | 0.63 | 0.12 | 0.00 |
| **Proposed system** | **2.91** | **1.31** | **0.74** | **0.71** |

- Niche recall doubles and new-game recall rises more than five-fold, for 3% of NDCG.
- The accuracy for mainstream players stays at 4.21, because their lists do not change.
- Absolute recall is low, and the gains come from 36 to 51 players whose lists differ in a hit.
- A simple baseline of recently popular games finds slightly more new games (0.83), but none without reviews.

All models, significance tests, the ablation and the limitations are in the [report](report/report.pdf).

## Reproduce the results

Needs Python 3.14. The dataset is **not** needed: the saved runs are in `runs/`.

```
cd code
python -m venv .venv
.venv\Scripts\activate          # Linux / macOS: source .venv/bin/activate
pip install -r requirements.txt
python scripts/run_all.py
```

This computes the tables and figures of the report again in about 30 seconds and compares 372 values with the references. To run everything from the raw data (about 1.5 hours), see [code/README.md](code/README.md) and [data/README.md](data/README.md).

## Demo

Download `demo/demo.html` (40 MB) and open it in a browser; GitHub does not display it as a page. Enter games you like and compare the lists of EASE, Tag-CBF and the proposed system, or look at 50 test players. Game pictures load from Steam and need an internet connection.

## Folders

| Folder | Content |
|---|---|
| `code/` | source code, settings, scripts and tests |
| `data/` | download script and description of the dataset |
| `runs/` | saved results that the report is computed from |
| `demo/`, `report/` | interactive demo, report |
| `docs/` | description of the dataset and of the metrics |

## Data

[Game Recommendations on Steam](https://www.kaggle.com/datasets/antonkozyriev/game-recommendations-on-steam) by Anton Kozyriev (CC0): 41 million reviews by 13.8 million players. The files are not in this repository because of their size (2.2 GB).

## Authors

Tolga Özcan, Efe Ağzıgüzel, Murat Çevlik. Term project of the Recommender Systems course.
