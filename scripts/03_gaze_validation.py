"""Do the gaze results depend on the talks for which the software registered gaze on the speaker?

SightLab's own record of gaze on the speaker object is available for 17 of the 28 talks (share of
flagged samples above config.SIGHTLAB_OK_SHARE); for the other 11 it is missing or low although viewers
look at the speaker. The gaze measures do not use this record. This check repeats the main gaze results
separately for the two groups of talks.

Inputs:  data/02_analysis_dataset/gaze_trials.csv, results/isc/trials.csv, results/strength/speech_measures.csv,
         data/02_analysis_dataset/stimuli.csv
Outputs: results/gaze/software_record_check.csv, software_record_check.md
"""
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

import config

OUT = config.RESULTS / "gaze"
g = pd.read_csv(config.ANALYSIS / "gaze_trials.csv")
share = g[g.gaze_usable & g.gaze_viewer_usable].groupby("stimulus_id").sightlab_on_speaker.mean()
registered = (share > config.SIGHTLAB_OK_SHARE).rename("registered")

t = pd.read_csv(config.RESULTS / "isc" / "trials.csv")
t = t[t.channel == "gaze"].join(registered, on="stimulus_id")
t["difference"] = t.isc - t.isc_mismatched
rows = []
for reg, d in t.groupby("registered"):
    v = d.groupby("viewer").difference.mean()
    rows.append(dict(group="software record present" if reg else "software record missing or low", talks=d.stimulus_id.nunique(),
                     trials=len(d), viewers=len(v), same_talk=d.isc.mean(), different_talks=d.isc_mismatched.mean(),
                     difference=d.difference.mean(), d=v.mean() / v.std(ddof=1), share_viewers_positive=(v > 0).mean()))
h1 = pd.DataFrame(rows)

sp = pd.read_csv(config.RESULTS / "strength" / "speech_measures.csv").join(registered, on="stimulus_id")
sp = sp.merge(pd.read_csv(config.ANALYSIS / "stimuli.csv")[["stimulus_id", "speaker_motion_expressiveness"]], on="stimulus_id")
sp["registered"] = sp.registered.astype(int)
rel = []
for label, x in [("Motion expressiveness", "speaker_motion_expressiveness"), ("Online rating, nonverbal only", "online_engagement_NV")]:
    d = sp.dropna(subset=[x, "isc_gaze"])
    f = smf.ols(f"isc_gaze ~ {x} + C(list) + registered", d).fit()
    tt, dof = f.tvalues[x], f.df_resid
    within = {k: stats.pearsonr(dd.isc_gaze, dd[x])[0] for k, dd in d.groupby("registered")}
    rel.append(dict(predictor=label, n=len(d), r_group_held_constant=tt / np.sqrt(tt ** 2 + dof), p=f.pvalues[x],
                    r_within_present=within[1], r_within_missing=within[0]))
rel = pd.DataFrame(rel)
pd.concat([h1.assign(table="same vs different talk"), rel.assign(table="gaze alignment across talks")]).round(4) \
    .to_csv(OUT / "software_record_check.csv", index=False)
report = f"""# Gaze results by availability of the software's speaker record

Written by `scripts/03_gaze_validation.py`. The software's record of gaze on the speaker is present for {int(registered.sum())} talks and missing or low for {int((~registered).sum())}. The gaze measures do not use it.

## Same talk vs different talks (gaze)

| Talks | n talks | Trials | Same talk | Different talks | Difference | d (viewers) | Viewers > 0 |
|---|---|---|---|---|---|---|---|
{chr(10).join(f"| {r.group} | {r.talks} | {r.trials} | {r.same_talk:.3f} | {r.different_talks:.3f} | {r.difference:.3f} | {r.d:.2f} | {r.share_viewers_positive:.0%} |" for r in h1.itertuples())}

## Gaze alignment across talks (list held constant)

| Predictor | n | r with group held constant | p | r within talks with record | r within talks without |
|---|---|---|---|---|---|
{chr(10).join(f"| {r.predictor} | {r.n} | {r.r_group_held_constant:.2f} | {r.p:.4f} | {r.r_within_present:.2f} | {r.r_within_missing:.2f} |" for r in rel.itertuples())}
"""
(OUT / "software_record_check.md").write_text(report)
print(report)
