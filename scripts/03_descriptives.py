"""Descriptive tables: means, SDs and correlations of all study variables.

Table 1: talk-level variables (28 talks): ratings, speaker features, and the audience measures.
          Correlations hold list constant (the two sets of talks had different audiences); for the audience measures
          against ratings and speaker characteristics, the latter are standardized within list, as in the analyses.
Sample table: viewers and trials entering each channel, per list.

Inputs:  results/strength/speech_measures.csv, data/02_analysis_dataset
Outputs: results/descriptives/table1_talk_level.csv, table1_correlations.csv, sample_per_channel.csv, report.md
"""
import numpy as np
import pandas as pd

import config
from isc_tools import partial_r, z_in_list

OUT = config.RESULTS / "descriptives"
OUT.mkdir(parents=True, exist_ok=True)

sp = pd.read_csv(config.RESULTS / "strength" / "speech_measures.csv")
stim = pd.read_csv(config.ANALYSIS / "stimuli.csv")[["stimulus_id", "speaker_motion_expressiveness", "speaker_words_per_min", "speaker_vocal_arousal"]]
gaze = pd.read_csv(config.ANALYSIS / "gaze_trials.csv")
gaze = gaze[gaze.gaze_usable & gaze.gaze_viewer_usable]
d = sp.merge(stim, on="stimulus_id").merge(gaze.groupby("stimulus_id").looking_away.mean().rename("looking_away_share"), on="stimulus_id")
VARS = {"vr_engagement": "1. Engagement, VR audience (1–5)", "online_engagement_NVV": "2. Engagement, online, audiovisual (1–7)",
        "online_engagement_NV": "3. Engagement, online, nonverbal only (1–7)", "speaker_motion_expressiveness": "4. Motion expressiveness",
        "speaker_words_per_min": "5. Speaking rate (words per minute)", "speaker_vocal_arousal": "6. Vocal arousal",
        "isc_gaze": "7. Gaze alignment", "isc_pupil": "8. Pupil alignment", "isc_hr": "9. Heart rate alignment",
        "isc_gsr_phasic": "10. Skin conductance alignment", "looking_away_share": "11. Looking away (share of talk)"}
desc = pd.DataFrame([dict(variable=l, n=int(d[v].notna().sum()), mean=d[v].mean(), sd=d[v].std(), min=d[v].min(), max=d[v].max()) for v, l in VARS.items()])
keys = list(VARS)
corr = pd.DataFrame(np.nan, index=[VARS[k] for k in keys], columns=[str(i + 1) for i in range(len(keys))])
for i, a in enumerate(keys):
    for j, b in enumerate(keys[:i]):
        # audience measures (7-11) against ratings and speaker characteristics (1-6): as in the analyses, the
        # rating or characteristic is standardized within list; all pairs hold list constant
        corr.iloc[i, j] = partial_r(d.assign(x=z_in_list(d, b)), a, "x")["r"] if i >= 6 > j else partial_r(d, a, b)["r"]
desc.round(3).to_csv(OUT / "table1_talk_level.csv", index=False)
corr.round(2).to_csv(OUT / "table1_correlations.csv")

rows = []
for table, label in [("gaze", "Gaze"), ("pupil", "Pupil"), ("hr", "Heart rate"), ("gsr", "Skin conductance")]:
    t = pd.read_csv(config.ANALYSIS / f"{table}_trials.csv")
    u = t[t[f"{table}_usable"] & t[f"{table}_viewer_usable"]]
    for lst in ("A", "B"):
        g = u[u.list == lst]
        per = g.groupby("stimulus_id").size()
        rows.append(dict(channel=label, list=lst, trials_recorded=int((t.list == lst).sum()), trials_used=len(g), viewers=g.viewer.nunique(),
                         viewers_per_talk=f"{per.min()}–{per.max()}"))
sample = pd.DataFrame(rows)
sample.to_csv(OUT / "sample_per_channel.csv", index=False)

fmt = lambda v: "" if np.isnan(v) else f"{v:.2f}".replace("0.", ".").replace("-.", "−.")
report = f"""# Descriptive tables

Written by `scripts/03_descriptives.py`.

## Table 1. Talk-level variables (28 talks)
Alignment = same-talk minus different-talk similarity, averaged over viewers. Correlations hold list constant. For the audience measures (7–11) against ratings and speaker characteristics (1–6), the rating or characteristic is standardized within list, as in the analyses; with 28 talks |r| ≥ .38 corresponds to p < .05 (two-sided).

| Variable | n | M | SD | Min | Max |
|---|---|---|---|---|---|
{chr(10).join(f'| {r.variable} | {r.n} | {r["mean"]:.2f} | {r.sd:.2f} | {r["min"]:.2f} | {r["max"]:.2f} |' for _, r in desc.iterrows())}

| Variable | {' | '.join(corr.columns[:-1])} |
|---|{'---|' * (len(keys) - 1)}
{chr(10).join(f'| {idx} | ' + ' | '.join(fmt(v) for v in row.to_numpy()[:-1]) + ' |' for idx, row in corr.iterrows())}

## Viewers and trials per channel

| Channel | List | Trials recorded | Trials used | Viewers | Viewers per talk |
|---|---|---|---|---|---|
{chr(10).join(f'| {r.channel} | {r.list} | {r.trials_recorded} | {r.trials_used} | {r.viewers} | {r.viewers_per_talk} |' for r in sample.itertuples())}
"""
(OUT / "report.md").write_text(report)
print(report)
