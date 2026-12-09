"""Post-session questionnaire: one row per viewer with age, gender, simulator sickness and spatial presence.

Input:  <raw data>/00_QualtricsData/VR_Audience_Study_November+30,+2025_12.33.csv
        (Qualtrics export: two header rows; three summary rows without ID appended at the end)
Output: data/01_processed_data/questionnaires.csv

Sickness: 9 symptoms (general discomfort ... vertigo), 1-4. Presence: 5 items, 1 (strongly disagree) - 5.
Gender: Qualtrics codes 1 = man, 2 = woman, 3 = non-binary (labels confirmed by the PI, 2026-11-14;
they are not in the export).
"""
import numpy as np
import pandas as pd

import config

SRC = config.RAW / "00_QualtricsData" / "VR_Audience_Study_November+30,+2025_12.33.csv"
SICKNESS = {f"Virtual Sickness_{i}": f"sick_{n}" for i, n in enumerate(
    ["discomfort", "fatigue", "eyestrain", "focusing", "headache", "head_fullness",
     "blurred_vision", "dizzy", "vertigo"], start=1)}
PRESENCE = {f"Spatial Presence_{i}": f"presence_{n}" for i, n in enumerate(
    ["transported", "three_dimensional", "proportions", "move_freely", "physically_present"], start=1)}

q = pd.read_csv(SRC, skiprows=[1, 2])                      # drop question-text and ImportId rows
q = q[q["Participant ID"].notna()].copy()                  # drop appended summary rows (no ID)
q["Participant ID"] = q["Participant ID"].replace({"1": "AUD001"})   # AUD001 was entered as "1"
q = q.rename(columns={"Participant ID": "viewer", "Age": "age", "Gender": "gender_code", **SICKNESS, **PRESENCE})
q.insert(list(q.columns).index("gender_code") + 1, "gender", q.gender_code.map({1: "man", 2: "woman", 3: "non-binary"}))

q["age"] = pd.to_numeric(q.age, errors="coerce")
q.loc[~q.age.between(16, 80), "age"] = np.nan              # one entry of "2" (typo)
q["sickness_mean"] = q[list(SICKNESS.values())].mean(axis=1)
q["presence_mean"] = q[list(PRESENCE.values())].mean(axis=1)

expected = {f"AUD{i:03d}" for i in range(1, 81)}
assert set(q.viewer) == expected and q.viewer.is_unique, set(q.viewer) ^ expected
assert q[list(SICKNESS.values())].stack().between(1, 4).all()
assert q[list(PRESENCE.values())].stack().between(1, 5).all()

q = q.sort_values("viewer")
q.to_csv(config.PROCESSED / "questionnaires.csv", index=False)
print(f"{len(q)} viewers; age known for {q.age.notna().sum()} (M = {q.age.mean():.1f}, range {q.age.min():.0f}-{q.age.max():.0f}); "
      f"gender codes {q.gender_code.value_counts(dropna=False).to_dict()}")
print(q[["sickness_mean", "presence_mean"]].describe().round(2).to_string())
