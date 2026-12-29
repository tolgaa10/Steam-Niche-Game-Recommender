# Sensitivity to the thresholds (test phase, K = 10)

One threshold changes at a time; the others keep their main value. Mean ± std over seeds 0–4 with the seed layout of the test phase (explorers with replacement, as many mainstream players without). Full = S-Hybrid-P + RR-P (ρmax = 0.2, λmax = 0.5), EASE reg. = 50; the settings were not tuned again. For h the training matrix, EASE, the tag profiles and the test positives change too; for the other thresholds the models are the same.

## Groups and RQ1 shares (share of niche / new games among a player's test positives)

| Threshold | Value | Explorers | Mainstream | Explorers niche share | Explorers new share | Mainstream niche share | Mainstream new share | Ratio niche | Ratio new |
|---|---|---|---|---|---|---|---|---|---|
| Main values | – | 11,802 | 162,124 | 0.106 ± 0.002 | 0.214 ± 0.001 | 0.027 ± 0.001 | 0.108 ± 0.002 | 3.91 | 1.99 |
| Play time h (hours) | 0 (main 2) | 9,957 | 155,394 | 0.134 ± 0.002 | 0.251 ± 0.006 | 0.029 ± 0.001 | 0.118 ± 0.003 | 4.59 | 2.13 |
| Play time h (hours) | 5 (main 2) | 21,289 | 153,441 | 0.059 ± 0.001 | 0.148 ± 0.002 | 0.024 ± 0.001 | 0.098 ± 0.001 | 2.51 | 1.51 |
| Explorer: distinct games | 10 (main 20) | 12,135 | 162,124 | 0.106 ± 0.003 | 0.215 ± 0.004 | 0.027 ± 0.001 | 0.110 ± 0.003 | 3.97 | 1.94 |
| Explorer: distinct games | 30 (main 20) | 10,370 | 162,124 | 0.109 ± 0.001 | 0.212 ± 0.006 | 0.027 ± 0.001 | 0.106 ± 0.003 | 4.10 | 1.99 |
| Explorer: active months | 4 (main 6) | 17,141 | 162,124 | 0.101 ± 0.002 | 0.207 ± 0.003 | 0.026 ± 0.001 | 0.110 ± 0.002 | 3.80 | 1.89 |
| Explorer: active months | 8 (main 6) | 6,874 | 162,124 | 0.109 ± 0.002 | 0.216 ± 0.003 | 0.026 ± 0.002 | 0.111 ± 0.003 | 4.19 | 1.96 |
| Explorer: tag diversity, top % | 20 (main 25) | 10,704 | 162,124 | 0.109 ± 0.001 | 0.217 ± 0.003 | 0.027 ± 0.000 | 0.110 ± 0.005 | 4.11 | 1.97 |
| Explorer: tag diversity, top % | 33 (main 25) | 12,988 | 162,124 | 0.103 ± 0.002 | 0.209 ± 0.003 | 0.026 ± 0.001 | 0.109 ± 0.001 | 3.92 | 1.91 |
| Explorer: niche share, top % | 20 (main 25) | 7,967 | 162,124 | 0.128 ± 0.002 | 0.245 ± 0.003 | 0.028 ± 0.003 | 0.112 ± 0.004 | 4.65 | 2.18 |
| Explorer: niche share, top % | 33 (main 25) | 22,460 | 153,616 | 0.071 ± 0.001 | 0.166 ± 0.002 | 0.026 ± 0.001 | 0.110 ± 0.001 | 2.73 | 1.51 |
| Niche game: min. reviews m | 3 (main 5) | 11,707 | 162,078 | 0.106 ± 0.001 | 0.214 ± 0.004 | 0.027 ± 0.001 | 0.109 ± 0.002 | 3.89 | 1.98 |
| Niche game: min. reviews m | 10 (main 5) | 11,885 | 162,367 | 0.103 ± 0.002 | 0.214 ± 0.002 | 0.026 ± 0.002 | 0.110 ± 0.002 | 3.95 | 1.95 |

## EASE and the full system, explorers

| Threshold | Value | NDCG EASE | NDCG full | NDCG full / EASE | Niche-R EASE | Niche-R full | Niche-R raised | New-R EASE | New-R full | New-R raised |
|---|---|---|---|---|---|---|---|---|---|---|
| Main values | – | 0.0300 ± 0.0009 | 0.0291 ± 0.0007 | 0.969 | 0.00626 ± 0.00160 | 0.01305 ± 0.00173 | yes (5/5 seeds) | 0.00121 ± 0.00037 | 0.00735 ± 0.00089 | yes (5/5 seeds) |
| Play time h (hours) | 0 (main 2) | 0.0266 ± 0.0004 | 0.0261 ± 0.0007 | 0.983 | 0.00590 ± 0.00150 | 0.01250 ± 0.00173 | yes (5/5 seeds) | 0.00162 ± 0.00046 | 0.00505 ± 0.00104 | yes (5/5 seeds) |
| Play time h (hours) | 5 (main 2) | 0.0376 ± 0.0009 | 0.0372 ± 0.0010 | 0.989 | 0.00452 ± 0.00182 | 0.00969 ± 0.00148 | yes (5/5 seeds) | 0.00191 ± 0.00019 | 0.00661 ± 0.00069 | yes (5/5 seeds) |
| Explorer: distinct games | 10 (main 20) | 0.0301 ± 0.0011 | 0.0291 ± 0.0013 | 0.967 | 0.00616 ± 0.00190 | 0.01283 ± 0.00174 | yes (5/5 seeds) | 0.00139 ± 0.00053 | 0.00621 ± 0.00092 | yes (5/5 seeds) |
| Explorer: distinct games | 30 (main 20) | 0.0296 ± 0.0005 | 0.0288 ± 0.0006 | 0.974 | 0.00630 ± 0.00100 | 0.01310 ± 0.00162 | yes (5/5 seeds) | 0.00122 ± 0.00065 | 0.00610 ± 0.00223 | yes (5/5 seeds) |
| Explorer: active months | 4 (main 6) | 0.0278 ± 0.0003 | 0.0267 ± 0.0003 | 0.959 | 0.00547 ± 0.00091 | 0.01256 ± 0.00189 | yes (5/5 seeds) | 0.00147 ± 0.00034 | 0.00766 ± 0.00107 | yes (5/5 seeds) |
| Explorer: active months | 8 (main 6) | 0.0328 ± 0.0014 | 0.0319 ± 0.0015 | 0.973 | 0.00787 ± 0.00109 | 0.01466 ± 0.00163 | yes (5/5 seeds) | 0.00157 ± 0.00064 | 0.00738 ± 0.00145 | yes (5/5 seeds) |
| Explorer: tag diversity, top % | 20 (main 25) | 0.0290 ± 0.0004 | 0.0281 ± 0.0006 | 0.970 | 0.00647 ± 0.00110 | 0.01250 ± 0.00123 | yes (5/5 seeds) | 0.00104 ± 0.00037 | 0.00668 ± 0.00020 | yes (5/5 seeds) |
| Explorer: tag diversity, top % | 33 (main 25) | 0.0306 ± 0.0005 | 0.0297 ± 0.0006 | 0.970 | 0.00726 ± 0.00084 | 0.01693 ± 0.00198 | yes (5/5 seeds) | 0.00133 ± 0.00047 | 0.00759 ± 0.00108 | yes (5/5 seeds) |
| Explorer: niche share, top % | 20 (main 25) | 0.0272 ± 0.0008 | 0.0270 ± 0.0009 | 0.990 | 0.00729 ± 0.00105 | 0.01478 ± 0.00212 | yes (5/5 seeds) | 0.00167 ± 0.00050 | 0.00786 ± 0.00058 | yes (5/5 seeds) |
| Explorer: niche share, top % | 33 (main 25) | 0.0338 ± 0.0008 | 0.0334 ± 0.0009 | 0.988 | 0.00553 ± 0.00093 | 0.01117 ± 0.00134 | yes (5/5 seeds) | 0.00154 ± 0.00038 | 0.00588 ± 0.00068 | yes (5/5 seeds) |
| Niche game: min. reviews m | 3 (main 5) | 0.0297 ± 0.0008 | 0.0290 ± 0.0006 | 0.975 | 0.00640 ± 0.00116 | 0.01332 ± 0.00131 | yes (5/5 seeds) | 0.00148 ± 0.00022 | 0.00773 ± 0.00149 | yes (5/5 seeds) |
| Niche game: min. reviews m | 10 (main 5) | 0.0298 ± 0.0009 | 0.0293 ± 0.0013 | 0.982 | 0.00595 ± 0.00125 | 0.01379 ± 0.00170 | yes (5/5 seeds) | 0.00142 ± 0.00060 | 0.00749 ± 0.00085 | yes (5/5 seeds) |

## EASE and the full system, mainstream

| Threshold | Value | NDCG EASE | NDCG full | NDCG full / EASE | Niche-R EASE | Niche-R full | Niche-R raised | New-R EASE | New-R full | New-R raised |
|---|---|---|---|---|---|---|---|---|---|---|
| Main values | – | 0.0421 ± 0.0007 | 0.0421 ± 0.0007 | 1.000 | 0.00222 ± 0.00169 | 0.00222 ± 0.00169 | equal | 0.00299 ± 0.00202 | 0.00299 ± 0.00202 | equal |
| Play time h (hours) | 0 (main 2) | 0.0396 ± 0.0011 | 0.0396 ± 0.0011 | 1.000 | 0.00125 ± 0.00184 | 0.00125 ± 0.00184 | equal | 0.00307 ± 0.00116 | 0.00307 ± 0.00116 | equal |
| Play time h (hours) | 5 (main 2) | 0.0455 ± 0.0011 | 0.0455 ± 0.0011 | 1.000 | 0.00320 ± 0.00144 | 0.00320 ± 0.00144 | equal | 0.00351 ± 0.00099 | 0.00351 ± 0.00099 | equal |
| Explorer: distinct games | 10 (main 20) | 0.0423 ± 0.0009 | 0.0423 ± 0.0009 | 1.000 | 0.00105 ± 0.00099 | 0.00105 ± 0.00099 | equal | 0.00303 ± 0.00114 | 0.00303 ± 0.00114 | equal |
| Explorer: distinct games | 30 (main 20) | 0.0420 ± 0.0015 | 0.0420 ± 0.0015 | 1.000 | 0.00270 ± 0.00222 | 0.00270 ± 0.00222 | equal | 0.00396 ± 0.00169 | 0.00396 ± 0.00169 | equal |
| Explorer: active months | 4 (main 6) | 0.0419 ± 0.0010 | 0.0419 ± 0.0010 | 1.000 | 0.00190 ± 0.00122 | 0.00190 ± 0.00122 | equal | 0.00271 ± 0.00113 | 0.00271 ± 0.00113 | equal |
| Explorer: active months | 8 (main 6) | 0.0419 ± 0.0013 | 0.0419 ± 0.0013 | 1.000 | 0.00201 ± 0.00184 | 0.00201 ± 0.00184 | equal | 0.00264 ± 0.00169 | 0.00264 ± 0.00169 | equal |
| Explorer: tag diversity, top % | 20 (main 25) | 0.0410 ± 0.0022 | 0.0410 ± 0.0022 | 1.000 | 0.00217 ± 0.00218 | 0.00217 ± 0.00218 | equal | 0.00345 ± 0.00105 | 0.00345 ± 0.00105 | equal |
| Explorer: tag diversity, top % | 33 (main 25) | 0.0416 ± 0.0015 | 0.0416 ± 0.0015 | 1.000 | 0.00293 ± 0.00262 | 0.00293 ± 0.00262 | equal | 0.00281 ± 0.00139 | 0.00281 ± 0.00139 | equal |
| Explorer: niche share, top % | 20 (main 25) | 0.0422 ± 0.0020 | 0.0422 ± 0.0020 | 1.000 | 0.00338 ± 0.00365 | 0.00338 ± 0.00365 | equal | 0.00276 ± 0.00168 | 0.00276 ± 0.00168 | equal |
| Explorer: niche share, top % | 33 (main 25) | 0.0429 ± 0.0004 | 0.0429 ± 0.0004 | 1.000 | 0.00174 ± 0.00058 | 0.00174 ± 0.00058 | equal | 0.00306 ± 0.00062 | 0.00306 ± 0.00062 | equal |
| Niche game: min. reviews m | 3 (main 5) | 0.0415 ± 0.0010 | 0.0415 ± 0.0010 | 1.000 | 0.00332 ± 0.00141 | 0.00332 ± 0.00141 | equal | 0.00358 ± 0.00141 | 0.00358 ± 0.00141 | equal |
| Niche game: min. reviews m | 10 (main 5) | 0.0423 ± 0.0007 | 0.0423 ± 0.0007 | 1.000 | 0.00154 ± 0.00158 | 0.00154 ± 0.00158 | equal | 0.00347 ± 0.00184 | 0.00347 ± 0.00184 | equal |

"raised": the five-seed mean of the full system is higher than that of EASE (in brackets: number of seeds in which it is higher); equal: same value in every seed (mainstream players have F = 0 and get the EASE list).

## Derived quantities

| Threshold | Value | Eligible | Players per group and seed | Niche games | Entropy cut-off | NR_u cut-off | Explorers with F = 0 | Training positives | Test positives |
|---|---|---|---|---|---|---|---|---|---|
| Main values | main | 221,221 | 11,802 | 17,838 | 0.5865 | 0.0250 | 0 | 15,932,804 | 441,312 |
| Play time h (hours) | 0 | 232,295 | 9,957 | 17,838 | 0.5867 | 0.0500 | 0 | 17,398,521 | 494,961 |
| Play time h (hours) | 5 | 206,233 | 21,289 | 17,838 | 0.5861 | 0.0000 | 10,404 | 14,140,686 | 379,621 |
| Explorer: distinct games | 10 | 221,221 | 12,135 | 17,838 | 0.5865 | 0.0250 | 0 | 15,932,804 | 441,312 |
| Explorer: distinct games | 30 | 221,221 | 10,370 | 17,838 | 0.5865 | 0.0250 | 0 | 15,932,804 | 441,312 |
| Explorer: active months | 4 | 221,221 | 17,141 | 17,838 | 0.5865 | 0.0250 | 0 | 15,932,804 | 441,312 |
| Explorer: active months | 8 | 221,221 | 6,874 | 17,838 | 0.5865 | 0.0250 | 0 | 15,932,804 | 441,312 |
| Explorer: tag diversity, top % | 20 | 221,221 | 10,704 | 17,838 | 0.5990 | 0.0250 | 0 | 15,932,804 | 441,312 |
| Explorer: tag diversity, top % | 33 | 221,221 | 12,988 | 17,838 | 0.5690 | 0.0250 | 0 | 15,932,804 | 441,312 |
| Explorer: niche share, top % | 20 | 221,221 | 7,967 | 17,838 | 0.5865 | 0.0500 | 0 | 15,932,804 | 441,312 |
| Explorer: niche share, top % | 33 | 221,221 | 22,460 | 17,838 | 0.5865 | 0.0000 | 8,508 | 15,932,804 | 441,312 |
| Niche game: min. reviews m | 3 | 221,221 | 11,707 | 18,654 | 0.5865 | 0.0254 | 0 | 15,932,804 | 441,312 |
| Niche game: min. reviews m | 10 | 221,221 | 11,885 | 15,134 | 0.5865 | 0.0244 | 0 | 15,932,804 | 441,312 |
