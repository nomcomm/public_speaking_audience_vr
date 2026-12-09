# Heart rate preprocessing and quality

Written by `scripts/01_preprocess_ppg.py`. Speech period 0–60 s; measures over 5–60 s.

## Data
- 1090 trials with a usable physio file, 79 viewers. PPG at 31.25 Hz; peak timing refined on a 125 Hz grid.
- Beats per speech: 77.000 (10th–90th percentile 63.000–93.000). Share of beat intervals rejected: 0.000 (10th–90th percentile 0.000–0.117).
- Share of the speech covered by accepted intervals: 0.974 (10th–90th percentile 0.872–0.984).

## Exclusions
- used: 1031; accepted beats cover less than 80% of the speech: 53; viewer has fewer than 7 usable trials: 6.
- Viewers dropped: AUD013, AUD014, AUD065.
- Used: 1031 trials, 76 viewers, 33–39 viewers per speech.

## Heart rate
- Trial mean: 77.673 (10th–90th percentile 63.768–93.542) BPM. Within-trial SD: 4.774 (10th–90th percentile 3.033–7.886) BPM. Viewer means range 57–104 BPM.

## Check against the headset's heart-rate sensor
Trials with both measures: 632 (47 viewers). Trial means: r = 0.69, median absolute difference 1.1 BPM. Viewer means: r = 0.57. Within viewer (trial deviations from the viewer's mean): r = 0.48.

## Over the session

| Trials | Beat coverage | Trials dropped | Mean HR |
|---|---|---|---|
| 1-5 | 0.951 | 0.033 | 78.6 |
| 6-10 | 0.942 | 0.049 | 78.6 |
| 11-14 | 0.930 | 0.069 | 78.8 |

## Generic time course (BPM relative to the viewer's session mean)

| Period | List A | List B |
|---|---|---|
| -5 to 0 s | +1.70 | +0.80 |
| 0 to 2 s | +1.46 | -0.70 |
| 2 to 5 s | +1.00 | +0.32 |
| 5 to 20 s | -0.34 | +0.33 |
| 20 to 40 s | +0.14 | -0.08 |
| 40 to 60 s | +0.12 | -0.18 |

## Speeches
Speech means of heart rate change from baseline range from -3.42 to +0.80 BPM.
