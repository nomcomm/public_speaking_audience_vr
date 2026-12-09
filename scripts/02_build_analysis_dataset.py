"""De-identified analysis tables (in git) from the processed tables (local only).

Removes session dates, clock/unix times, checksums and file paths. Age and gender are shared as totals
for the sample (sample.csv), not per viewer.
Signal tables carry viewer and speech IDs only and are copied as they are.

Inputs:  data/01_processed_data/{trial_manifest, ratings, questionnaires}.csv and the signal tables
Outputs: data/02_analysis_dataset/{trials, ratings, questionnaires, sample}.csv
         data/02_analysis_dataset/{gaze, pupil, hr, gsr}_trials.csv     trial-level quality and measures
         data/02_analysis_dataset/timeseries/{gaze_yaw, gaze_pitch, gaze_dist, pupil_z, hr_bpm,
                                              gsr_phasic_z, gsr_level_z}.csv   10 Hz, one row per trial
"""
import shutil

import pandas as pd

import config

m = pd.read_csv(config.PROCESSED / "trial_manifest.csv")
trial_cols = ["viewer", "stimulus_id", "list", "trial_position", "viewer_status", "has_physio", "has_rating",
              "physio_start_rel_onset_s", "physio_end_rel_onset_s", "physio_fs_median", "physio_max_gap_s",
              "et_n_samples", "gsr_raw_sd", *[c for c in m.columns if c.startswith("flag_")],
              "physio_usable", "physio_exclusion_reason"]
m[trial_cols].to_csv(config.ANALYSIS / "trials.csv", index=False)

r = pd.read_csv(config.PROCESSED / "ratings.csv")
r.to_csv(config.ANALYSIS / "ratings.csv", index=False)

q = pd.read_csv(config.PROCESSED / "questionnaires.csv")
sample = ([("viewers", len(q))]
          + [(f"gender: {k}", int(n)) for k, n in q.gender.fillna("not reported").value_counts().items()]
          + [("age: viewers with age recorded", int(q.age.notna().sum())), ("age: mean", round(q.age.mean(), 2)),
             ("age: SD", round(q.age.std(), 2)), ("age: youngest", int(q.age.min())), ("age: oldest", int(q.age.max()))])
pd.DataFrame([(m, str(v)) for m, v in sample], columns=["measure", "value"]).to_csv(config.ANALYSIS / "sample.csv", index=False)
q = q.drop(columns=["age", "gender_code", "gender"])
q.to_csv(config.ANALYSIS / "questionnaires.csv", index=False)

# signals: trial-level measures and 10 Hz time series (IDs only, no dates or times of day)
(config.ANALYSIS / "timeseries").mkdir(exist_ok=True)
for name in ("gaze_trials", "pupil_trials", "hr_trials", "gsr_trials"):
    shutil.copy(config.PROCESSED / f"{name}.csv", config.ANALYSIS / f"{name}.csv")
for name in ("gaze_yaw", "gaze_pitch", "gaze_dist", "pupil_z", "hr_bpm", "gsr_phasic_z", "gsr_level_z"):
    shutil.copy(config.PROCESSED / f"{name}.csv", config.ANALYSIS / "timeseries" / f"{name}.csv")

print(f"trials {m.shape[0]}, ratings {r.shape[0]}, questionnaires {q.shape[0]} -> {config.ANALYSIS}")
