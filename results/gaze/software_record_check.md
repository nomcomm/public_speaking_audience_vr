# Gaze results by availability of the software's speaker record

Written by `scripts/03_gaze_validation.py`. The software's record of gaze on the speaker is present for 17 talks and missing or low for 11. The gaze measures do not use it.

## Same talk vs different talks (gaze)

| Talks | n talks | Trials | Same talk | Different talks | Difference | d (viewers) | Viewers > 0 |
|---|---|---|---|---|---|---|---|
| software record missing or low | 11 | 397 | 0.122 | -0.001 | 0.123 | 1.72 | 97% |
| software record present | 17 | 607 | 0.208 | -0.003 | 0.211 | 2.45 | 100% |

## Gaze alignment across talks (list held constant)

| Predictor | n | r with group held constant | p | r within talks with record | r within talks without |
|---|---|---|---|---|---|
| Motion expressiveness | 27 | 0.69 | 0.0002 | 0.74 | 0.42 |
| Online rating, nonverbal only | 28 | 0.66 | 0.0003 | 0.68 | 0.66 |
