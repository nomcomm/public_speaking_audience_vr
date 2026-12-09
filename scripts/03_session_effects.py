"""Changes over the session: does anything drift from the first to the fourteenth speech?

Speech order was random per viewer, so trial position is unrelated to which speech is shown. Each measure
is regressed on trial position with speech as a fixed effect, after removing each viewer's mean; standard
errors are clustered by viewer. Reported: change per trial, the implied change from the first to the last
trial, and that change in units of the within-viewer SD.

Inputs:  data/02_analysis_dataset/*_trials.csv, ratings.csv, results/strength/trial_isc.csv
Outputs: results/session/  effects.csv, by_position.csv, report.md, fig_session.png
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

import config
from isc_tools import CHANNELS, LABEL

OUT = config.RESULTS / "session"
OUT.mkdir(parents=True, exist_ok=True)


def table(name, usable=True):
    t = pd.read_csv(config.ANALYSIS / f"{name}_trials.csv")
    return t[t[f"{name}_usable"] & t[f"{name}_viewer_usable"]] if usable else t


pos = pd.read_csv(config.ANALYSIS / "trials.csv")[["viewer", "stimulus_id", "trial_position"]]
isc = pd.read_csv(config.RESULTS / "strength" / "trial_isc.csv").merge(pos, on=["viewer", "stimulus_id"])
MEASURES = [
    ("Engagement rating (1–5)", pd.read_csv(config.ANALYSIS / "ratings.csv"), config.PRIMARY_RATING),
    ("Valid eye tracking (share of speech)", table("gaze", False), "gaze_valid_share"),
    ("Blinks per minute", table("pupil"), "blinks_per_min"),
    ("Pupil size (z)", table("pupil"), "pupil_mean_z"),
    ("Looking away (share of speech)", table("gaze"), "looking_away"),
    ("Gaze distance from speaker (°)", table("gaze"), "gaze_dist_mean"),
    ("Heart rate (BPM)", table("hr"), "hr_mean"),
    ("Skin conductance responses per minute", table("gsr"), "scr_per_min"),
    ("Skin conductance level (z)", table("gsr"), "gsr_level_mean_z"),
] + [(f"{LABEL[c]} alignment (speech-specific ISC)", isc[isc.channel == c], "isc") for c in CHANNELS]

rows, curves = [], {}
for label, d, col in MEASURES:
    d = d.dropna(subset=[col]).copy()
    d["y"] = d[col] - d.groupby("viewer")[col].transform("mean")
    d["p"] = d.trial_position - d.groupby("viewer").trial_position.transform("mean")
    fit = smf.ols("y ~ p + C(stimulus_id)", d).fit(cov_type="cluster", cov_kwds={"groups": d.viewer})
    b, (lo, hi) = fit.params["p"], fit.conf_int().loc["p"]
    sd = d.y.std()
    rows.append(dict(measure=label, mean=d[col].mean(), per_trial=b, first_to_last=13 * b, ci_low=13 * lo, ci_high=13 * hi,
                     in_within_viewer_sd=13 * b / sd, p=fit.pvalues["p"], n_trials=len(d), n_viewers=d.viewer.nunique()))
    curves[label] = (d.assign(v=d.y + d[col].mean()).groupby("trial_position").v.agg(["mean", "sem"]))
eff = pd.DataFrame(rows)
eff.round(4).to_csv(OUT / "effects.csv", index=False)
pd.concat({k: v for k, v in curves.items()}, names=["measure"]).round(4).to_csv(OUT / "by_position.csv")

show = ["Engagement rating (1–5)", "Valid eye tracking (share of speech)", "Blinks per minute", "Pupil size (z)",
        "Looking away (share of speech)", "Heart rate (BPM)", "Skin conductance responses per minute", "Gaze alignment (speech-specific ISC)"]
fig, ax = plt.subplots(2, 4, figsize=(15, 6.5), sharex=True)
for a, label in zip(ax.ravel(), show):
    c = curves[label]
    a.errorbar(c.index, c["mean"], yerr=c["sem"], marker="o", ms=4, lw=1.2, capsize=2, color="#2a6fbb")
    r = eff[eff.measure == label].iloc[0]
    a.set_title(f"{label}\nfirst to last: {r.first_to_last:+.2f} ({r.in_within_viewer_sd:+.2f} SD), p {'< .001' if r.p < .001 else f'= {r.p:.3f}'}", fontsize=9)
    a.spines[["top", "right"]].set_visible(False)
for a in ax[1]:
    a.set_xlabel("position of the speech in the session")
fig.suptitle("Changes over the session (viewer means removed; mean ± SE)", fontsize=12)
fig.tight_layout()
fig.savefig(OUT / "fig_session.png", dpi=120)

fp = lambda p: "< .001" if p < .001 else f"{p:.3f}"
report = f"""# Changes over the session

Written by `scripts/03_session_effects.py`. Each viewer saw 14 speeches in random order. Change from the first to the last speech, estimated within viewers with speech held constant; standard errors clustered by viewer.

| Measure | Mean | Change, first to last [95% CI] | In within-viewer SDs | p | Trials | Viewers |
|---|---|---|---|---|---|---|
{chr(10).join(f'| {r.measure} | {r["mean"]:.3f} | {r.first_to_last:+.3f} [{r.ci_low:+.3f}, {r.ci_high:+.3f}] | {r.in_within_viewer_sd:+.2f} | {fp(r.p)} | {r.n_trials} | {r.n_viewers} |' for _, r in eff.iterrows())}
"""
(OUT / "report.md").write_text(report)
print(report)
