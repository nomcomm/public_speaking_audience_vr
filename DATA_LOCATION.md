# Data: what is shared and what is not

## In this repository

`data/02_analysis_dataset/` holds the de-identified tables that all analyses start from: ratings, questionnaire scores, totals for age and gender, quality measures for every recording, and 10 Hz time series of gaze, pupil size, heart rate and skin conductance for every viewer and talk. Viewers appear only as `AUDxxx`, talks only as `SUBxxx_SPEECHyyy`. The tables contain no names, no dates or times of day, and no free text. `data/02_analysis_dataset/CODEBOOK.md` describes every table and column.

`results/` holds every table, figure and report that the scripts write from these tables.

## Not in this repository

| Data | Why not | Access |
|---|---|---|
| Raw recordings of the viewers (eye tracker and sensor files, session logs) and the questionnaire export | they carry session dates and times of day | from the corresponding author on reasonable request, subject to ethics approval |
| Cleaned per-viewer signals (`data/01_processed_data/`, written by the `01_*` scripts) | same reason | same |
| The talks (motion capture, audio, rendered videos) | the speakers can be identified from voice and content | same |

The `01_*` and `02_*` scripts document how the shared tables were made from the raw recordings. They read the raw recordings from a folder outside the repository (set in `scripts/config.py`) and cannot be run without them.

## Talk-level measures from other studies

`stimuli.csv` joins measures of the 28 talks that come from earlier studies of the same talks:

- **Speaker study** (motion capture and voice recordings of the speakers): expressiveness of movement, openness of posture, speaking rate, vocal measures. Only measures of the delivery are included, nothing about the speakers as persons. Lim, S., Schmälzle, R., & Bente, G. (2026). *Scientific Reports, 16*, 7633. https://doi.org/10.1038/s41598-026-38915-8
- **Online ratings** of the re-animated talks, with sound and as silent animations, including continuous ratings. Schmälzle, R., Du, Y., Lim, S., & Bente, G. (2026). *Communication and Change, 2*, 23. https://doi.org/10.1007/s44382-026-00045-0

## Identifiers

Viewers: `AUD001` to `AUD080`. Talks: `SUBxxx_SPEECHyyy` (speaker number and talk number in the speaker study). The 28 talks form two sets (`list` A and B) of 14; each viewer saw one set.
