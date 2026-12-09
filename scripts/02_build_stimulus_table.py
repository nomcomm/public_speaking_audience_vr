"""Speech-level table for the 28 VR stimuli, linking measures of the talks from earlier studies.

Inputs (copies in the raw data folder config.RAW, see DATA_LOCATION.md):
  01_PART_A, 02_PART_B                           -> which speeches are in which list
  external/speaker_study/Aggregated_Combined.csv -> measures of the delivery (voice, speaking rate, movement)
  external/online_crm/*_crm_outcome_df.csv       -> online engagement (NV, NVV): overall mean and 2 Hz CRM time courses

Outputs (data/02_analysis_dataset/):
  stimuli.csv                  one row per speech
  online_crm_timecourses.csv   long format: speech x version (NV/NVV) x time (0-59.5 s)
"""
import pandas as pd

import config

# --- the 28 speeches and their list, from the rating files in the raw data
rows = []
for part, folder in config.PARTS.items():
    for f in folder.glob("*AUD*/Evaluation_*.csv"):
        rows.append((part, f.stem.split("StimulusID_")[1]))
lists = pd.DataFrame(rows, columns=["list", "stimulus_id"]).drop_duplicates()
assert lists.stimulus_id.is_unique and len(lists) == 28, lists.groupby("list").size()
stim = lists.sort_values(["list", "stimulus_id"]).reset_index(drop=True)

# --- speaker study: measures of the delivery only (nothing about the speaker as a person)
spk = pd.read_csv(config.EXTERNAL / "speaker_study" / "Aggregated_Combined.csv")
spk["stimulus_id"] = spk.Participant_Code + "_" + spk.Speech_Number
speaker_cols = {
    "arousal": "speaker_vocal_arousal",
    "dominance": "speaker_vocal_dominance",
    "valence": "speaker_vocal_valence",
    "WordsPerMin": "speaker_words_per_min",
    "expressiveness": "speaker_motion_expressiveness",
    "openness": "speaker_motion_openness",
}
spk = spk[["stimulus_id", *speaker_cols]].rename(columns=speaker_cols)
stim = stim.merge(spk, on="stimulus_id", how="left", validate="1:1")

# --- online audiences (Moment of Capture study): overall engagement and CRM time courses
crm_long = []
for version, fname in [("NV", "results_nonverbal_crm_outcome_df.csv"),
                       ("NVV", "results_verbal_nonverbal_crm_outcome_df.csv")]:
    d = pd.read_csv(config.EXTERNAL / "online_crm" / fname).rename(columns={"Unnamed: 0": "stimulus_id"})
    d["stimulus_id"] = d.stimulus_id.str.upper()
    stim = stim.merge(d[["stimulus_id", "overall_generalengagement_mean"]]
                      .rename(columns={"overall_generalengagement_mean": f"online_engagement_{version}"}),
                      on="stimulus_id", how="left", validate="1:1")
    tc = d[d.stimulus_id.isin(stim.stimulus_id)].melt(
        id_vars="stimulus_id", value_vars=[c for c in d.columns if c.startswith("CRM_")],
        var_name="time_s", value_name="crm_engagement")
    tc["time_s"] = tc.time_s.str.removeprefix("CRM_").astype(float)
    tc.insert(1, "version", version)
    crm_long.append(tc)

config.ANALYSIS.mkdir(parents=True, exist_ok=True)
stim.to_csv(config.ANALYSIS / "stimuli.csv", index=False)
pd.concat(crm_long).sort_values(["stimulus_id", "version", "time_s"]).to_csv(
    config.ANALYSIS / "online_crm_timecourses.csv", index=False)

print(stim.groupby("list").size().to_string())
print("missing values per column:")
print(stim.isna().sum()[lambda s: s > 0].to_string() or "none")
