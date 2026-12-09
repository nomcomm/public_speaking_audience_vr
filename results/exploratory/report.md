# Exploratory analyses

Written by `scripts/03_exploratory.py`. Not hypothesis tests: no correction for multiple comparisons; r with 95% CI; list held constant; 27–28 speeches (|r| ≥ .38 corresponds to p < .05).

## 1. Time windows
Speech-specific ISC and looking away in three equal windows. "Mean" is the size of the measure in that window; "r with whole speech" shows whether the window ranks speeches like the full 5–60 s.

| Measure | Window | Mean | r with whole speech | r with online strength [95% CI] | p |
|---|---|---|---|---|---|
| Gaze ISC | 5–23 s | 0.207 | 0.82 | 0.36 [-0.03, 0.66] | 0.069 |
| Gaze ISC | 23–42 s | 0.176 | 0.92 | 0.47 [0.10, 0.72] | 0.016 |
| Gaze ISC | 42–60 s | 0.171 | 0.87 | 0.42 [0.04, 0.69] | 0.033 |
| Pupil ISC | 5–23 s | 0.144 | 0.74 | 0.10 [-0.30, 0.47] | 0.621 |
| Pupil ISC | 23–42 s | 0.065 | 0.79 | -0.05 [-0.43, 0.35] | 0.819 |
| Pupil ISC | 42–60 s | 0.038 | 0.05 | -0.04 [-0.42, 0.36] | 0.864 |
| Heart rate ISC | 5–23 s | 0.090 | 0.76 | 0.05 [-0.34, 0.43] | 0.796 |
| Heart rate ISC | 23–42 s | 0.089 | 0.73 | -0.35 [-0.65, 0.05] | 0.081 |
| Heart rate ISC | 42–60 s | 0.061 | 0.28 | -0.01 [-0.40, 0.38] | 0.965 |
| Skin conductance ISC | 5–23 s | 0.007 | 0.58 | 0.06 [-0.34, 0.43] | 0.782 |
| Skin conductance ISC | 23–42 s | -0.009 | 0.66 | -0.54 [-0.77, -0.19] | 0.004 |
| Skin conductance ISC | 42–60 s | 0.021 | 0.22 | 0.20 [-0.20, 0.55] | 0.316 |
| Looking away | 5–23 s | 0.067 | 0.72 | -0.00 [-0.39, 0.39] | 0.996 |
| Looking away | 23–42 s | 0.082 | 0.93 | 0.04 [-0.35, 0.42] | 0.831 |
| Looking away | 42–60 s | 0.090 | 0.77 | -0.18 [-0.53, 0.22] | 0.367 |

Benchmark: mean moment-to-moment engagement of the online audiences (CRM) in the same windows against the VR audience's final rating of the speech.

| Online audience | Window | r with VR audience rating [95% CI] | p |
|---|---|---|---|
| audiovisual | 0–5 s | 0.24 [-0.15, 0.57] | 0.218 |
| audiovisual | 5–23 s | 0.83 [0.66, 0.92] | < .001 |
| audiovisual | 23–42 s | 0.81 [0.62, 0.91] | < .001 |
| audiovisual | 42–60 s | 0.86 [0.71, 0.93] | < .001 |
| nonverbal only | 0–5 s | 0.29 [-0.10, 0.60] | 0.144 |
| nonverbal only | 5–23 s | 0.56 [0.23, 0.78] | 0.002 |
| nonverbal only | 23–42 s | 0.58 [0.26, 0.79] | 0.001 |
| nonverbal only | 42–60 s | 0.51 [0.16, 0.74] | 0.007 |

## 2. Speaker features

| Feature | Outcome | r [95% CI] | p | n |
|---|---|---|---|---|
| Motion expressiveness | VR audience rating | 0.50 [0.14, 0.74] | 0.010 | 27 |
| Motion expressiveness | Online rating, audiovisual | 0.37 [-0.03, 0.67] | 0.067 | 26 |
| Motion expressiveness | Online rating, nonverbal only | 0.67 [0.38, 0.84] | < .001 | 27 |
| Motion expressiveness | Gaze ISC | 0.70 [0.42, 0.85] | < .001 | 27 |
| Motion expressiveness | Pupil ISC | -0.15 [-0.50, 0.26] | 0.476 | 27 |
| Motion expressiveness | Heart rate ISC | -0.07 [-0.45, 0.32] | 0.727 | 27 |
| Motion expressiveness | Skin conductance ISC | -0.42 [-0.69, -0.04] | 0.033 | 27 |
| Motion expressiveness | Looking away | -0.12 [-0.48, 0.28] | 0.569 | 27 |
| Speaking rate (words per minute) | VR audience rating | 0.66 [0.38, 0.83] | < .001 | 28 |
| Speaking rate (words per minute) | Online rating, audiovisual | 0.59 [0.26, 0.79] | 0.002 | 27 |
| Speaking rate (words per minute) | Online rating, nonverbal only | 0.39 [0.01, 0.67] | 0.044 | 28 |
| Speaking rate (words per minute) | Gaze ISC | 0.28 [-0.12, 0.59] | 0.164 | 28 |
| Speaking rate (words per minute) | Pupil ISC | -0.08 [-0.45, 0.31] | 0.689 | 28 |
| Speaking rate (words per minute) | Heart rate ISC | 0.01 [-0.37, 0.39] | 0.944 | 28 |
| Speaking rate (words per minute) | Skin conductance ISC | -0.26 [-0.59, 0.13] | 0.182 | 28 |
| Speaking rate (words per minute) | Looking away | 0.05 [-0.33, 0.43] | 0.786 | 28 |
| Vocal arousal | VR audience rating | 0.59 [0.27, 0.79] | 0.001 | 28 |
| Vocal arousal | Online rating, audiovisual | 0.49 [0.13, 0.74] | 0.011 | 27 |
| Vocal arousal | Online rating, nonverbal only | 0.55 [0.21, 0.77] | 0.003 | 28 |
| Vocal arousal | Gaze ISC | 0.33 [-0.06, 0.63] | 0.092 | 28 |
| Vocal arousal | Pupil ISC | -0.19 [-0.53, 0.20] | 0.335 | 28 |
| Vocal arousal | Heart rate ISC | -0.42 [-0.69, -0.05] | 0.028 | 28 |
| Vocal arousal | Skin conductance ISC | -0.23 [-0.56, 0.17] | 0.252 | 28 |
| Vocal arousal | Looking away | 0.08 [-0.31, 0.45] | 0.678 | 28 |

Gaze ISC on online strength and motion expressiveness together (standardized, list held constant, n = 26): strength β = 0.45 [0.14, 0.75], p = 0.006; motion expressiveness β = 0.52 [0.24, 0.80], p = < .001.

## 3. The nonverbal part of strength
"Nonverbal-only rating": engagement in the online audience that saw the silent animation. "What the audiovisual rating adds": the part of the audiovisual rating not predicted by the nonverbal-only rating.

| Part of strength | Outcome | r [95% CI] | p | n |
|---|---|---|---|---|
| Nonverbal-only rating | VR audience rating | 0.64 [0.34, 0.83] | < .001 | 27 |
| Nonverbal-only rating | Gaze ISC | 0.66 [0.36, 0.83] | < .001 | 27 |
| Nonverbal-only rating | Pupil ISC | -0.09 [-0.46, 0.30] | 0.646 | 27 |
| Nonverbal-only rating | Heart rate ISC | -0.17 [-0.52, 0.23] | 0.406 | 27 |
| Nonverbal-only rating | Skin conductance ISC | -0.31 [-0.62, 0.09] | 0.121 | 27 |
| Nonverbal-only rating | Looking away | -0.22 [-0.56, 0.18] | 0.274 | 27 |
| What the audiovisual rating adds | VR audience rating | 0.65 [0.35, 0.83] | < .001 | 27 |
| What the audiovisual rating adds | Gaze ISC | 0.18 [-0.22, 0.53] | 0.379 | 27 |
| What the audiovisual rating adds | Pupil ISC | 0.09 [-0.31, 0.46] | 0.656 | 27 |
| What the audiovisual rating adds | Heart rate ISC | 0.03 [-0.36, 0.41] | 0.893 | 27 |
| What the audiovisual rating adds | Skin conductance ISC | -0.13 [-0.50, 0.27] | 0.512 | 27 |
| What the audiovisual rating adds | Looking away | 0.07 [-0.32, 0.45] | 0.720 | 27 |

## 4. Gaze alignment, by list

| Predictor of gaze ISC | Both lists, r [95% CI] | p | List A | List B |
|---|---|---|---|---|
| Online rating, nonverbal only | 0.66 [0.37, 0.83] | < .001 | 0.75 (n = 14) | 0.57 (n = 14) |
| Motion expressiveness | 0.70 [0.42, 0.85] | < .001 | 0.85 (n = 14) | 0.52 (n = 13) |
| Online rating, audiovisual | 0.47 [0.11, 0.73] | 0.015 | 0.90 (n = 13) | 0.06 (n = 14) |
| VR audience rating | 0.55 [0.21, 0.77] | 0.003 | 0.79 (n = 14) | 0.31 (n = 14) |
