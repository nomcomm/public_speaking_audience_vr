"""Exploratory analyses: when and what. Not hypothesis tests; no correction for multiple
comparisons; effect sizes with 95% CIs. Speech-level associations hold list constant.

1  Time windows: speech-specific ISC and looking away in three equal parts of the speech, their size and
   their relation to strength. Benchmark: how early the online audience's moment-to-moment engagement
   (CRM) agrees with the VR audience's final rating of the same speeches.
2  Speaker features: motion expressiveness, speaking rate and vocal arousal of each talk, related to rated
   strength, to the audience's alignment per channel and to looking away.
3  The nonverbal part of strength: engagement of the online audience that saw the silent animation, and
   what the audiovisual rating adds to it.
A separate forecasting model is not run: 28 speeches cannot support a cross-validated multi-predictor
model, and H2 against the independent online audience is already an out-of-sample test.

Inputs:  data/02_analysis_dataset/ (signals, ratings, stimuli, online CRM), results/strength/speech_measures.csv
Outputs: results/exploratory/  windows.csv, crm_benchmark.csv, speaker_features.csv, nonverbal_part.csv, gaze_by_list.csv,
                               report.md, fig_exploratory.png
"""
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

import config
from isc_tools import CHANNELS, LABEL, T, WIN, load, partial_r, specific_isc_equal, z_in_list

warnings.filterwarnings("ignore")
OUT = config.RESULTS / "exploratory"
OUT.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(config.RANDOM_SEED)
TW = T[WIN]
EDGES = np.linspace(config.WINDOW_S[0], config.WINDOW_S[1], 4)             # three equal windows
WINDOWS = [(a, b) for a, b in zip(EDGES[:-1], EDGES[1:])]
WLAB = [f"{a:.0f}–{b:.0f} s" for a, b in WINDOWS]

sp = pd.read_csv(config.RESULTS / "strength" / "speech_measures.csv")
stim = pd.read_csv(config.ANALYSIS / "stimuli.csv")
STRENGTH = "s_online_engagement_NVV"

# ================================================================ 1 time windows
data = {name: load(*spec) for name, spec in CHANNELS.items()}
win_rows, win_speech = [], {}
for name, by_list in data.items():
    for w, (a, b) in enumerate(WINDOWS):
        k = (TW >= a) & (TW < b)
        vals = {}
        for lst, (viewers, speeches, x) in by_list.items():
            r = np.mean([specific_isc_equal(x[f][:, :, k], rng, min_n=k.sum() // 2)[0] for f in range(x.shape[0])], 0)
            vals.update(dict(zip(speeches, np.nanmean(r, 0))))
        col = f"isc_{name}_w{w}"
        win_speech[col] = vals
        d = sp.merge(pd.Series(vals, name=col), left_on="stimulus_id", right_index=True)
        whole = d[col].corr(d[f"isc_{name}"])
        win_rows.append(dict(measure=LABEL[name] + " ISC", window=WLAB[w], mean=d[col].mean(), r_with_whole_speech=whole,
                             **partial_r(d, col, STRENGTH)))
gaze = pd.read_csv(config.ANALYSIS / "gaze_trials.csv")
gaze = gaze[gaze.gaze_usable & gaze.gaze_viewer_usable]
dist = pd.read_csv(config.ANALYSIS / "timeseries" / "gaze_dist.csv").merge(gaze[["viewer", "stimulus_id"]], on=["viewer", "stimulus_id"])
tcols = np.array([c for c in dist.columns if c.startswith("t")])
tt = np.array([float(c[1:]) for c in tcols])
for w, (a, b) in enumerate(WINDOWS):
    seg = dist[tcols[(tt >= a) & (tt < b)]].to_numpy()
    away = pd.Series(np.nanmean(np.where(np.isfinite(seg), seg > config.GAZE_AWAY_DEG, np.nan), 1), index=dist.index)
    c = away - away.groupby(dist.viewer).transform("mean")
    vals = c.groupby(dist.stimulus_id).mean()
    col = f"away_w{w}"
    win_speech[col] = vals.to_dict()
    d = sp.merge(vals.rename(col), left_on="stimulus_id", right_index=True)
    win_rows.append(dict(measure="Looking away", window=WLAB[w], mean=away.mean(), r_with_whole_speech=d[col].corr(d.looking_away),
                         **partial_r(d, col, STRENGTH)))
windows = pd.DataFrame(win_rows)
windows.round(4).to_csv(OUT / "windows.csv", index=False)

# benchmark: online CRM in the same windows vs the VR audience's final rating (independent audiences)
crm = pd.read_csv(config.ANALYSIS / "online_crm_timecourses.csv")
bench = []
for version, label in [("NVV", "audiovisual"), ("NV", "nonverbal only")]:
    for (a, b), wl in zip([(0, config.WINDOW_S[0])] + WINDOWS, [f"0–{config.WINDOW_S[0]:.0f} s"] + WLAB):
        m = crm[(crm.version == version) & (crm.time_s >= a) & (crm.time_s < b)].groupby("stimulus_id").crm_engagement.mean().rename("crm")
        d = sp.merge(m, left_on="stimulus_id", right_index=True)
        bench.append(dict(online_audience=label, window=wl, **partial_r(d, "crm", "s_vr_engagement")))
bench = pd.DataFrame(bench)
bench.round(4).to_csv(OUT / "crm_benchmark.csv", index=False)

# ================================================================ 2 speaker features
FEATURES = {"speaker_motion_expressiveness": "Motion expressiveness", "speaker_words_per_min": "Speaking rate (words per minute)",
            "speaker_vocal_arousal": "Vocal arousal"}
OUTCOMES = {"s_vr_engagement": "VR audience rating", "s_online_engagement_NVV": "Online rating, audiovisual",
            "s_online_engagement_NV": "Online rating, nonverbal only", "isc_gaze": "Gaze ISC", "isc_pupil": "Pupil ISC",
            "isc_hr": "Heart rate ISC", "isc_gsr_phasic": "Skin conductance ISC", "looking_away": "Looking away"}
d = sp.merge(stim[["stimulus_id", *FEATURES]], on="stimulus_id")
for f in FEATURES:
    d["f_" + f] = z_in_list(d, f)
feat = pd.DataFrame([dict(feature=fl, outcome=ol, **partial_r(d, o, "f_" + f)) for f, fl in FEATURES.items() for o, ol in OUTCOMES.items()])
feat.round(4).to_csv(OUT / "speaker_features.csv", index=False)
# does gaze alignment relate to strength beyond the speaker's motion?
dd = d.dropna(subset=[STRENGTH, "f_speaker_motion_expressiveness"])
fit = smf.ols(f"isc_gaze ~ {STRENGTH} + f_speaker_motion_expressiveness + C(list)", dd.assign(isc_gaze=z_in_list(dd, "isc_gaze"))).fit()
both = {k: (fit.params[k], *fit.conf_int().loc[k], fit.pvalues[k]) for k in (STRENGTH, "f_speaker_motion_expressiveness")}

# ================================================================ 3 the nonverbal part of strength
d3 = sp.dropna(subset=["s_online_engagement_NVV"]).copy()
d3["nonverbal"] = d3.s_online_engagement_NV
d3["added_by_audiovisual"] = smf.ols("s_online_engagement_NVV ~ s_online_engagement_NV + C(list)", d3).fit().resid
nv = pd.DataFrame([dict(part=pl, outcome=ol, **partial_r(d3, o, p))
                   for p, pl in [("nonverbal", "Nonverbal-only rating"), ("added_by_audiovisual", "What the audiovisual rating adds")]
                   for o, ol in list(OUTCOMES.items())[:1] + list(OUTCOMES.items())[3:]])
nv.round(4).to_csv(OUT / "nonverbal_part.csv", index=False)

# per-list robustness of the three gaze relations
dl = sp.merge(stim[["stimulus_id", "speaker_motion_expressiveness"]], on="stimulus_id")
gz_rows = []
for x, xl in [("s_online_engagement_NV", "Online rating, nonverbal only"), ("speaker_motion_expressiveness", "Motion expressiveness"),
              ("s_online_engagement_NVV", "Online rating, audiovisual"), ("s_vr_engagement", "VR audience rating")]:
    g = {l: q[[x, "isc_gaze"]].dropna() for l, q in dl.groupby("list")}
    gz_rows.append(dict(predictor=xl, **partial_r(dl.assign(xx=z_in_list(dl, x)), "isc_gaze", "xx"),
                        r_list_A=g["A"][x].corr(g["A"].isc_gaze), n_A=len(g["A"]), r_list_B=g["B"][x].corr(g["B"].isc_gaze), n_B=len(g["B"])))
gz = pd.DataFrame(gz_rows)
gz.round(4).to_csv(OUT / "gaze_by_list.csv", index=False)

# ================================================================ figure
fig, ax = plt.subplots(1, 3, figsize=(15, 4.6))
a = ax[0]
for name in CHANNELS:
    w = windows[windows.measure == LABEL[name] + " ISC"]
    a.plot(range(3), w["mean"], marker="o", label=LABEL[name])
a.set_xticks(range(3), WLAB); a.axhline(0, color="k", lw=0.5); a.legend(frameon=False, fontsize=8)
a.set_ylabel("speech-specific ISC (mean over speeches)"); a.set_title("Alignment across the speech", fontsize=10)
a = ax[1]
for i, m in enumerate(["Gaze ISC", "Pupil ISC", "Heart rate ISC", "Looking away"]):
    w = windows[windows.measure == m]
    a.errorbar(np.arange(3) + (i - 1.5) * 0.12, w.r, yerr=[w.r - w.ci_low, w.ci_high - w.r], marker="o", capsize=2, lw=1, label=m)
for version, ls in [("audiovisual", "-"), ("nonverbal only", "--")]:
    b = bench[bench.online_audience == version].iloc[1:]
    a.plot(range(3), b.r, color="0.5", ls=ls, lw=1.5, label=f"online CRM, {version} (vs VR rating)")
a.set_xticks(range(3), WLAB); a.axhline(0, color="k", lw=0.5); a.set_ylim(-1, 1); a.legend(frameon=False, fontsize=7, ncol=2, loc="lower left")
a.set_ylabel("r with strength (95% CI)"); a.set_title("Relation to speech strength, by window", fontsize=10)
a = ax[2]
mat = feat.pivot(index="outcome", columns="feature", values="r").loc[list(OUTCOMES.values()), list(FEATURES.values())]
im = a.imshow(mat.to_numpy(), vmin=-0.8, vmax=0.8, cmap="RdBu_r", aspect="auto")
for (i, j), v in np.ndenumerate(mat.to_numpy()):
    a.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=9)
a.set_xticks(range(3), ["Motion\nexpressiveness", "Speaking\nrate", "Vocal\narousal"], fontsize=8); a.set_yticks(range(len(mat)), mat.index, fontsize=8)
a.set_title("Speaker features (r, list held constant)", fontsize=10)
fig.suptitle("Exploratory: when alignment occurs and what in the performance relates to it", fontsize=12)
fig.tight_layout()
fig.savefig(OUT / "fig_exploratory.png", dpi=130)

# ================================================================ report
fp = lambda p: "< .001" if p < .001 else f"{p:.3f}"
row = lambda r: f"{r.r:.2f} [{r.ci_low:.2f}, {r.ci_high:.2f}]"
report = f"""# Exploratory analyses

Written by `scripts/03_exploratory.py`. Not hypothesis tests: no correction for multiple comparisons; r with 95% CI; list held constant; 27–28 speeches (|r| ≥ .38 corresponds to p < .05).

## 1. Time windows
Speech-specific ISC and looking away in three equal windows. "Mean" is the size of the measure in that window; "r with whole speech" shows whether the window ranks speeches like the full 5–60 s.

| Measure | Window | Mean | r with whole speech | r with online strength [95% CI] | p |
|---|---|---|---|---|---|
{chr(10).join(f'| {r.measure} | {r.window} | {r["mean"]:.3f} | {r.r_with_whole_speech:.2f} | {row(r)} | {fp(r.p)} |' for _, r in windows.iterrows())}

Benchmark: mean moment-to-moment engagement of the online audiences (CRM) in the same windows against the VR audience's final rating of the speech.

| Online audience | Window | r with VR audience rating [95% CI] | p |
|---|---|---|---|
{chr(10).join(f'| {r.online_audience} | {r.window} | {row(r)} | {fp(r.p)} |' for r in bench.itertuples())}

## 2. Speaker features

| Feature | Outcome | r [95% CI] | p | n |
|---|---|---|---|---|
{chr(10).join(f'| {r.feature} | {r.outcome} | {row(r)} | {fp(r.p)} | {int(r.n)} |' for r in feat.itertuples())}

Gaze ISC on online strength and motion expressiveness together (standardized, list held constant, n = {int(fit.nobs)}): strength β = {both[STRENGTH][0]:.2f} [{both[STRENGTH][1]:.2f}, {both[STRENGTH][2]:.2f}], p = {fp(both[STRENGTH][3])}; motion expressiveness β = {both["f_speaker_motion_expressiveness"][0]:.2f} [{both["f_speaker_motion_expressiveness"][1]:.2f}, {both["f_speaker_motion_expressiveness"][2]:.2f}], p = {fp(both["f_speaker_motion_expressiveness"][3])}.

## 3. The nonverbal part of strength
"Nonverbal-only rating": engagement in the online audience that saw the silent animation. "What the audiovisual rating adds": the part of the audiovisual rating not predicted by the nonverbal-only rating.

| Part of strength | Outcome | r [95% CI] | p | n |
|---|---|---|---|---|
{chr(10).join(f'| {r.part} | {r.outcome} | {row(r)} | {fp(r.p)} | {int(r.n)} |' for r in nv.itertuples())}

## 4. Gaze alignment, by list

| Predictor of gaze ISC | Both lists, r [95% CI] | p | List A | List B |
|---|---|---|---|---|
{chr(10).join(f'| {r.predictor} | {row(r)} | {fp(r.p)} | {r.r_list_A:.2f} (n = {r.n_A}) | {r.r_list_B:.2f} (n = {r.n_B}) |' for r in gz.itertuples())}
"""
(OUT / "report.md").write_text(report)
print(report)
