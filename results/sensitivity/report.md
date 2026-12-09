# Sensitivity checks

Written by `scripts/03_sensitivity.py`. Each row changes one analytic decision; all else as in the main analysis. Values in this table are computed without equalizing audience size, so the first row can differ in the third decimal from the main reports.

## H1: same-talk minus different-talk similarity (effect size d over viewers; number of viewers)

| Variant | Gaze | Pupil | Heart rate | Skin conductance |
|---|---|---|---|---|
| Main analysis | 0.179 (d = 2.27; n = 77) | 0.098 (d = 1.23; n = 76) | 0.094 (d = 1.43; n = 76) | 0.010 (d = 0.17; n = 64) |
| Window 0–60 s (onset included) | 0.180 (d = 2.27; n = 77) | 0.095 (d = 1.36; n = 76) | 0.090 (d = 1.49; n = 76) | 0.005 (d = 0.08; n = 64) |
| Stricter trial exclusion (15% invalid) | 0.177 (d = 2.23; n = 75) | 0.093 (d = 1.22; n = 73) | 0.094 (d = 1.44; n = 76) | 0.010 (d = 0.15; n = 64) |
| Looser trial exclusion (40% invalid) | 0.179 (d = 2.27; n = 78) | 0.096 (d = 1.34; n = 78) | 0.094 (d = 1.43; n = 76) | 0.009 (d = 0.14; n = 64) |
| Complete sessions only, without AUD057 | 0.180 (d = 2.36; n = 74) | 0.096 (d = 1.23; n = 73) | 0.090 (d = 1.38; n = 72) | 0.010 (d = 0.17; n = 61) |
| Without SUB071_SPEECH002 | 0.176 (d = 2.18; n = 77) | 0.083 (d = 1.08; n = 76) | 0.081 (d = 1.29; n = 76) | 0.012 (d = 0.19; n = 64) |
| Skin conductance: at least 10 A/D levels | 0.179 (d = 2.27; n = 77) | 0.098 (d = 1.23; n = 76) | 0.094 (d = 1.43; n = 76) | 0.004 (d = 0.06; n = 62) |
| Pupil: gaps interpolated up to 0.5 s | 0.179 (d = 2.27; n = 77) | 0.101 (d = 1.36; n = 73) | 0.094 (d = 1.43; n = 76) | 0.010 (d = 0.17; n = 64) |
| Pulse peaks: prominence 30% | 0.179 (d = 2.27; n = 77) | 0.098 (d = 1.23; n = 76) | 0.090 (d = 1.25; n = 75) | 0.010 (d = 0.17; n = 64) |
| Pulse peaks: prominence 50% | 0.179 (d = 2.27; n = 77) | 0.098 (d = 1.23; n = 76) | 0.093 (d = 1.48; n = 77) | 0.010 (d = 0.17; n = 64) |

## Relations with strength and performance (speech level, list held constant)

| Variant | H2a: alignment composite vs online strength | Gaze vs online strength | Gaze vs nonverbal-only rating | Gaze vs motion expressiveness | Speeches in the data |
|---|---|---|---|---|---|
| Main analysis | 0.05 | 0.47 | 0.66 | 0.69 | 28 |
| Window 0–60 s (onset included) | 0.01 | 0.46 | 0.66 | 0.72 | 28 |
| Stricter trial exclusion (15% invalid) | 0.03 | 0.47 | 0.66 | 0.69 | 28 |
| Looser trial exclusion (40% invalid) | 0.06 | 0.47 | 0.66 | 0.70 | 28 |
| Complete sessions only, without AUD057 | 0.05 | 0.48 | 0.66 | 0.70 | 28 |
| Without SUB071_SPEECH002 | 0.11 | 0.46 | 0.67 | 0.71 | 27 |
| Skin conductance: at least 10 A/D levels | 0.06 | 0.47 | 0.66 | 0.69 | 28 |
| Pupil: gaps interpolated up to 0.5 s | 0.03 | 0.47 | 0.66 | 0.69 | 28 |
| Pulse peaks: prominence 30% | 0.05 | 0.47 | 0.66 | 0.69 | 28 |
| Pulse peaks: prominence 50% | 0.07 | 0.47 | 0.66 | 0.69 | 28 |

Not run: decomposition of skin conductance with cvxEDA (the phasic signal shows no talk-specific response under any setting above). Other variants reported elsewhere: pairwise and split-half ISC (`results/isc/report.md`); looking-away thresholds of 10° and 20°, gaze distance (`results/strength/report.md`).
