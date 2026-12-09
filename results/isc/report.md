# H1: speech-specific shared responses

Written by `scripts/03_isc.py`. Window 5–60 s; 10000 label permutations within viewer; two-sided.
"Same speech": correlation of a viewer's time course with the mean of other viewers of that speech. "Different speech": with the mean of other viewers of each other speech of the list. Chance for identifying the speech is 7.1 %.

## Confirmatory channels

| Channel | Viewers | Same speech | Different speech | Difference [95% CI] | d | Viewers > 0 | Speeches > 0 | p (permutation) | Trials identified |
|---|---|---|---|---|---|---|---|---|---|
| Gaze | 77 | 0.171 | -0.002 | 0.174 [0.156, 0.192] | 2.20 | 100% | 93% | < .001 | 49.3% |
| Pupil | 76 | 0.095 | 0.004 | 0.091 [0.073, 0.110] | 1.14 | 88% | 89% | < .001 | 14.2% |
| Heart rate | 76 | 0.096 | 0.003 | 0.093 [0.078, 0.108] | 1.42 | 91% | 82% | < .001 | 16.9% |
| Skin conductance | 64 | 0.015 | 0.004 | 0.011 [-0.005, 0.027] | 0.17 | 52% | 61% | 0.175 | 6.2% |

Holm-adjusted p across the four channels: Gaze < .001, Pupil < .001, Heart rate < .001, Skin conductance 0.175.
With speeches as the unit (n = 28): Gaze t = 7.34, p < .001, Pupil t = 5.28, p < .001, Heart rate t = 4.69, p < .001, Skin conductance t = 0.99, p = 0.332.

## Per list (two audiences, two sets of speeches)

| Channel | List | Viewers | Template size | Same | Different | Difference | p | Trials identified |
|---|---|---|---|---|---|---|---|---|
| Gaze | A | 40 | 32 | 0.134 | -0.001 | 0.135 | < .001 | 39.6% |
| Gaze | B | 37 | 32 | 0.211 | -0.004 | 0.216 | < .001 | 59.3% |
| Pupil | A | 40 | 31 | 0.101 | 0.001 | 0.101 | < .001 | 16.7% |
| Pupil | B | 36 | 31 | 0.089 | 0.008 | 0.081 | < .001 | 11.5% |
| Heart rate | A | 37 | 32 | 0.109 | 0.003 | 0.106 | < .001 | 17.3% |
| Heart rate | B | 39 | 36 | 0.084 | 0.004 | 0.080 | < .001 | 16.5% |
| Skin conductance | A | 26 | 21 | 0.019 | 0.002 | 0.017 | 0.191 | 3.8% |
| Skin conductance | B | 38 | 34 | 0.012 | 0.006 | 0.006 | 0.522 | 7.7% |

## Identifying the talk from several channels together
Each channel's similarities of a trial to the 14 candidate talks are z-scored and averaged over channels; the talk with the highest value is chosen. "Weighted": each channel counts in proportion to how well it separates talks in the other list (other viewers, other talks). Chance is 7.1 %.

| Channels | Trials identified | List A | List B | Trials | p |
|---|---|---|---|---|---|
| Gaze | 49.3% | 39.6% | 59.3% | 1004 | < .001 |
| Pupil | 14.2% | 16.7% | 11.5% | 979 | < .001 |
| Heart rate | 16.9% | 17.3% | 16.5% | 1031 | < .001 |
| Pupil + Heart rate | 19.7% | 22.1% | 17.4% | 1100 | < .001 |
| Gaze + Pupil + Heart rate | 40.3% | 36.9% | 43.7% | 1100 | < .001 |
| Gaze + Pupil + Heart rate + Skin conductance | 35.7% | 34.1% | 37.4% | 1103 | < .001 |
| Gaze + Pupil + Heart rate, weighted | 48.7% | 41.2% | 56.2% | 1100 | < .001 |
| Gaze + Pupil + Heart rate + Skin conductance, weighted | 48.3% | 41.0% | 55.6% | 1103 | < .001 |

## Identification per talk
Share of a talk's viewers for whom that talk was identified, summarized over the 28 talks (chance 1/14 = 7.1%).

| Channel | Talks above chance | Median | Lowest | Highest |
|---|---|---|---|---|
| Gaze | 26 of 28 | 48% | 6% | 92% |
| Pupil | 22 of 28 | 12% | 0% | 53% |
| Heart rate | 22 of 28 | 14% | 0% | 81% |
| Skin conductance | 11 of 28 | 5% | 0% | 19% |

## Checks

| Channel | Viewers | Same speech | Different speech | Difference [95% CI] | d | Viewers > 0 | Speeches > 0 | p (permutation) | Trials identified |
|---|---|---|---|---|---|---|---|---|---|
| Pupil, gaze-adjusted | 76 | 0.100 | 0.004 | 0.095 [0.078, 0.112] | 1.28 | 89% | 89% | < .001 | 15.6% |
| Gaze, horizontal only | 77 | 0.221 | -0.006 | 0.227 [0.199, 0.255] | 1.86 | 99% | 93% | < .001 | 45.4% |
| Gaze, vertical only | 77 | 0.125 | -0.000 | 0.125 [0.112, 0.138] | 2.19 | 99% | 100% | < .001 | 29.7% |
| Skin conductance level | 64 | 0.162 | 0.165 | -0.003 [-0.027, 0.022] | -0.03 | 52% | 57% | 0.827 | 8.5% |
| Skin conductance level, decline removed | 64 | 0.021 | 0.017 | 0.003 [-0.020, 0.027] | 0.04 | 56% | 43% | 0.771 | 7.1% |
| Skin conductance level, rate of change | 64 | 0.016 | 0.002 | 0.014 [0.004, 0.025] | 0.33 | 62% | 68% | 0.023 | 8.0% |
| Skin conductance responses (event series) | 64 | 0.063 | 0.053 | 0.009 [-0.014, 0.032] | 0.10 | 56% | 50% | 0.422 | 8.2% |

"Pupil, gaze-adjusted" is the pupil trace after removing, per viewer, what follows gaze direction.

Skin conductance in other forms: the level (tonic), the level with the linear decline of each recording removed, the rate of change of the level (2 s running mean), and discrete responses (peaks of the phasic component with prominence of at least 1 viewer SD) as an event series smoothed with a 2 s Gaussian. The rate-of-change row is one of four additional forms examined and is not corrected for that.
Skin conductance responses: 2.6 per minute on average (SD 2.2); 24% of recordings have none. Talks do not differ consistently in the number of responses: correlation of talk means between random halves of the viewers r = -0.06 (95% of splits -0.30 to 0.21).

## Other ISC measures, for comparison with earlier work (mean over speeches, range)

| Channel | Pairwise | Split-half |
|---|---|---|
| Gaze | 0.123 (-0.009 to 0.563) | 0.351 (-0.106 to 0.915) |
| Pupil | 0.028 (-0.004 to 0.180) | 0.245 (-0.199 to 0.849) |
| Heart rate | 0.030 (-0.011 to 0.265) | 0.352 (-0.113 to 0.814) |
| Skin conductance | 0.005 (-0.014 to 0.024) | 0.031 (-0.229 to 0.297) |
| Pupil, gaze-adjusted | 0.028 (-0.003 to 0.193) | 0.254 (-0.181 to 0.861) |
| Gaze, horizontal only | 0.123 (-0.009 to 0.563) | 0.350 (-0.098 to 0.912) |
| Gaze, vertical only | 0.040 (0.006 to 0.143) | 0.296 (-0.051 to 0.708) |
| Skin conductance level | 0.106 (-0.009 to 0.237) | 0.162 (-0.399 to 0.695) |
| Skin conductance level, decline removed | 0.015 (-0.015 to 0.091) | 0.006 (-0.433 to 0.553) |
| Skin conductance level, rate of change | 0.008 (-0.016 to 0.037) | 0.041 (-0.237 to 0.349) |
| Skin conductance responses (event series) | 0.016 (-0.032 to 0.082) | 0.143 (-0.384 to 0.450) |

Gaze here is the horizontal component. These measures include the response that all speeches share; they are not evidence for H1 by themselves.
