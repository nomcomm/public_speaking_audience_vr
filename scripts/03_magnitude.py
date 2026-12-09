"""Exploratory: does the SIZE of the audience's bodily response carry the speech's strength?

H2 asked about alignment between viewers. Here the same question is asked of plain response size, for one
measure per system: pupil size, blink rate, heart rate, skin conductance responses, and gaze on the speaker.
Three questions per measure, the same for all:
  A  Between speeches: is the response larger (or smaller) for stronger speeches?
  B  Within a speech: does a viewer who rates the speech higher than others respond differently from them?
  C  Over the minute: does the response change from the first to the last third of the speech, and does
     that change depend on strength ("losing the audience")?
Exploratory; no correction for multiple comparisons; standardized effects with 95% CIs.
Measures are viewer-centered (each viewer's own mean removed); trial position is a covariate.

Inputs:  data/02_analysis_dataset (trial tables, time series, ratings), results/strength/speech_measures.csv
Outputs: results/magnitude/  effects.csv, change_over_minute.csv, tertile_timecourses.csv, report.md, fig_magnitude.png
"""
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

import config

warnings.filterwarnings("ignore")
OUT = config.RESULTS / "magnitude"
OUT.mkdir(parents=True, exist_ok=True)
EDGES = np.linspace(config.WINDOW_S[0], config.WINDOW_S[1], 4)
KEYS = ["viewer", "stimulus_id"]


def table(name):
    t = pd.read_csv(config.ANALYSIS / f"{name}_trials.csv")
    return t[t[f"{name}_usable"] & t[f"{name}_viewer_usable"]]


def series(name, usable):
    d = pd.read_csv(config.ANALYSIS / "timeseries" / f"{name}.csv").merge(usable[KEYS], on=KEYS)
    cols = [c for c in d.columns if c.startswith("t")]
    return d[KEYS], d[cols].to_numpy(), np.array([float(c[1:]) for c in cols])


def windows(keys, x, t, fn=np.nanmean):
    out = keys.copy()
    for w, (a, b) in enumerate(zip(EDGES[:-1], EDGES[1:]), 1):
        out[f"w{w}"] = fn(x[:, (t >= a) & (t < b)], 1)
    out["level"] = fn(x[:, (t >= EDGES[0]) & (t < EDGES[-1])], 1)
    return out


gaze_t, pupil_t, hr_t, gsr_t = table("gaze"), table("pupil"), table("hr"), table("gsr")
k, x, t = series("pupil_z", pupil_t); pupil = windows(k, x, t)
k, x, t = series("hr_bpm", hr_t); hr = windows(k, x, t)
k, x, t = series("gaze_dist", gaze_t)
away = windows(k, np.where(np.isfinite(x), (x > config.GAZE_AWAY_DEG).astype(float), np.nan), t)
blink = pupil_t[KEYS + ["blinks_w1", "blinks_w2", "blinks_w3", "blinks_per_min"]].rename(
    columns={"blinks_w1": "w1", "blinks_w2": "w2", "blinks_w3": "w3", "blinks_per_min": "level"})
k, x, t = series("gsr_phasic_z", gsr_t)                                   # responses: mean of the rising part of the phasic signal
scr = windows(k, np.clip(x, 0, None), t)
scr = scr.merge(gsr_t[KEYS + ["scr_per_min"]], on=KEYS).drop(columns="level").rename(columns={"scr_per_min": "level"})

MEASURES = {"Pupil size": pupil, "Blink rate": blink, "Heart rate": hr, "Skin conductance responses": scr, "Looking away from the speaker": away}
sp = pd.read_csv(config.RESULTS / "strength" / "speech_measures.csv")[["stimulus_id", "list", "s_online_engagement_NVV", "s_vr_engagement"]]
ratings = pd.read_csv(config.ANALYSIS / "ratings.csv")[KEYS + ["trial_position", config.PRIMARY_RATING]].rename(columns={config.PRIMARY_RATING: "rating"})


def crossed(d, formula):
    d = d.assign(one=1)
    return smf.mixedlm(formula, d, groups="one", vc_formula={"viewer": "0 + C(viewer)", "speech": "0 + C(stimulus_id)"}).fit(reml=True, method="lbfgs")


def est(fit, name):
    lo, hi = fit.conf_int().loc[name]
    return fit.params[name], lo, hi, fit.pvalues[name]


def center(d, col):
    v = d[col] - d.groupby("viewer")[col].transform("mean")
    return v / v.std()


eff, chg, curves = [], [], []
for label, m in MEASURES.items():
    d = m.merge(ratings, on=KEYS).merge(sp, on="stimulus_id")
    d["pos"] = d.trial_position - 7.5
    d["y"] = center(d, "level")
    # A between speeches: independent online audience, and the VR audience's own mean rating
    for pred, pl in [("s_online_engagement_NVV", "A. Stronger speech (online audience)"), ("s_vr_engagement", "A. Stronger speech (VR audience's mean rating)")]:
        b, lo, hi, p = est(crossed(d.dropna(subset=[pred, "y"]), f"y ~ {pred} + C(list) + pos"), pred)
        eff.append(dict(measure=label, question=pl, beta=b, ci_low=lo, ci_high=hi, p=p, n=int(d.dropna(subset=[pred, "y"]).shape[0])))
    # B within a speech: viewer's rating relative to other viewers of that speech (both double-centered)
    w = d.dropna(subset=["level", "rating"]).copy()
    for c in ("level", "rating"):
        w[c + "_dc"] = w[c] - w.groupby("viewer")[c].transform("mean") - w.groupby("stimulus_id")[c].transform("mean") + w[c].mean()
        w[c + "_dc"] /= w[c + "_dc"].std()
    fit = smf.ols("level_dc ~ rating_dc + pos", w).fit(cov_type="cluster", cov_kwds={"groups": w.viewer})
    b, lo, hi, p = est(fit, "rating_dc")
    eff.append(dict(measure=label, question="B. Viewer rates the speech higher than others do", beta=b, ci_low=lo, ci_high=hi, p=p, n=len(w)))
    # C over the minute: last third minus first third, in within-viewer SD units of the measure
    c_ = d.dropna(subset=["w1", "w2", "w3"]).copy()
    c_["wmean"] = c_[["w1", "w2", "w3"]].mean(1)                    # same scale as the windows
    c_["change"] = (c_.w3 - c_.w1) / (c_.wmean - c_.groupby("viewer").wmean.transform("mean")).std()
    f0 = crossed(c_, "change ~ 1")
    b0, lo0, hi0, p0 = est(f0, "Intercept")
    f1 = crossed(c_.dropna(subset=["s_online_engagement_NVV"]), "change ~ s_online_engagement_NVV + C(list) + pos")
    b1, lo1, hi1, p1 = est(f1, "s_online_engagement_NVV")
    chg.append(dict(measure=label, mean_change=b0, ci_low=lo0, ci_high=hi0, p=p0, change_by_strength=b1, s_ci_low=lo1, s_ci_high=hi1, s_p=p1, n=len(c_)))
    # time course in thirds, strong vs weak speeches (top and bottom third by online strength, within list)
    q = d.dropna(subset=["s_online_engagement_NVV"]).copy()
    rank = q.groupby("list").s_online_engagement_NVV.rank(pct=True)
    q["group"] = np.where(rank > 2 / 3, "strong", np.where(rank <= 1 / 3, "weak", "middle"))
    for wcol, wl in zip(["w1", "w2", "w3"], ["5–23 s", "23–42 s", "42–60 s"]):
        q["v"] = q[wcol] - q.assign(wm=q[["w1", "w2", "w3"]].mean(1)).groupby("viewer").wm.transform("mean")
        g = q.groupby(["group", "viewer"]).v.mean().groupby("group").agg(["mean", "sem"])
        for grp in ("strong", "weak"):
            curves.append(dict(measure=label, group=grp, window=wl, mean=g.loc[grp, "mean"], sem=g.loc[grp, "sem"]))
eff, chg, curves = pd.DataFrame(eff), pd.DataFrame(chg), pd.DataFrame(curves)
eff.round(4).to_csv(OUT / "effects.csv", index=False)
chg.round(4).to_csv(OUT / "change_over_minute.csv", index=False)
curves.round(4).to_csv(OUT / "tertile_timecourses.csv", index=False)

# ---------------------------------------------------------------- figure
fig, ax = plt.subplots(2, 5, figsize=(16, 6.8), gridspec_kw=dict(height_ratios=[1, 1.1]))
Q = ["A. Stronger speech (online audience)", "A. Stronger speech (VR audience's mean rating)", "B. Viewer rates the speech higher than others do"]
QS = ["stronger speech\n(online)", "stronger speech\n(VR audience)", "viewer rates\nit higher"]
for c, label in enumerate(MEASURES):
    a = ax[0, c]
    e = eff[eff.measure == label].set_index("question").loc[Q]
    a.errorbar(range(3), e.beta, yerr=[e.beta - e.ci_low, e.ci_high - e.beta], fmt="o", color="k", capsize=3)
    a.axhline(0, color="0.5", lw=0.8); a.set_xticks(range(3), QS, fontsize=6.5, rotation=20); a.set_xlim(-0.5, 2.5); a.set_ylim(-0.35, 0.35)
    a.set_title(label, fontsize=10); a.spines[["top", "right"]].set_visible(False)
    if c == 0:
        a.set_ylabel("standardized effect (95% CI)")
    a = ax[1, c]
    for grp, col in (("strong", "#2a6fbb"), ("weak", "#c0392b")):
        g = curves[(curves.measure == label) & (curves.group == grp)]
        a.errorbar(range(3), g["mean"], yerr=g["sem"], marker="o", color=col, capsize=2, label=f"{grp} speeches")
    a.set_xticks(range(3), ["5–23 s", "23–42 s", "42–60 s"]); a.axhline(0, color="0.5", lw=0.8); a.spines[["top", "right"]].set_visible(False)
    if c == 0:
        a.set_ylabel("relative to the viewer's own mean"); a.legend(frameon=False, fontsize=8)
fig.suptitle("Exploratory: size of the response. Top: relation to strength and to the viewer's own rating. Bottom: course over the minute, strong vs weak third of speeches", fontsize=10)
fig.tight_layout()
fig.savefig(OUT / "fig_magnitude.png", dpi=120)

fp = lambda p: "< .001" if p < .001 else f"{p:.3f}"
report = f"""# Exploratory: size of the audience's response

Written by `scripts/03_magnitude.py`. One measure per system. Exploratory: no correction for multiple comparisons. Effects are in within-viewer SD units of the measure; strength and ratings are standardized; trial position is held constant.

## A and B. Level of the response

| Measure | Question | Effect [95% CI] | p | Trials |
|---|---|---|---|---|
{chr(10).join(f'| {r.measure} | {r.question} | {r.beta:+.3f} [{r.ci_low:+.3f}, {r.ci_high:+.3f}] | {fp(r.p)} | {r.n} |' for r in eff.itertuples())}

## C. Over the minute (last third minus first third of the speech)

| Measure | Mean change [95% CI] | p | Change per SD of strength [95% CI] | p | Trials |
|---|---|---|---|---|---|
{chr(10).join(f'| {r.measure} | {r.mean_change:+.3f} [{r.ci_low:+.3f}, {r.ci_high:+.3f}] | {fp(r.p)} | {r.change_by_strength:+.3f} [{r.s_ci_low:+.3f}, {r.s_ci_high:+.3f}] | {fp(r.s_p)} | {r.n} |' for r in chg.itertuples())}
"""
(OUT / "report.md").write_text(report)
print(report)
