# VR audience study — physiology, eye tracking, ratings

Code, de-identified data and results for a study of how an audience in virtual reality responds to public speaking performances.

**NSF Award 2302608** — Neurocognitive and behavioral constituents of nonverbal speaker-listener attunement during science communication (PI: Ralf Schmälzle, Michigan State University).

## What is here

| Folder | Content | In git |
|---|---|---|
| raw data | raw recordings, kept outside this repository (see `DATA_LOCATION.md`) | no |
| `data/01_processed_data/` | cleaned per-viewer, per-stimulus signals | no |
| `data/02_analysis_dataset/` | de-identified analysis tables (viewer × stimulus time series, features, ratings, questionnaires); columns described in `CODEBOOK.md` there | yes |
| `scripts/` | the pipeline, numbered in run order (`01_` → `02_` → `03_`); see `scripts/README.md` | yes |
| `results/` | figures, tables and statistics written by `scripts/03_*` | yes |

See `data/README.md` for the data stages.

## Study

Fall 2025, VR headset audience. Two stimulus lists × 14 avatar-rendered one-minute speeches = 28 stimuli (`SUBxxx_SPEECHyyy`). Measures: skin conductance, finger pulse (heart rate), eye tracking (gaze, pupil), per-speech ratings on 12 items (engagement, interest, enthusiasm, charisma, competency, nervousness, good speaker, interesting, informative, clear, credible, easy to follow), post-session questionnaire (spatial presence, simulator sickness; age and gender as totals for the sample).

## Running

```
pip install -r requirements.txt
python scripts/run_analysis.py
```

This reruns all analyses from the de-identified tables in `data/02_analysis_dataset/` and rewrites `results/` (about 7 minutes). The output is identical to the stored results. `results/key_results.md` lists the key results, each with the file it comes from. The `01_*` and `02_*` scripts turn raw recordings into the de-identified tables; they need the raw recordings, which are not shared.

## Data availability

The de-identified tables are in this repository. Raw recordings and the talks themselves are not shared, because viewers' sessions and speakers could be identified; `DATA_LOCATION.md` says what is held back and how to ask for it.

## License

Code (`scripts/`): MIT. Data, results and documentation: CC BY 4.0. See `LICENSE`.

## Citation

See `CITATION.cff`.

## Contact

Ralf Schmälzle, Department of Communication, Michigan State University.

---
2025–2026 | Schmälzle, Bartling, Lim, Bente
