# Key results

Written by `scripts/04_key_results.py`. Every value is read from the file named in the last column; that file is written by the script of the same stage (see `scripts/README.md`).

## Sample

| Result | Value | Source |
|---|---|---|
| Viewers | 80 | `data/02_analysis_dataset/questionnaires.csv` |
| Gender: woman | 48 | `data/02_analysis_dataset/sample.csv` |
| Gender: man | 28 | `data/02_analysis_dataset/sample.csv` |
| Gender: non-binary | 3 | `data/02_analysis_dataset/sample.csv` |
| Gender: not reported | 1 | `data/02_analysis_dataset/sample.csv` |
| Viewers with all 14 talks | 77 | `data/02_analysis_dataset/trials.csv` |
| Talks completed by the other viewers | 11, 8, 7 | `data/02_analysis_dataset/trials.csv` |
| Viewers per list | A: 40, B: 40 | `data/02_analysis_dataset/trials.csv` |
| Gaze: viewers used | 77 | `results/descriptives/sample_per_channel.csv` |
| Gaze: recordings used | 1004 | `results/descriptives/sample_per_channel.csv` |
| Pupil: viewers used | 76 | `results/descriptives/sample_per_channel.csv` |
| Pupil: recordings used | 979 | `results/descriptives/sample_per_channel.csv` |
| Heart rate: viewers used | 76 | `results/descriptives/sample_per_channel.csv` |
| Heart rate: recordings used | 1031 | `results/descriptives/sample_per_channel.csv` |
| Skin conductance: viewers used | 64 | `results/descriptives/sample_per_channel.csv` |
| Skin conductance: recordings used | 845 | `results/descriptives/sample_per_channel.csv` |

## Virtual setting

| Result | Value | Source |
|---|---|---|
| Spatial presence (1-5): mean | 3.46 | `results/ratings/immersion.csv` |
| Spatial presence (1-5): SD | 0.70 | `results/ratings/immersion.csv` |
| Spatial presence (1-5): share of viewers above the scale midpoint | 75% | `results/ratings/immersion.csv` |
| Symptoms of discomfort (1-4): mean | 1.58 | `results/ratings/immersion.csv` |
| Symptoms of discomfort (1-4): SD | 0.47 | `results/ratings/immersion.csv` |
| Symptoms of discomfort (1-4): share of viewers above the scale midpoint | 5% | `results/ratings/immersion.csv` |

## Ratings

| Result | Value | Source |
|---|---|---|
| Engagement: variance due to the talk | 36% | `results/ratings/reliability.csv` |
| Engagement: ICC(2,k) | 0.96 | `results/ratings/reliability.csv` |
| Engagement: split-half reliability | 0.97 | `results/ratings/reliability.csv` |
| Engagement: lowest and highest talk mean | 1.51, 4.05 | `results/ratings/speech_means.csv` |
| 12 items: first principal component, share of variance across talks | 90% | `results/ratings/item_structure.csv` |
| Agreement with online audience, with sound: r [95% CI], n talks | 0.86 [0.71, 0.93], 27 | `results/ratings/agreement.csv` |
| Agreement with online audience, silent animation: r [95% CI], n talks | 0.65 [0.37, 0.82], 28 | `results/ratings/agreement.csv` |

## Same vs different talk

| Result | Value | Source |
|---|---|---|
| Gaze: same talk, different talks | 0.171, -0.003 | `results/isc/summary.csv` |
| Gaze: difference [95% CI] | 0.174 [0.156, 0.192] | `results/isc/summary.csv` |
| Gaze: d, p (permutation), viewers | 2.20, < .001, 77 | `results/isc/summary.csv` |
| Gaze: share of viewers with a positive difference | 100% | `results/isc/summary.csv` |
| Gaze: talk identified (chance 7.1%), p | 49.3%, < .001 | `results/isc/summary.csv` |
| Gaze: test across the 28 talks, t and p | 7.34, < .001 | `results/isc/summary.csv` |
| Gaze: talk identified in list A, list B | 39.6%, 59.3% | `results/isc/by_list.csv` |
| Gaze: p in list A, list B | < .001, < .001 | `results/isc/by_list.csv` |
| Gaze: talks identified above chance; median, lowest, highest | 26 of 28; 48%, 6%, 92% | `results/isc/identification_per_talk.csv` |
| Pupil size: same talk, different talks | 0.095, 0.004 | `results/isc/summary.csv` |
| Pupil size: difference [95% CI] | 0.091 [0.073, 0.110] | `results/isc/summary.csv` |
| Pupil size: d, p (permutation), viewers | 1.14, < .001, 76 | `results/isc/summary.csv` |
| Pupil size: share of viewers with a positive difference | 88% | `results/isc/summary.csv` |
| Pupil size: talk identified (chance 7.1%), p | 14.2%, < .001 | `results/isc/summary.csv` |
| Pupil size: test across the 28 talks, t and p | 5.28, < .001 | `results/isc/summary.csv` |
| Pupil size: talk identified in list A, list B | 16.7%, 11.5% | `results/isc/by_list.csv` |
| Pupil size: p in list A, list B | < .001, < .001 | `results/isc/by_list.csv` |
| Pupil size: talks identified above chance; median, lowest, highest | 22 of 28; 12%, 0%, 53% | `results/isc/identification_per_talk.csv` |
| Heart rate: same talk, different talks | 0.096, 0.004 | `results/isc/summary.csv` |
| Heart rate: difference [95% CI] | 0.093 [0.078, 0.108] | `results/isc/summary.csv` |
| Heart rate: d, p (permutation), viewers | 1.42, < .001, 76 | `results/isc/summary.csv` |
| Heart rate: share of viewers with a positive difference | 91% | `results/isc/summary.csv` |
| Heart rate: talk identified (chance 7.1%), p | 16.9%, < .001 | `results/isc/summary.csv` |
| Heart rate: test across the 28 talks, t and p | 4.69, < .001 | `results/isc/summary.csv` |
| Heart rate: talk identified in list A, list B | 17.3%, 16.5% | `results/isc/by_list.csv` |
| Heart rate: p in list A, list B | < .001, < .001 | `results/isc/by_list.csv` |
| Heart rate: talks identified above chance; median, lowest, highest | 22 of 28; 14%, 0%, 81% | `results/isc/identification_per_talk.csv` |
| Skin conductance (phasic): same talk, different talks | 0.015, 0.004 | `results/isc/summary.csv` |
| Skin conductance (phasic): difference [95% CI] | 0.011 [-0.005, 0.026] | `results/isc/summary.csv` |
| Skin conductance (phasic): d, p (permutation), viewers | 0.17, 0.175, 64 | `results/isc/summary.csv` |
| Skin conductance (phasic): share of viewers with a positive difference | 52% | `results/isc/summary.csv` |
| Skin conductance (phasic): talk identified (chance 7.1%), p | 6.2%, 0.883 | `results/isc/summary.csv` |
| Skin conductance (phasic): test across the 28 talks, t and p | 0.99, 0.332 | `results/isc/summary.csv` |
| Skin conductance (phasic): talk identified in list A, list B | 3.8%, 7.7% | `results/isc/by_list.csv` |
| Skin conductance (phasic): p in list A, list B | 0.191, 0.521 | `results/isc/by_list.csv` |
| Skin conductance (phasic): talks identified above chance; median, lowest, highest | 11 of 28; 5%, 0%, 19% | `results/isc/identification_per_talk.csv` |

## Same vs different talk: checks

| Result | Value | Source |
|---|---|---|
| Pupil size, gaze-adjusted: same talk, different talks | 0.100, 0.004 | `results/isc/summary.csv` |
| Pupil size, gaze-adjusted: difference [95% CI] | 0.095 [0.078, 0.112] | `results/isc/summary.csv` |
| Pupil size, gaze-adjusted: d, p (permutation), viewers | 1.28, < .001, 76 | `results/isc/summary.csv` |
| Pupil size, gaze-adjusted: share of viewers with a positive difference | 89% | `results/isc/summary.csv` |
| Pupil size, gaze-adjusted: talk identified (chance 7.1%), p | 15.6%, < .001 | `results/isc/summary.csv` |
| Skin conductance level: same talk, different talks | 0.162, 0.165 | `results/isc/summary.csv` |
| Skin conductance level: difference [95% CI] | -0.003 [-0.027, 0.022] | `results/isc/summary.csv` |
| Skin conductance level: d, p (permutation), viewers | -0.03, 0.827, 64 | `results/isc/summary.csv` |
| Skin conductance level: share of viewers with a positive difference | 52% | `results/isc/summary.csv` |
| Skin conductance level: talk identified (chance 7.1%), p | 8.5%, 0.061 | `results/isc/summary.csv` |
| Skin conductance level, decline removed: same talk, different talks | 0.021, 0.017 | `results/isc/summary.csv` |
| Skin conductance level, decline removed: difference [95% CI] | 0.003 [-0.020, 0.027] | `results/isc/summary.csv` |
| Skin conductance level, decline removed: d, p (permutation), viewers | 0.04, 0.771, 64 | `results/isc/summary.csv` |
| Skin conductance level, decline removed: share of viewers with a positive difference | 56% | `results/isc/summary.csv` |
| Skin conductance level, decline removed: talk identified (chance 7.1%), p | 7.1%, 0.537 | `results/isc/summary.csv` |
| Skin conductance level, rate of change: same talk, different talks | 0.016, 0.002 | `results/isc/summary.csv` |
| Skin conductance level, rate of change: difference [95% CI] | 0.014 [0.004, 0.025] | `results/isc/summary.csv` |
| Skin conductance level, rate of change: d, p (permutation), viewers | 0.33, 0.023, 64 | `results/isc/summary.csv` |
| Skin conductance level, rate of change: share of viewers with a positive difference | 62% | `results/isc/summary.csv` |
| Skin conductance level, rate of change: talk identified (chance 7.1%), p | 8.1%, 0.165 | `results/isc/summary.csv` |
| Skin conductance responses (event series): same talk, different talks | 0.062, 0.053 | `results/isc/summary.csv` |
| Skin conductance responses (event series): difference [95% CI] | 0.009 [-0.014, 0.032] | `results/isc/summary.csv` |
| Skin conductance responses (event series): d, p (permutation), viewers | 0.10, 0.422, 64 | `results/isc/summary.csv` |
| Skin conductance responses (event series): share of viewers with a positive difference | 56% | `results/isc/summary.csv` |
| Skin conductance responses (event series): talk identified (chance 7.1%), p | 8.2%, 0.166 | `results/isc/summary.csv` |

## Identification from combined measures

| Result | Value | Source |
|---|---|---|
| Gaze | 49.3% (list A 39.6%, list B 59.3%) | `results/isc/combined_identification.csv` |
| Pupil | 14.2% (list A 16.7%, list B 11.5%) | `results/isc/combined_identification.csv` |
| Heart rate | 16.9% (list A 17.3%, list B 16.5%) | `results/isc/combined_identification.csv` |
| Pupil + Heart rate | 19.7% (list A 22.1%, list B 17.4%) | `results/isc/combined_identification.csv` |
| Gaze + Pupil + Heart rate | 40.3% (list A 36.9%, list B 43.7%) | `results/isc/combined_identification.csv` |
| Gaze + Pupil + Heart rate + Skin conductance | 35.7% (list A 34.1%, list B 37.4%) | `results/isc/combined_identification.csv` |
| Gaze + Pupil + Heart rate, weighted | 48.7% (list A 41.2%, list B 56.2%) | `results/isc/combined_identification.csv` |
| Gaze + Pupil + Heart rate + Skin conductance, weighted | 48.3% (list A 41.0%, list B 55.6%) | `results/isc/combined_identification.csv` |

## Pairwise correlation between viewers (mean over talks)

| Result | Value | Source |
|---|---|---|
| Gaze, horizontal | 0.123 | `results/isc/other_isc_measures.csv` |
| Gaze, vertical | 0.040 | `results/isc/other_isc_measures.csv` |
| Pupil size | 0.028 | `results/isc/other_isc_measures.csv` |
| Heart rate | 0.030 | `results/isc/other_isc_measures.csv` |
| Skin conductance (phasic) | 0.005 | `results/isc/other_isc_measures.csv` |

## Skin conductance responses

| Result | Value | Source |
|---|---|---|
| Responses per minute: mean, SD | 2.6, 2.2 | `results/isc/skin_conductance_responses.csv` |
| Recordings without any response | 24% | `results/isc/skin_conductance_responses.csv` |
| Talk means between random halves of viewers: r | -0.07 | `results/isc/skin_conductance_responses.csv` |

## Alignment across talks

| Result | Value | Source |
|---|---|---|
| Pupil alignment with heart rate alignment: r | 0.55 | `results/descriptives/table1_correlations.csv` |
| Gaze alignment with pupil alignment: r | 0.16 | `results/descriptives/table1_correlations.csv` |
| Gaze alignment with heart rate alignment: r | 0.17 | `results/descriptives/table1_correlations.csv` |

## Reliability of alignment across talks

| Result | Value | Source |
|---|---|---|
| Gaze | 0.95 | `results/strength/reliability.csv` |
| Heart rate | 0.74 | `results/strength/reliability.csv` |
| Pupil size | 0.65 | `results/strength/reliability.csv` |
| Skin conductance | 0.18 | `results/strength/reliability.csv` |
| Composite of four | 0.76 | `results/strength/reliability.csv` |

## Alignment and rated engagement: tests

| Result | Value | Source |
|---|---|---|
| H2a alignment composite; rating: online audience (audiovisual) | r = 0.05 [-0.35, 0.43], p = 0.82, n = 27 | `results/strength/tests.csv` |
| H2b looking away; rating: online audience (audiovisual) | b = -0.07 points [-0.87, 0.73], p = 0.87, n = 968 | `results/strength/tests.csv` |
| looking away, speech level; rating: online audience (audiovisual) | r = -0.04 [-0.42, 0.35], p = 0.84, n = 27 | `results/strength/tests.csv` |
| alignment, three channels with H1 support; rating: online audience (audiovisual) | r = 0.17 [-0.23, 0.53], p = 0.40, n = 27 | `results/strength/tests.csv` |
| looking away, 10°; rating: online audience (audiovisual) | r = -0.18 [-0.53, 0.23], p = 0.39, n = 27 | `results/strength/tests.csv` |
| looking away, 20°; rating: online audience (audiovisual) | r = -0.14 [-0.50, 0.26], p = 0.49, n = 27 | `results/strength/tests.csv` |
| gaze distance from speaker; rating: online audience (audiovisual) | r = -0.14 [-0.50, 0.26], p = 0.49, n = 27 | `results/strength/tests.csv` |
| alignment composite; rating: VR audience's own rating | r = -0.07 [-0.44, 0.32], p = 0.73, n = 28 | `results/strength/tests.csv` |
| alignment composite; rating: online audience (nonverbal only) | r = 0.04 [-0.34, 0.41], p = 0.84, n = 28 | `results/strength/tests.csv` |
| looking away, speech level; rating: VR audience's own rating | r = -0.15 [-0.50, 0.25], p = 0.47, n = 28 | `results/strength/tests.csv` |
| looking away, speech level; rating: online audience (nonverbal only) | r = -0.22 [-0.55, 0.18], p = 0.28, n = 28 | `results/strength/tests.csv` |

## Alignment and rated engagement: single measures

| Result | Value | Source |
|---|---|---|
| Gaze: r with online rating [95% CI], p | 0.47 [0.11, 0.73], 0.015 | `results/strength/channels.csv` |
| Gaze: r with viewers' own rating; r in list A, list B | 0.55; 0.90, 0.06 | `results/strength/channels.csv` |
| Pupil size: r with online rating [95% CI], p | 0.04 [-0.36, 0.42], 0.864 | `results/strength/channels.csv` |
| Pupil size: r with viewers' own rating; r in list A, list B | -0.17; 0.19, -0.12 | `results/strength/channels.csv` |
| Heart rate: r with online rating [95% CI], p | -0.06 [-0.43, 0.34], 0.781 | `results/strength/channels.csv` |
| Heart rate: r with viewers' own rating; r in list A, list B | -0.30; 0.13, -0.38 | `results/strength/channels.csv` |
| Skin conductance (phasic): r with online rating [95% CI], p | -0.27 [-0.59, 0.13], 0.186 | `results/strength/channels.csv` |
| Skin conductance (phasic): r with viewers' own rating; r in list A, list B | -0.21; -0.34, -0.19 | `results/strength/channels.csv` |

## Gaze alignment and the performance

| Result | Value | Source |
|---|---|---|
| Online rating, nonverbal only: r [95% CI], p; list A, list B | 0.66 [0.37, 0.83], < .001; 0.75, 0.57 | `results/exploratory/gaze_by_list.csv` |
| Motion expressiveness: r [95% CI], p; list A, list B | 0.70 [0.42, 0.85], < .001; 0.85, 0.52 | `results/exploratory/gaze_by_list.csv` |
| Online rating, audiovisual: r [95% CI], p; list A, list B | 0.47 [0.11, 0.73], 0.015; 0.90, 0.06 | `results/exploratory/gaze_by_list.csv` |
| VR audience rating: r [95% CI], p; list A, list B | 0.55 [0.21, 0.77], 0.003; 0.79, 0.31 | `results/exploratory/gaze_by_list.csv` |

## Individual viewers (within talk)

| Result | Value | Source |
|---|---|---|
| Gaze: beta [95% CI], p | 0.07 [0.00, 0.13], 0.036 | `results/strength/individual.csv` |
| Pupil: beta [95% CI], p | 0.02 [-0.04, 0.08], 0.573 | `results/strength/individual.csv` |
| Heart rate: beta [95% CI], p | 0.05 [-0.01, 0.12], 0.109 | `results/strength/individual.csv` |
| Skin conductance: beta [95% CI], p | -0.02 [-0.09, 0.05], 0.580 | `results/strength/individual.csv` |
| Looking away: beta [95% CI], p | -0.09 [-0.18, -0.01], 0.026 | `results/strength/individual.csv` |

## Size of responses

| Result | Value | Source |
|---|---|---|
| Pupil size; A. Stronger speech (online audience): beta, p | -0.05, 0.180 | `results/magnitude/effects.csv` |
| Pupil size; A. Stronger speech (VR audience's mean rating): beta, p | -0.09, 0.009 | `results/magnitude/effects.csv` |
| Pupil size; B. Viewer rates the speech higher than others do: beta, p | 0.03, 0.454 | `results/magnitude/effects.csv` |
| Blink rate; A. Stronger speech (online audience): beta, p | 0.00, 0.893 | `results/magnitude/effects.csv` |
| Blink rate; A. Stronger speech (VR audience's mean rating): beta, p | 0.00, 0.898 | `results/magnitude/effects.csv` |
| Blink rate; B. Viewer rates the speech higher than others do: beta, p | 0.04, 0.096 | `results/magnitude/effects.csv` |
| Heart rate; A. Stronger speech (online audience): beta, p | 0.03, 0.497 | `results/magnitude/effects.csv` |
| Heart rate; A. Stronger speech (VR audience's mean rating): beta, p | 0.04, 0.408 | `results/magnitude/effects.csv` |
| Heart rate; B. Viewer rates the speech higher than others do: beta, p | 0.05, 0.080 | `results/magnitude/effects.csv` |
| Skin conductance responses; A. Stronger speech (online audience): beta, p | 0.04, 0.716 | `results/magnitude/effects.csv` |
| Skin conductance responses; A. Stronger speech (VR audience's mean rating): beta, p | 0.02, 0.792 | `results/magnitude/effects.csv` |
| Skin conductance responses; B. Viewer rates the speech higher than others do: beta, p | -0.02, 0.615 | `results/magnitude/effects.csv` |
| Looking away from the speaker; A. Stronger speech (online audience): beta, p | -0.01, 0.839 | `results/magnitude/effects.csv` |
| Looking away from the speaker; A. Stronger speech (VR audience's mean rating): beta, p | -0.04, 0.486 | `results/magnitude/effects.csv` |
| Looking away from the speaker; B. Viewer rates the speech higher than others do: beta, p | -0.11, 0.025 | `results/magnitude/effects.csv` |

## Change over the minute (first to last third)

| Result | Value | Source |
|---|---|---|
| Pupil size: change in within-viewer SD, p | 0.04, 0.651 | `results/magnitude/change_over_minute.csv` |
| Blink rate: change in within-viewer SD, p | 0.00, 0.969 | `results/magnitude/change_over_minute.csv` |
| Heart rate: change in within-viewer SD, p | -0.00, 0.982 | `results/magnitude/change_over_minute.csv` |
| Skin conductance responses: change in within-viewer SD, p | -0.10, 0.438 | `results/magnitude/change_over_minute.csv` |
| Looking away from the speaker: change in within-viewer SD, p | 0.29, 0.007 | `results/magnitude/change_over_minute.csv` |

## Change over the session (first to last talk)

| Result | Value | Source |
|---|---|---|
| Engagement rating (1–5) | 0.476, p = < .001 | `results/session/effects.csv` |
| Valid eye tracking (share of speech) | -0.123, p = < .001 | `results/session/effects.csv` |
| Blinks per minute | 6.028, p = < .001 | `results/session/effects.csv` |
| Pupil size (z) | -0.218, p = 0.053 | `results/session/effects.csv` |
| Looking away (share of speech) | 0.018, p = 0.101 | `results/session/effects.csv` |
| Gaze distance from speaker (°) | 0.415, p = 0.220 | `results/session/effects.csv` |
| Heart rate (BPM) | 0.739, p = 0.288 | `results/session/effects.csv` |
| Skin conductance responses per minute | 0.358, p = 0.284 | `results/session/effects.csv` |
| Skin conductance level (z) | 0.175, p = 0.509 | `results/session/effects.csv` |
| Gaze alignment (speech-specific ISC) | -0.040, p = 0.003 | `results/session/effects.csv` |
| Pupil alignment (speech-specific ISC) | -0.044, p = 0.078 | `results/session/effects.csv` |
| Heart rate alignment (speech-specific ISC) | 0.014, p = 0.519 | `results/session/effects.csv` |
| Skin conductance alignment (speech-specific ISC) | 0.025, p = 0.295 | `results/session/effects.csv` |

## Range across 10 variants of the analysis

| Result | Value | Source |
|---|---|---|
| Gaze: d | 2.18 to 2.36 | `results/sensitivity/key_results.csv` |
| Pupil size: d | 1.08 to 1.36 | `results/sensitivity/key_results.csv` |
| Heart rate: d | 1.25 to 1.49 | `results/sensitivity/key_results.csv` |
| Skin conductance: d | 0.06 to 0.19 | `results/sensitivity/key_results.csv` |
| Composite with online rating: r | 0.01 to 0.11 | `results/sensitivity/key_results.csv` |
| Gaze with motion expressiveness: r | 0.69 to 0.72 | `results/sensitivity/key_results.csv` |
| Gaze with nonverbal-only rating: r | 0.66 to 0.67 | `results/sensitivity/key_results.csv` |

## Gaze by availability of the software's speaker record

| Result | Value | Source |
|---|---|---|
| software record missing or low (11 talks): same, different, d | 0.12, -0.00, 1.72 | `results/gaze/software_record_check.csv` |
| software record present (17 talks): same, different, d | 0.21, -0.00, 2.45 | `results/gaze/software_record_check.csv` |
| Motion expressiveness: r with group held constant | 0.69 | `results/gaze/software_record_check.csv` |
| Online rating, nonverbal only: r with group held constant | 0.66 | `results/gaze/software_record_check.csv` |
