"""H2: do speeches that an independent audience finds more engaging move the VR audience more?

Step 1  Speech-specific ISC per trial and channel: correlation of the viewer's trace with the mean of the
        other viewers of the same speech, minus its mean correlation with the other viewers' means for the
        other speeches of the list (as in H1). Audience size is the same for every speech of a list.
Step 2  Reliability of every speech-level measure: do the two halves of an audience rank the speeches alike?
Step 3  Two tests (Holm): (a) alignment composite (mean of the within-list z-scored speech-specific ISC of
        the four channels) on strength, speech level; (b) looking away on strength, trial level with
        viewer and speech as crossed random effects.
Strength: engagement in the independent online audience that saw the audiovisual version (primary);
the VR audience's own mean rating (secondary). Secondary analyses: individual ratings, response magnitude.

Inputs:  data/02_analysis_dataset/  signal tables and time series, ratings.csv, stimuli.csv
Outputs: results/strength/  speech_measures.csv, reliability.csv, tests.csv, channels.csv, individual.csv,
                            magnitude.csv, trial_isc.csv, report.md, fig_h2.png
"""
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

import config
from isc_tools import CHANNELS, LABEL, load, partial_r, specific_isc, specific_isc_equal, z_in_list

warnings.filterwarnings("ignore")
OUT = config.RESULTS / "strength"
OUT.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(config.RANDOM_SEED)
THREE = ["gaze", "pupil", "hr"]                                    # channels with a speech-specific response (H1)


def crossed(df, formula):
    """Mixed model with crossed random intercepts for viewer and speech."""
    d = df.copy()
    d["one"] = 1
    return smf.mixedlm(formula, d, groups="one", vc_formula={"viewer": "0 + C(viewer)", "speech": "0 + C(stimulus_id)"}) \
        .fit(reml=True, method="lbfgs")


# ================================================================ Step 1: speech-specific ISC per trial
data = {name: load(*spec) for name, spec in CHANNELS.items()}
trial_rows = []
for name, by_list in data.items():
    for lst, (viewers, speeches, x) in by_list.items():
        r = np.mean([specific_isc_equal(x[f], rng)[0] for f in range(x.shape[0])], 0)
        for i, v in enumerate(viewers):
            for j, s in enumerate(speeches):
                if np.isfinite(r[i, j]):
                    trial_rows.append(dict(channel=name, list=lst, viewer=v, stimulus_id=s, isc=r[i, j]))
trial_isc = pd.DataFrame(trial_rows)
trial_isc.round(4).to_csv(OUT / "trial_isc.csv", index=False)

gaze = pd.read_csv(config.ANALYSIS / "gaze_trials.csv")
gaze = gaze[gaze.gaze_usable & gaze.gaze_viewer_usable].copy()
AWAY = ["looking_away", "looking_away_10", "looking_away_20", "gaze_dist_mean"]
for c in AWAY:                                                     # viewer-centered: speech effect, not viewer habit
    gaze[c + "_c"] = gaze[c] - gaze.groupby("viewer")[c].transform("mean")

stim = pd.read_csv(config.ANALYSIS / "stimuli.csv")[["list", "stimulus_id", "online_engagement_NVV", "online_engagement_NV"]]
ratings = pd.read_csv(config.ANALYSIS / "ratings.csv")
sp = stim.merge(ratings.groupby("stimulus_id")[config.PRIMARY_RATING].mean().rename("vr_engagement"), on="stimulus_id")
sp = sp.merge(trial_isc.groupby(["stimulus_id", "channel"]).isc.mean().unstack().add_prefix("isc_"), on="stimulus_id")
sp = sp.merge(gaze.groupby("stimulus_id")[[c + "_c" for c in AWAY]].mean().rename(columns=lambda c: c[:-2]), on="stimulus_id")
for c in CHANNELS:
    sp[f"z_{c}"] = z_in_list(sp, f"isc_{c}")
sp["alignment"] = sp[[f"z_{c}" for c in CHANNELS]].mean(1)
sp["alignment_3"] = sp[[f"z_{c}" for c in THREE]].mean(1)
for c in ["online_engagement_NVV", "online_engagement_NV", "vr_engagement"]:
    sp["s_" + c] = z_in_list(sp, c)
sp.round(4).to_csv(OUT / "speech_measures.csv", index=False)

# ================================================================ Step 2: split-audience reliability
MEASURES = [f"isc_{c}" for c in CHANNELS] + ["alignment", "alignment_3"] + AWAY
half_r = {m: [] for m in MEASURES}
all_viewers = {lst: sorted(set(v for by in data.values() for v in by[lst][0])) for lst in ("A", "B")}
gz = {lst: g for lst, g in gaze.groupby("list")}
for _ in range(config.N_SPLITS):
    per_list = {m: [] for m in MEASURES}
    for lst, vs in all_viewers.items():
        perm = rng.permutation(vs)
        halves = [set(perm[:len(perm) // 2]), set(perm[len(perm) // 2:])]
        vals = [{}, {}]
        for h, members in enumerate(halves):
            for name, by_list in data.items():
                viewers, speeches, x = by_list[lst]
                k = np.array([v in members for v in viewers])
                vals[h][f"isc_{name}"] = pd.Series(
                    np.nanmean(np.mean([specific_isc(x[f][k]) for f in range(x.shape[0])], 0), 0), index=speeches)
            zs = pd.DataFrame({c: (vals[h][f"isc_{c}"] - vals[h][f"isc_{c}"].mean()) / vals[h][f"isc_{c}"].std() for c in CHANNELS})
            vals[h]["alignment"], vals[h]["alignment_3"] = zs.mean(1), zs[THREE].mean(1)
            g = gz[lst][gz[lst].viewer.isin(members)]
            for c in AWAY:
                vals[h][c] = g.groupby("stimulus_id")[c + "_c"].mean()
        for m in MEASURES:
            per_list[m].append(pd.concat([vals[0][m], vals[1][m]], axis=1).corr().iloc[0, 1])
    for m in MEASURES:
        half_r[m].append(np.mean(per_list[m]))
rel = pd.DataFrame({"measure": MEASURES, "half_r": [np.mean(half_r[m]) for m in MEASURES]})
rel["reliability"] = 2 * rel.half_r / (1 + rel.half_r)                   # Spearman-Brown, full audience
rel["half_r_low"], rel["half_r_high"] = zip(*[np.quantile(half_r[m], [0.025, 0.975]) for m in MEASURES])
rel.round(3).to_csv(OUT / "reliability.csv", index=False)
REL = rel.set_index("measure").reliability

# ================================================================ Step 3: the two tests
tests = []
a = partial_r(sp, "alignment", "s_online_engagement_NVV")
tests.append(dict(test="H2a alignment composite", strength="online audience (audiovisual)", level="speech", estimate="partial r", **a))

tr = gaze.merge(sp[["stimulus_id", "s_online_engagement_NVV", "s_vr_engagement"]], on="stimulus_id")
tr["position"] = tr.trial_position - 7.5
mb = crossed(tr.dropna(subset=["s_online_engagement_NVV"]), "looking_away ~ s_online_engagement_NVV + C(list) + position")
b_ci = mb.conf_int().loc["s_online_engagement_NVV"]
tests.append(dict(test="H2b looking away", strength="online audience (audiovisual)", level="trial (viewer, speech random)",
                  estimate="change in share of time per SD of strength", r=mb.params["s_online_engagement_NVV"],
                  ci_low=b_ci[0], ci_high=b_ci[1], p=mb.pvalues["s_online_engagement_NVV"], n=int(mb.nobs)))
p = np.array([t["p"] for t in tests])
order = np.argsort(p)
holm = np.empty(2)
holm[order] = np.maximum.accumulate(p[order] * (2 - np.arange(2))).clip(max=1)
for t, h in zip(tests, holm):
    t["p_holm"] = h
# companions and sensitivity (not part of the Holm family)
tests.append(dict(test="looking away, speech level", strength="online audience (audiovisual)", level="speech", estimate="partial r",
                  **partial_r(sp, "looking_away", "s_online_engagement_NVV")))
for m, label in [("alignment_3", "alignment, three channels with H1 support"), ("looking_away_10", "looking away, 10°"),
                 ("looking_away_20", "looking away, 20°"), ("gaze_dist_mean", "gaze distance from speaker")]:
    tests.append(dict(test=label, strength="online audience (audiovisual)", level="speech", estimate="partial r",
                      **partial_r(sp, m, "s_online_engagement_NVV")))
for m, label in [("alignment", "alignment composite"), ("looking_away", "looking away, speech level")]:
    tests.append(dict(test=label, strength="VR audience's own rating", level="speech", estimate="partial r", **partial_r(sp, m, "s_vr_engagement")))
    tests.append(dict(test=label, strength="online audience (nonverbal only)", level="speech", estimate="partial r", **partial_r(sp, m, "s_online_engagement_NV")))
tests = pd.DataFrame(tests)
tests.round(4).to_csv(OUT / "tests.csv", index=False)

# per channel, descriptive: speech level and trial level
ch = []
for c in CHANNELS:
    d = trial_isc[trial_isc.channel == c].merge(sp[["stimulus_id", "s_online_engagement_NVV"]], on="stimulus_id").dropna()
    mm = crossed(d, "isc ~ s_online_engagement_NVV + C(list)")
    ci = mm.conf_int().loc["s_online_engagement_NVV"]
    pr = partial_r(sp, f"isc_{c}", "s_online_engagement_NVV")
    pv = partial_r(sp, f"isc_{c}", "s_vr_engagement")
    dd = sp.dropna(subset=["s_online_engagement_NVV"])
    by = {l: g.s_online_engagement_NVV.corr(g[f"isc_{c}"]) for l, g in dd.groupby("list")}
    rank = stats.spearmanr(dd.s_online_engagement_NVV - dd.groupby("list").s_online_engagement_NVV.transform("mean"),
                           dd[f"isc_{c}"] - dd.groupby("list")[f"isc_{c}"].transform("mean")).statistic
    no_top = partial_r(dd.drop(dd.s_online_engagement_NVV.idxmax()), f"isc_{c}", "s_online_engagement_NVV")
    ch.append(dict(channel=c, reliability=REL[f"isc_{c}"], r_online=pr["r"], ci_low=pr["ci_low"], ci_high=pr["ci_high"], p=pr["p"],
                   r_corrected=pr["r"] / np.sqrt(REL[f"isc_{c}"]) if REL[f"isc_{c}"] >= 0.3 else np.nan,
                   mixed_b=mm.params["s_online_engagement_NVV"], mixed_low=ci[0], mixed_high=ci[1], mixed_p=mm.pvalues["s_online_engagement_NVV"],
                   r_vr=pv["r"], p_vr=pv["p"], r_list_A=by["A"], r_list_B=by["B"], spearman=rank,
                   r_without_strongest_speech=no_top["r"], p_without_strongest_speech=no_top["p"]))
ch = pd.DataFrame(ch)
ch.round(4).to_csv(OUT / "channels.csv", index=False)

# ================================================================ secondary: individual ratings
ind = []
rt = ratings[["viewer", "stimulus_id", config.PRIMARY_RATING]].rename(columns={config.PRIMARY_RATING: "rating"})
def double_center(d, col):
    return d[col] - d.groupby("viewer")[col].transform("mean") - d.groupby("stimulus_id")[col].transform("mean") + d[col].mean()
sources = {LABEL[c]: trial_isc[trial_isc.channel == c][["viewer", "stimulus_id", "isc"]].rename(columns={"isc": "x"}) for c in CHANNELS}
sources["Looking away"] = gaze[["viewer", "stimulus_id", "looking_away"]].rename(columns={"looking_away": "x"})
for label, d in sources.items():
    d = d.merge(rt, on=["viewer", "stimulus_id"]).dropna()
    d["x_dc"], d["y_dc"] = double_center(d, "x"), double_center(d, "rating")
    d["x_dc"], d["y_dc"] = d.x_dc / d.x_dc.std(), d.y_dc / d.y_dc.std()
    fit = smf.ols("y_dc ~ x_dc", d).fit(cov_type="cluster", cov_kwds={"groups": d.viewer})
    ci = fit.conf_int().loc["x_dc"]
    ind.append(dict(measure=label, beta=fit.params["x_dc"], ci_low=ci[0], ci_high=ci[1], p=fit.pvalues["x_dc"], n_trials=len(d)))
ind = pd.DataFrame(ind)
ind.round(4).to_csv(OUT / "individual.csv", index=False)

# ================================================================ secondary: response magnitude
mag_src = {"Pupil change from baseline": ("pupil", "pupil_change_z"), "Pupil level": ("pupil", "pupil_mean_z"),
           "Heart rate change from baseline": ("hr", "hr_change"), "Skin conductance responses per minute": ("gsr", "scr_per_min"),
           "Skin conductance level change": ("gsr", "gsr_level_change_z")}
mag = []
for label, (table, col) in mag_src.items():
    t = pd.read_csv(config.ANALYSIS / f"{table}_trials.csv")
    t = t[t[f"{table}_usable"] & t[f"{table}_viewer_usable"]]
    t["c"] = t[col] - t.groupby("viewer")[col].transform("mean")
    d = sp.merge(t.groupby("stimulus_id").c.mean().rename("m"), on="stimulus_id")
    mag.append(dict(measure=label, **partial_r(d, "m", "s_online_engagement_NVV")))
mag = pd.DataFrame(mag)
mag.round(4).to_csv(OUT / "magnitude.csv", index=False)

# ================================================================ figure
col = {"A": "#2a6fbb", "B": "#d9822b"}
fig, ax = plt.subplots(2, 4, figsize=(15, 7.5))
def scatter(a, y, title, ylabel):
    for lst, g in sp.groupby("list"):
        a.scatter(g.s_online_engagement_NVV, g[y], color=col[lst], s=28, label=f"list {lst}")
    d = sp.dropna(subset=["s_online_engagement_NVV", y])
    b = np.polyfit(d.s_online_engagement_NVV, d[y], 1)
    xs = np.linspace(d.s_online_engagement_NVV.min(), d.s_online_engagement_NVV.max(), 10)
    a.plot(xs, np.polyval(b, xs), color="k", lw=1.2)
    a.set_title(title, fontsize=9); a.set_ylabel(ylabel, fontsize=9); a.set_xlabel("engagement, online audience (z within list)", fontsize=9)
ra, rl = tests.iloc[0], tests[tests.test == "looking away, speech level"].iloc[0]
scatter(ax[0, 0], "alignment", f"H2a: alignment composite\npartial r = {ra.r:.2f} [{ra.ci_low:.2f}, {ra.ci_high:.2f}]", "alignment (mean z of four channels)")
scatter(ax[0, 1], "looking_away", f"H2b: looking away\npartial r = {rl.r:.2f} [{rl.ci_low:.2f}, {rl.ci_high:.2f}]", "looking away (share of time, viewer-centered)")
ax[0, 0].legend(frameon=False, fontsize=8)
a = ax[0, 2]
r_ = rel.set_index("measure").loc[[f"isc_{c}" for c in CHANNELS] + ["alignment", "looking_away"]]
a.barh(range(len(r_)), r_.reliability, color="0.6")
a.set_yticks(range(len(r_)), [LABEL[c] + " ISC" for c in CHANNELS] + ["Alignment composite", "Looking away"]); a.invert_yaxis()
a.axvline(0, color="k", lw=0.5); a.set_xlim(-0.3, 1); a.set_title("Do audience halves rank the speeches alike?\n(split-half reliability, full audience)", fontsize=10)
ax[0, 3].axis("off")
for k, c in enumerate(CHANNELS):
    r = ch[ch.channel == c].iloc[0]
    scatter(ax[1, k], f"isc_{c}", f"{LABEL[c]}\nr = {r.r_online:.2f} [{r.ci_low:.2f}, {r.ci_high:.2f}]", "speech-specific ISC")
fig.suptitle("H2: does a speech's strength show in the audience's alignment and gaze? (27 speeches)", fontsize=13)
fig.tight_layout()
fig.savefig(OUT / "fig_h2.png", dpi=130)

# ================================================================ report
NAMES = {**{f"isc_{c}": LABEL[c] + " ISC" for c in CHANNELS}, "alignment": "Alignment composite (four channels)",
         "alignment_3": "Alignment, three channels with H1 support", "looking_away": "Looking away (15°)",
         "looking_away_10": "Looking away (10°)", "looking_away_20": "Looking away (20°)", "gaze_dist_mean": "Gaze distance from speaker"}
fp = lambda p: "< .001" if p < .001 else f"{p:.3f}"
t0, t1 = tests.iloc[0], tests.iloc[1]
others = tests.iloc[2:]
report = f"""# H2: strength

Written by `scripts/03_strength.py`. Strength = engagement in the independent online audience (audiovisual version), z-scored within list; {int(t0.n)} speeches have this rating. Two-sided tests.

## Step 2: reliability of the speech-level measures
Correlation of speech values between random halves of an audience ({config.N_SPLITS} splits, mean over lists), and the Spearman–Brown value for the full audience. Near zero means speeches do not differ consistently on the measure, so it cannot relate to strength.

| Measure | Half vs half r (95% of splits) | Reliability, full audience |
|---|---|---|
{chr(10).join(f'| {NAMES[r.measure]} | {r.half_r:.2f} ({r.half_r_low:.2f} to {r.half_r_high:.2f}) | {r.reliability:.2f} |' for r in rel.itertuples())}

## Step 3: the two tests

| Test | Estimate | 95% CI | p | p (Holm) | n |
|---|---|---|---|---|---|
| H2a: alignment composite on strength (speech level, list held constant) | partial r = {t0.r:.2f} | {t0.ci_low:.2f} to {t0.ci_high:.2f} | {fp(t0.p)} | {fp(t0.p_holm)} | {int(t0.n)} speeches |
| H2b: looking away on strength (trial level; viewer and speech random) | {t1.r * 100:+.2f} points of speech time per SD of strength | {t1.ci_low * 100:+.2f} to {t1.ci_high * 100:+.2f} | {fp(t1.p)} | {fp(t1.p_holm)} | {int(t1.n)} trials |

With 27 speeches, |r| ≥ .38 is needed for p < .05, and a true r of about .50 for 80 % power.

## Companions and sensitivity (speech level, partial r with list held constant)

| Measure | Strength | r | 95% CI | p | n |
|---|---|---|---|---|---|
{chr(10).join(f'| {r.test} | {r.strength} | {r.r:.2f} | {r.ci_low:.2f} to {r.ci_high:.2f} | {fp(r.p)} | {int(r.n)} |' for r in others.itertuples())}

## Per channel (descriptive; not among the two planned tests)
Holm-adjusted over the four channels, the gaze result is p = {min(1, ch.p.min() * 4):.3f}. The reliability-corrected r is given only where reliability is at least .30.

| Channel | Reliability | r with online strength [95% CI] | p | r corrected for reliability | Trial-level slope per SD [95% CI] | r with VR audience's rating |
|---|---|---|---|---|---|---|
{chr(10).join(f'| {LABEL[r.channel]} | {r.reliability:.2f} | {r.r_online:.2f} [{r.ci_low:.2f}, {r.ci_high:.2f}] | {fp(r.p)} | {"" if np.isnan(r.r_corrected) else f"{r.r_corrected:.2f}"} | {r.mixed_b:.4f} [{r.mixed_low:.4f}, {r.mixed_high:.4f}] | {r.r_vr:.2f} |' for r in ch.itertuples())}

Robustness of the per-channel relation with online strength:

| Channel | List A | List B | Rank correlation | Without the strongest speech |
|---|---|---|---|---|
{chr(10).join(f'| {LABEL[r.channel]} | {r.r_list_A:.2f} | {r.r_list_B:.2f} | {r.spearman:.2f} | {r.r_without_strongest_speech:.2f} (p = {fp(r.p_without_strongest_speech)}) |' for r in ch.itertuples())}

## Secondary: individual ratings
Does a viewer who is more in sync with the audience on a speech rate it higher than other viewers do? Both variables with viewer and speech means removed; standardized slope; standard errors clustered by viewer.

| Measure | β | 95% CI | p | Trials |
|---|---|---|---|---|
{chr(10).join(f'| {r.measure} | {r.beta:.3f} | {r.ci_low:.3f} to {r.ci_high:.3f} | {fp(r.p)} | {r.n_trials} |' for r in ind.itertuples())}

## Secondary: response magnitude (speech level, viewer-centered, partial r with list held constant)

| Measure | r | 95% CI | p | n |
|---|---|---|---|---|
{chr(10).join(f'| {r.measure} | {r.r:.2f} | {r.ci_low:.2f} to {r.ci_high:.2f} | {fp(r.p)} | {int(r.n)} |' for r in mag.itertuples())}
"""
(OUT / "report.md").write_text(report)
print(report)
