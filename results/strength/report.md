# H2: strength

Written by `scripts/03_strength.py`. Strength = engagement in the independent online audience (audiovisual version), z-scored within list; 27 speeches have this rating. Two-sided tests.

## Step 2: reliability of the speech-level measures
Correlation of speech values between random halves of an audience (1000 splits, mean over lists), and the Spearman–Brown value for the full audience. Near zero means speeches do not differ consistently on the measure, so it cannot relate to strength.

| Measure | Half vs half r (95% of splits) | Reliability, full audience |
|---|---|---|
| Gaze ISC | 0.90 (0.83 to 0.95) | 0.95 |
| Pupil ISC | 0.48 (0.26 to 0.70) | 0.65 |
| Heart rate ISC | 0.58 (0.38 to 0.76) | 0.74 |
| Skin conductance ISC | 0.10 (-0.23 to 0.42) | 0.18 |
| Alignment composite (four channels) | 0.62 (0.40 to 0.79) | 0.76 |
| Alignment, three channels with H1 support | 0.73 (0.57 to 0.85) | 0.84 |
| Looking away (15°) | 0.37 (0.15 to 0.59) | 0.54 |
| Looking away (10°) | 0.51 (0.30 to 0.71) | 0.68 |
| Looking away (20°) | 0.26 (0.04 to 0.48) | 0.42 |
| Gaze distance from speaker | 0.59 (0.42 to 0.75) | 0.75 |

## Step 3: the two tests

| Test | Estimate | 95% CI | p | p (Holm) | n |
|---|---|---|---|---|---|
| H2a: alignment composite on strength (speech level, list held constant) | partial r = 0.05 | -0.35 to 0.43 | 0.816 | 1.000 | 27 speeches |
| H2b: looking away on strength (trial level; viewer and speech random) | -0.07 points of speech time per SD of strength | -0.87 to +0.73 | 0.870 | 1.000 | 968 trials |

With 27 speeches, |r| ≥ .38 is needed for p < .05, and a true r of about .50 for 80 % power.

## Companions and sensitivity (speech level, partial r with list held constant)

| Measure | Strength | r | 95% CI | p | n |
|---|---|---|---|---|---|
| looking away, speech level | online audience (audiovisual) | -0.04 | -0.42 to 0.35 | 0.840 | 27 |
| alignment, three channels with H1 support | online audience (audiovisual) | 0.17 | -0.23 to 0.53 | 0.398 | 27 |
| looking away, 10° | online audience (audiovisual) | -0.18 | -0.53 to 0.23 | 0.390 | 27 |
| looking away, 20° | online audience (audiovisual) | -0.14 | -0.50 to 0.26 | 0.492 | 27 |
| gaze distance from speaker | online audience (audiovisual) | -0.14 | -0.50 to 0.26 | 0.494 | 27 |
| alignment composite | VR audience's own rating | -0.07 | -0.44 to 0.32 | 0.733 | 28 |
| alignment composite | online audience (nonverbal only) | 0.04 | -0.34 to 0.41 | 0.838 | 28 |
| looking away, speech level | VR audience's own rating | -0.15 | -0.50 to 0.25 | 0.467 | 28 |
| looking away, speech level | online audience (nonverbal only) | -0.22 | -0.55 to 0.18 | 0.280 | 28 |

## Per channel (descriptive; not among the two planned tests)
Holm-adjusted over the four channels, the gaze result is p = 0.058. The reliability-corrected r is given only where reliability is at least .30.

| Channel | Reliability | r with online strength [95% CI] | p | r corrected for reliability | Trial-level slope per SD [95% CI] | r with VR audience's rating |
|---|---|---|---|---|---|---|
| Gaze | 0.95 | 0.47 [0.11, 0.73] | 0.015 | 0.49 | 0.0585 [0.0162, 0.1008] | 0.55 |
| Pupil | 0.65 | 0.04 [-0.36, 0.42] | 0.864 | 0.04 | 0.0032 [-0.0340, 0.0404] | -0.17 |
| Heart rate | 0.74 | -0.06 [-0.43, 0.34] | 0.781 | -0.07 | -0.0063 [-0.0496, 0.0370] | -0.30 |
| Skin conductance | 0.18 | -0.27 [-0.59, 0.13] | 0.186 |  | -0.0143 [-0.0317, 0.0030] | -0.21 |

Robustness of the per-channel relation with online strength:

| Channel | List A | List B | Rank correlation | Without the strongest speech |
|---|---|---|---|---|
| Gaze | 0.90 | 0.06 | 0.38 | 0.27 (p = 0.189) |
| Pupil | 0.19 | -0.12 | 0.05 | -0.04 (p = 0.852) |
| Heart rate | 0.13 | -0.38 | -0.16 | -0.22 (p = 0.289) |
| Skin conductance | -0.34 | -0.19 | -0.23 | -0.12 (p = 0.561) |

## Secondary: individual ratings
Does a viewer who is more in sync with the audience on a speech rate it higher than other viewers do? Both variables with viewer and speech means removed; standardized slope; standard errors clustered by viewer.

| Measure | β | 95% CI | p | Trials |
|---|---|---|---|---|
| Gaze | 0.069 | 0.005 to 0.134 | 0.036 | 1004 |
| Pupil | 0.018 | -0.044 to 0.080 | 0.573 | 979 |
| Heart rate | 0.055 | -0.012 to 0.122 | 0.109 | 1031 |
| Skin conductance | -0.020 | -0.090 to 0.051 | 0.580 | 845 |
| Looking away | -0.094 | -0.178 to -0.011 | 0.026 | 1004 |

## Secondary: response magnitude (speech level, viewer-centered, partial r with list held constant)

| Measure | r | 95% CI | p | n |
|---|---|---|---|---|
| Pupil change from baseline | -0.05 | -0.43 to 0.35 | 0.816 | 27 |
| Pupil level | -0.25 | -0.58 to 0.15 | 0.222 | 27 |
| Heart rate change from baseline | 0.26 | -0.15 to 0.59 | 0.206 | 27 |
| Skin conductance responses per minute | 0.20 | -0.20 to 0.55 | 0.325 | 27 |
| Skin conductance level change | -0.07 | -0.45 to 0.32 | 0.716 | 27 |
