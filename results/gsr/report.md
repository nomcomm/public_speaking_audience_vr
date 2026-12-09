# Skin conductance preprocessing and quality

Written by `scripts/01_preprocess_gsr.py`. Speech period 0–60 s; measures over 5–60 s.

## Data
- 1090 trials with a usable physio file, 79 viewers. A/D counts in steps of 8, relative units.
- Distinct A/D levels during the speech, trials with a signal: 83.000 (10th–90th percentile 13.000–204.000); range 664.000 (10th–90th percentile 96.000–1896.000) counts.
- Viewers without any signal (sensor not recording in every trial): AUD003, AUD004, AUD005, AUD006, AUD007, AUD009, AUD010, AUD011, AUD012, AUD013, AUD014, AUD015, AUD017.
- Abrupt jumps removed: 0.000 (10th–90th percentile 0.000–0.052) of the speech per trial.

## Exclusions
- used: 845; flat signal (sensor not recording): 177; fewer than 5 A/D levels during the speech: 60; viewer has fewer than 7 usable trials: 7; more than 25% of the speech invalid: 1.
- Used: 845 trials, 64 viewers.

| List | Trials | Used | Viewers used | Viewers per speech |
|---|---|---|---|---|
| A | 536 | 339 | 26 | 22–26 |
| B | 554 | 506 | 38 | 35–37 |

## Polarity
The sign of the device signal was not documented. In 81% of used trials the trace rises faster than it falls (median skewness of the sample-to-sample change +2.18), the shape of skin conductance responses. Higher counts are therefore treated as higher conductance.

## Measures
- Responses per minute (peaks of the phasic component with prominence ≥ 1.0 viewer SD): 2.182 (10th–90th percentile 0.000–5.455).
- Level change from the pre-speech baseline (−5 to 0 s): -0.125 (10th–90th percentile -0.975–0.567) viewer SD.

## Over the session (trials with a signal)

| Trials | Valid share | Trials dropped | Responses per min | Level (z) |
|---|---|---|---|---|
| 1-5 | 0.992 | 0.000 | 2.49 | -0.04 |
| 6-10 | 0.990 | 0.003 | 2.52 | -0.08 |
| 11-14 | 0.989 | 0.000 | 2.86 | +0.16 |

## Generic time course (level, z within viewer, mean over all speeches of a list)

| Period | List A | List B |
|---|---|---|
| -5 to 0 s | +0.15 | +0.16 |
| 0 to 2 s | +0.12 | +0.14 |
| 2 to 5 s | +0.11 | +0.13 |
| 5 to 20 s | +0.07 | +0.04 |
| 20 to 40 s | -0.02 | -0.00 |
| 40 to 60 s | -0.07 | -0.06 |
