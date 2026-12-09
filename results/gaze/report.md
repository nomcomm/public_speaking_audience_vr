# Gaze preprocessing and validity

Written by `scripts/01_preprocess_gaze.py`. Analysis window 5–60 s unless stated.

## Data
- 1104 trials with a Vizard log and speech onset, 80 viewers. Eye-tracker rate: median 14.9 Hz.
- Valid gaze (pupil detected) per trial, share of 10 Hz bins after interpolating gaps ≤ 0.5 s: 0.988 (10th–90th percentile 0.827–1.000).
- Valid gaze declines over the session: trials 1–5 0.975, 6–10 0.929, 11–14 0.884; share of trials dropped 0.015, 0.084, 0.155. Speech order was random per viewer, so this does not favor any speech; whether it reflects headset slippage or closed eyes is open.
- Viewers dropped (fewer than 7 usable trials): AUD053, AUD057, AUD073.
- Exclusions: used: 1004; more than 25% of the speech without valid gaze: 87; viewer has fewer than 7 usable trials: 13. Used: 1004 trials, 77 viewers, 33–40 viewers per speech.

## 1. Gaze direction from head and eye angles
Against the direction of the logged gaze hit point (samples where the ray hit an object, n = 37036): horizontal r = 0.964, residual SD 2.0°; vertical r = 0.993, residual SD 1.4°.
Constant offsets between viewers (removed): SD 1.5° horizontal, 3.8° vertical.

## 2. SightLab's speaker flag
- Registered (speech mean on-speaker share > 0.4): 17 speeches, mean share 0.55 (range 0.45–0.64).
- Not or barely registered: 11 speeches (SUB008 0.00, SUB013 0.00, SUB035 0.00, SUB074 0.00, SUB026 0.00, SUB031 0.00, SUB030 0.00, SUB021 0.01, SUB020 0.07, SUB034 0.16, SUB003 0.29).
- Gaze direction is the same in both groups: median horizontal 2.8° vs 3.4°, vertical 2.7° vs 2.1°; looking away 0.084 vs 0.073. The missing flags are a registration failure, not viewing behavior.

## 3. The audience-median gaze lies on the speaker
In the registered speeches, the audience-median gaze direction differs from the avatar's position (median direction of flagged bins at the same moment) by 0.3° horizontally and 0.9° vertically (mean absolute difference).

## 4. The flag is strict
Share of 10 Hz bins flagged on-speaker by distance from the audience-median gaze (registered speeches):

| Distance | Share flagged | Bins |
|---|---|---|
| (0, 2] | 0.74 | 54984 |
| (2, 4] | 0.65 | 80783 |
| (4, 6] | 0.56 | 59338 |
| (6, 8] | 0.50 | 35006 |
| (8, 10] | 0.48 | 19929 |
| (10, 15] | 0.41 | 22048 |
| (15, 25] | 0.21 | 14060 |
| (25, 180] | 0.00 | 10296 |

## 5. Agreement of the gaze measures with the flag (registered speeches)

| Level | n | r with looking away | r with gaze distance |
|---|---|---|---|
| trial | 596 | -0.43 | -0.46 |
| trial, within viewer | 596 | -0.47 | -0.51 |
| viewer | 75 | -0.45 | -0.46 |
| speech | 17 | -0.72 | -0.83 |

## 6. The measures
- Looking away (> 15° from the audience-median gaze), share of the speech per trial: mean 0.079, median 0.045 (10th–90th percentile 0.002–0.203). At 10°: mean 0.152; at 20°: mean 0.049.
- When looking away, gaze is a median 17.7° below the reference.
- Gaze distance (mean, degrees) per trial: 5.560 (10th–90th percentile 3.403–10.365).
- Variance of looking away between viewers: 0.39 of the total; range of speech means 0.042–0.115.
