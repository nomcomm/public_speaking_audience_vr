"""Ratings: one row per viewer x speech, 12 items (1-5), item names as in the EEG study's ratings table.

Input:  Evaluation_RaterID_<viewer>_StimulusID_<speech>.csv (one header row, one row of 12 values)
        data/01_processed_data/trial_manifest.csv (list, trial position, viewer status)
Output: data/01_processed_data/ratings.csv
Items are stored as given; `nervous` is not reverse-scored here (done where composites are built).
"""
import pandas as pd

import config

ITEMS = {  # Vizard item -> name used in 2026_NSFPS_audience_eeg_isc
    "Overall_Engagement": "engaging",
    "Overall_Interest": "interesting",
    "Speaker_Enthusiasm": "enthusiastic",
    "Speaker_Charisma": "charismatic",
    "Speaker_Competency": "competent",
    "Speaker_Nervous": "nervous",
    "Speaker_GoodPublicSpeaker": "good_speaker",
    "Speech_Interesting": "interesting_topic",
    "Speech_Informative": "informative",
    "Speech_Clear": "clear",
    "Speech_Credible": "credible",
    "Speech_EasyToFollow": "easy_to_follow",
}

manifest = pd.read_csv(config.PROCESSED / "trial_manifest.csv")
rows = []
for t in manifest[manifest.has_rating].itertuples():
    f = config.RAW / t.folder / f"Evaluation_RaterID_{t.viewer}_StimulusID_{t.stimulus_id}.csv"
    d = pd.read_csv(f)
    assert list(d.columns) == list(ITEMS) and len(d) == 1, f
    rows.append(dict(viewer=t.viewer, stimulus_id=t.stimulus_id, list=t.list, trial_position=t.trial_position,
                     viewer_status=t.viewer_status, **d.rename(columns=ITEMS).iloc[0].to_dict()))

r = pd.DataFrame(rows).sort_values(["viewer", "trial_position"])
items = list(ITEMS.values())
assert r[items].isin(range(1, 6)).all().all(), "rating outside 1-5"
assert not r.duplicated(["viewer", "stimulus_id"]).any()
r.to_csv(config.PROCESSED / "ratings.csv", index=False)

print(f"{len(r)} ratings from {r.viewer.nunique()} viewers on {r.stimulus_id.nunique()} speeches")
print("raters per speech:", r.groupby("stimulus_id").size().describe()[["min", "max"]].to_dict())
print(r[items].agg(["mean", "std"]).round(2).T.to_string())
