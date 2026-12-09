# scripts/

The analysis pipeline, numbered in run order: `01_*` raw → `data/01_processed_data` (local), `02_*` → de-identified `data/02_analysis_dataset` (in git), `03_*` analyses → `results/`. Shared settings in `config.py`.

| Script | Does | Status |
|---|---|---|
| `01_build_trial_manifest.py` | one row per viewer × speech: files, checksums, speech onset, physio timing re onset, file-level flags | done |
| `01_extract_ratings.py` | 12 ratings per trial (EEG-study item names) | done |
| `01_clean_questionnaires.py` | age, gender, simulator sickness, presence | done |
| `01_preprocess_gaze.py` | gaze direction at 10 Hz from head and eye angles; distance from the audience-median gaze; looking away; validity report in `results/gaze/` | done |
| `01_preprocess_pupil.py` | cleaned pupil at 10 Hz (dropouts, speed outliers, blink padding, blink-length gaps interpolated), z-scored within viewer; blink rate, level, change from baseline; quality report in `results/pupil/` | done |
| `01_preprocess_ppg.py` | heart rate at 10 Hz from the finger PPG (pulse peaks by local prominence, beat-interval checks); checked against the headset's heart-rate sensor; report in `results/hr/` | done |
| `01_preprocess_gsr.py` | skin conductance: phasic component (0.05 Hz high-pass) and level at 10 Hz, scaled within viewer; signal checks, polarity check, responses per minute; report in `results/gsr/` | done |
| `physio_log.py` | shared reader for the IOM sensor files and common time base | helper |
| `vizard_log.py` | shared reader for the Vizard/SightLab trial logs (by position) | helper |
| `02_build_stimulus_table.py` | speech-level table linking measures of the delivery from the speaker study and the online ratings (CRM) | done |
| `02_build_analysis_dataset.py` | de-identified trials, ratings, questionnaires (age and gender as totals for the sample), and the four channels' trial tables and time series | done |
| `03_ratings_and_immersion.py` | rating reliability, variance sources, item structure, agreement with other audiences, immersion | done |
| `03_isc.py` | H1: same-speech vs different-speech similarity per channel, label permutation test, per-list replication, decoding of the speech, pupil adjusted for gaze; results and figure in `results/isc/` | done |
| `03_strength.py` | H2: speech-specific ISC per trial, split-audience reliability of every speech-level measure, the two planned tests (alignment composite; looking away), per-channel and secondary analyses; results and figure in `results/strength/` | done |
| `03_magnitude.py` | exploratory: size of the response (pupil, blinks, heart rate, skin conductance responses, looking away) against strength, against the viewer's own rating, and over the minute; `results/magnitude/` | done |
| `03_sensitivity.py` | reruns the key results with one analytic decision changed at a time (window, exclusion threshold, sample, without SUB071, pupil interpolation, pulse-peak criterion); `results/sensitivity/` | done |
| `03_descriptives.py` | Table 1 (talk-level means, SDs, correlations) and viewers/trials per channel; `results/descriptives/` | done |
| `03_session_effects.py` | changes from the first to the last speech of a session, per measure; `results/session/` | done |
| `03_figures_speeches.py` | one page per speech with all channels from −5 to 60 s, and an overview of all speeches; `results/speeches/` | done |
| `03_figures_gaze.py` | what gaze alignment looks like: viewers' gaze in the most and least aligned speech, and gaze alignment against speaker motion and ratings; `results/exploratory/fig_gaze_explained.png` | done |
| `03_gaze_validation.py` | repeats the main gaze results separately for talks with and without the software's own record of gaze on the speaker; `results/gaze/software_record_check.*` | done |
| `04_key_results.py` | one table of the key results, each with the file it is read from; `results/key_results.md` | done |
| `fig_style.py` | shared look of the figures (colors, type, panel letters) | helper |
| `05_figure2.py`, `05_figure3.py`, `05_figure4.py` | Figures 2 to 4, one script each; `results/figures/` | done |
| `06_supplement.py` | supplementary figures (gaze by software record, skin conductance around talk onset and over the session, identification matrices for every measure and the combinations, alignment of every measure against movement and ratings, session course), one figure per talk, and one table with a row per talk; `results/supplement/` | done |
| `run_analysis.py` | runs all `03_*` to `06_*` scripts in order from the de-identified tables (about 7 minutes); `--with-preprocessing` also runs `01_*` and `02_*`, which need the raw recordings | run command |
| `isc_tools.py` | shared loading, ISC and statistics functions | helper |
| `03_exploratory.py` | exploratory section: three time windows with the online CRM benchmark, speaker features, the nonverbal part of strength, gaze relations per list; results and figure in `results/exploratory/` | done |

## Reproducing the results

From this folder: `python run_analysis.py`. It rewrites everything in `results/` from `data/02_analysis_dataset/`. Random numbers use a fixed seed, so the output is identical to the stored files (checked in an empty copy of the repository with the library versions in `requirements.txt`). `results/key_results.md` lists the key results with their source files.

Three kinds of stored results cannot be recomputed without the raw recordings, which are not shared: the preprocessing reports and time courses written by the `01_*` scripts (`results/gaze`, `pupil`, `hr`, `gsr`, including `gsr/sessions`), and the two rows of `results/sensitivity` that repeat the preprocessing. The stored versions are kept in that case.
