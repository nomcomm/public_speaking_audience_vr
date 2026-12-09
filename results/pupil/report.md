# Pupil preprocessing and quality

Written by `scripts/01_preprocess_pupil.py`. Speech period 0–60 s; measures over 5–60 s.

## Data
- 1104 trials, 80 viewers. Eye-tracker rate: median 14.9 Hz. One pupil value per sample (the headset's combined estimate).
- Share of samples removed per trial (medians): pupil not detected or out of range 0.110; implausible speed 0.0091; next to a dropout (±150 ms) 0.090.
- Blinks (dropouts of 0.1–1.0 s): 17.000 (10th–90th percentile 6.000–39.000) per minute.
- 10 Hz bins with data before interpolation: 0.785 (10th–90th percentile 0.545–0.925); after interpolating gaps ≤ 1.0 s: 0.967 (10th–90th percentile 0.757–1.000).

## Exclusions
- used: 979; more than 25% of the speech without valid pupil: 109; viewer has fewer than 7 usable trials: 16.
- Viewers dropped: AUD053, AUD057, AUD073, AUD077.
- Used: 979 trials, 76 viewers, 32–39 viewers per speech.

## Over the session

| Trials | Valid share | Trials dropped | Blinks per min (median) | Pupil level (z) |
|---|---|---|---|---|
| 1-5 | 0.959 | 0.020 | 14.0 | +0.09 |
| 6-10 | 0.901 | 0.109 | 18.0 | -0.07 |
| 11-14 | 0.849 | 0.188 | 20.0 | -0.17 |

## Normalization
Viewer mean diameter 3.531 (10th–90th percentile 2.990–4.272) mm; viewer SD across the session 0.269 (10th–90th percentile 0.188–0.385) mm.

## Generic time course (mean z over all speeches of a list)

| Period | List A | List B |
|---|---|---|
| -2 to 0 s | -0.63 | -0.57 |
| 0 to 2 s | -0.35 | -0.16 |
| 2 to 5 s | -0.13 | +0.21 |
| 5 to 20 s | +0.07 | -0.04 |
| 20 to 40 s | -0.00 | -0.04 |
| 40 to 60 s | +0.00 | +0.06 |

## Pupil and gaze direction
Share of a viewer's pupil variance (5–60 s, all trials) explained by gaze direction (horizontal, vertical and their squares): 0.058 (10th–90th percentile 0.017–0.198); n = 76 viewers. This is the part that the gaze-adjusted ISC check in `03_isc.py` removes.

## Speeches
Speech means of pupil level range from -0.21 to +0.30 z; of change from baseline from +0.23 to +1.06 z. Baseline (-2 to 0 s) available in 92.2% of trials.
