# data/

Data flow through numbered stages. A script numbered `0k_` writes only to stage `0k` (analyses write to `results/`).

| Stage | Content | In git |
|---|---|---|
| raw data (outside the repository; path in `scripts/config.py`) | raw recordings: one folder per viewer with the sensor files, rating files and session log for each talk, and the questionnaire export (see `DATA_LOCATION.md`) | no |
| `01_processed_data/` | cleaned per-viewer, per-stimulus signals (GSR, PPG/HR, pupil) and ratings | no |
| `02_analysis_dataset/` | de-identified analysis tables: viewer × stimulus time series and features, `ratings_long`, questionnaire scores, stimulus table, exclusion log | **yes** |

The tables in `02_analysis_dataset/` and all their columns are described in `02_analysis_dataset/CODEBOOK.md`.

Rule for `02_analysis_dataset/`: only `AUDxxx` and `SUBxxx_SPEECHyyy` IDs, no names, dates of birth, timestamps of day, or free text.
