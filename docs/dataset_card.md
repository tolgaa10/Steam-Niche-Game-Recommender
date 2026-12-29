# Dataset card

Numbers marked with a table number are those of the report; all others come from `runs/2612281537-dataset-stats` or `test_items.parquet` in `runs/2612201900-test-all`.

## Source

| | |
|---|---|
| Name | Game Recommendations on Steam |
| Author, place | Anton Kozyriev, Kaggle: https://www.kaggle.com/datasets/antonkozyriev/game-recommendations-on-steam |
| Licence | CC0: Public Domain (checked on 28 Dec 2026) |
| Version | Version 28 shown on 28 Dec 2026; the version number at download time was not recorded. Files identified by size and SHA-256 in `data/README.md` |
| Personal data | User ids are anonymised by the author of the dataset; no names. The demo uses pseudonyms (P01–P50) |

## Content (Table II)

| | |
|---|---|
| Reviews / players / games reviewed | 41,154,794 / 13,781,059 / 37,610 |
| Catalog (`games.csv`) | 50,872 games; 1,244 without tags; no missing release date |
| Period | 15 Oct 2010 – 31 Dec 2022 |
| Recommended reviews | 85.8% |
| Fields used | user id, game id, review date, recommended, hours played; release date and tags of the game |
| Fields left out | price, platform, description, helpfulness votes; total review count and positive ratio of the catalog, because they include the test period |

## Cleaning

1. Missing or invalid review dates: 0. Missing hours: 0.
2. The same player and game twice: the latest review is kept (21 pairs) → 41,154,773 reviews.
3. Reviews with zero hours (176,329; 0.4%) are kept as seen games but are not positive.

## Labels

A review is **positive** when it recommends the game and the player has played at least h = 2 hours. Share of positives for h = 0 / 2 / 5: 85.8% / 80.0% / 73.0%.

## Split (one global time cut-off)

| Part | From | To | Reviews |
|---|---|---|---|
| Training | 15 Oct 2010 | 29 Jun 2022 | 35,920,010 |
| Validation | 30 Jun 2022 | 29 Sep 2022 | 2,183,120 |
| Test | 30 Sep 2022 | 31 Dec 2022 | 3,051,643 |

Tuning: definitions and models from the training part, scored on the validation window. Test: definitions and models from training + validation, scored once on the test window.

## Groups and labels of games (Tables II and III)

| Term | Rule | Test phase | Validation phase |
|---|---|---|---|
| Eligible player | ≥ 10 history reviews and ≥ 1 positive in the window | 221,221 | 161,876 |
| Exploratory player | ≥ 20 games; active in ≥ 6 of the last 12 months; tag entropy in the top 25% (cut-off 0.587); niche share in the top 25% (cut-off 0.025) | 11,802 | 9,652 |
| Mainstream player | eligible, not exploratory, niche share ≤ median (0) | 162,124 | 116,784 |
| Head game | 20% most reviewed games | 7,221 (96.2% of the reviews) | 6,934 |
| Niche game | not head, ≥ 5 reviews, ≥ 70% positive reviews | 17,838 (5 to 269 reviews) | 16,950 |
| Cold-new game | released in the window, ≥ 3 tags | 1,782 (1,641 without any earlier review) | 1,649 (1,516) |
| Warm-new game | released in the 90 days before the window, ≥ 3 tags | 1,615 | 1,595 |
| EASE set | ≥ 20 reviews | 23,491 | 22,465 |

Ten games share the 269 reviews of the last head game in the test phase: one is head, eight are niche, one is neither. The rule has no second sort key; the order comes from the pandas
default sort (details: `comparison.md` in the `*-reproduce` runs).

Test positives of all players: 2,400,249, of which 57,345 on niche games, 214,333 on new games, 393,079 (16.4%) on games without a review before the test window.

## Candidate games (`candidate_rule: reviewed_or_new`)

A game is a candidate when it has at least one history review or is new with at least three tags (37,950 games in the test phase); the games that the player has reviewed are removed. There is no item
sampling. Items that are neither reviewed nor new (mostly downloadable content, soundtracks, demos) are not candidates. 55,026 test positives of the eligible players lie outside the candidates and stay in the denominators of
NDCG and Recall.

## Known biases and missing data

- **Reviews only.** Playing without writing a review is not observed. Assumption of the report (Section III-H): a game that a player has not reviewed is unknown, not disliked.
- **Popularity.** The top 20% of the games hold 96.2% of the reviews; players find games largely through the store, which favours popular games.
- **Activity.** Players with ten or more reviews are not typical Steam users. 73.3% of the eligible players have no niche positive.
- **One test window.** The three test months are at the end of 2022 and include the holiday season.
- **New games.** 174 games released in the test window have fewer than three tags and are left out. Lists may hold games released during the window: the release calendar is assumed to be known.
