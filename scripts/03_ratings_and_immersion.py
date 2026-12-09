"""Ratings and immersion: reliability, sources of variance, item structure, agreement with other audiences,
presence and simulator sickness.

Reliability follows the EEG study's 03_ratings_speakers.py so the two studies report the same quantities:
variance components and ICC(2,1)/ICC(2,k) from a two-way random-effects ANOVA (speeches x viewers), computed
per list on viewers with all 14 ratings and averaged over the two lists; split-half reliability of speech means
(random rater halves, Spearman-Brown, median over N_SPLITS), averaged over lists.

Inputs:  data/02_analysis_dataset/{ratings, questionnaires, stimuli}.csv
Outputs: results/ratings/{reliability, speech_means, item_structure, agreement, immersion}.csv, report.md
"""
import numpy as np
import pandas as pd
from scipy import stats

import config

OUT = config.RESULTS / "ratings"
OUT.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(config.RANDOM_SEED)
ITEMS = config.RATING_ITEMS

r = pd.read_csv(config.ANALYSIS / "ratings.csv")
x = r[ITEMS].astype(float)
for it in config.REVERSED_ITEMS:
    x[it] = config.RATING_SCALE_MAX + 1 - x[it]
r["composite"] = x.mean(axis=1)            # nervousness reversed
ITEMS_C = ITEMS + ["composite"]


def anova_components(m):
    """m: speeches x viewers, complete. Variance components (% of total) and ICC(2,1), ICC(2,k)."""
    n, k = m.shape
    grand = m.mean()
    ss_r = k * ((m.mean(1) - grand) ** 2).sum()
    ss_c = n * ((m.mean(0) - grand) ** 2).sum()
    ss_e = ((m - grand) ** 2).sum() - ss_r - ss_c
    msr, msc, mse = ss_r / (n - 1), ss_c / (k - 1), ss_e / ((n - 1) * (k - 1))
    v_s, v_r, v_e = max((msr - mse) / k, 0), max((msc - mse) / n, 0), mse
    tot = v_s + v_r + v_e
    return {"pct_speech": 100 * v_s / tot, "pct_viewer": 100 * v_r / tot, "pct_residual": 100 * v_e / tot,
            "ICC2_1": (msr - mse) / (msr + (k - 1) * mse + k * (msc - mse) / n),
            "ICC2_k": (msr - mse) / (msr + (msc - mse) / n), "n_viewers": k}


def split_half(item):
    out = []
    for _, sub in r.groupby("list"):
        m = sub.pivot_table(index="stimulus_id", columns="viewer", values=item)
        viewers = np.array(m.columns)
        rs = []
        for _ in range(config.N_SPLITS):
            p = rng.permutation(len(viewers))
            a, b = viewers[p[: len(viewers) // 2]], viewers[p[len(viewers) // 2:]]
            rho = np.corrcoef(m[a].mean(1), m[b].mean(1))[0, 1]
            rs.append(2 * rho / (1 + rho))
        out.append(np.median(rs))
    return float(np.mean(out))


# --- 1. reliability and sources of variance
rows = []
for it in ITEMS_C:
    comps = [anova_components(sub.pivot_table(index="stimulus_id", columns="viewer", values=it)
                              .dropna(axis=1).to_numpy(float)) for _, sub in r.groupby("list")]
    rows.append({"item": it, **{k: np.mean([c[k] for c in comps]) for k in comps[0]}, "split_half": split_half(it)})
rel = pd.DataFrame(rows)
rel.round(3).to_csv(OUT / "reliability.csv", index=False)

# --- 2. speech means
means = r.groupby(["list", "stimulus_id"])[ITEMS_C].mean().reset_index()
means.insert(2, "n_raters", r.groupby(["list", "stimulus_id"]).size().values)
means.round(3).to_csv(OUT / "speech_means.csv", index=False)

# --- 3. item structure: PCA of the item correlation matrix (speech means and single trials), Cronbach's alpha
def eig_share(df):
    ev = np.sort(np.linalg.eigvalsh(np.corrcoef(df.T.to_numpy())))[::-1]
    return ev, ev / ev.sum()

ev_speech, share_speech = eig_share(means[ITEMS].assign(nervous=6 - means.nervous))
ev_trial, share_trial = eig_share(x)
k = len(ITEMS)
alpha = k / (k - 1) * (1 - x.var().sum() / x.sum(axis=1).var())
struct = pd.DataFrame({"component": range(1, k + 1), "eigen_speech_means": ev_speech, "share_speech_means": share_speech,
                       "eigen_trials": ev_trial, "share_trials": share_trial})
struct.round(3).to_csv(OUT / "item_structure.csv", index=False)

# --- 4. agreement with other audiences of the same speeches (speech level)
stim = pd.read_csv(config.ANALYSIS / "stimuli.csv")
s = means.merge(stim, on=["stimulus_id", "list"])
others = {"online_engagement_NV": "online audience, nonverbal-only (CRM study)",
          "online_engagement_NVV": "online audience, audiovisual (CRM study)"}
agree = []
for vr_col in ["engaging", "composite"]:
    for col, label in others.items():
        d = s[[vr_col, col]].dropna()
        rho, p = stats.pearsonr(d[vr_col], d[col])
        sp, _ = stats.spearmanr(d[vr_col], d[col])
        lo, hi = np.tanh(np.arctanh(rho) + np.array([-1, 1]) * 1.96 / np.sqrt(len(d) - 3))
        agree.append({"vr_rating": vr_col, "comparison": col, "description": label, "n_speeches": len(d),
                      "r": rho, "ci_low": lo, "ci_high": hi, "p": p, "spearman": sp})
agree = pd.DataFrame(agree)
agree.round(4).to_csv(OUT / "agreement.csv", index=False)

# --- 5. immersion
q = pd.read_csv(config.ANALYSIS / "questionnaires.csv")
sick, pres = q.filter(like="sick_"), q.filter(like="presence_").drop(columns="presence_mean")
cronbach = lambda d: d.shape[1] / (d.shape[1] - 1) * (1 - d.var().sum() / d.sum(axis=1).var())
imm = pd.DataFrame([
    {"scale": "presence (1-5)", "n": q.presence_mean.notna().sum(), "mean": q.presence_mean.mean(),
     "sd": q.presence_mean.std(), "share_above_midpoint": (q.presence_mean > 3).mean(), "alpha": cronbach(pres)},
    {"scale": "simulator sickness (1-4)", "n": q.sickness_mean.notna().sum(), "mean": q.sickness_mean.mean(),
     "sd": q.sickness_mean.std(), "share_above_midpoint": (q.sickness_mean > 2.5).mean(), "alpha": cronbach(sick)},
])
item_means = pd.concat([sick, pres], axis=1).agg(["mean", "std"]).T
imm.round(3).to_csv(OUT / "immersion.csv", index=False)
item_means.round(3).to_csv(OUT / "immersion_items.csv")

# --- report
complete = r.groupby(["list", "viewer"]).size().loc[lambda s: s == 14].groupby("list").size()
R = rel.set_index("item")
e, c = R.loc["engaging"], R.loc["composite"]
lines = [
    "# Ratings and immersion", "",
    f"{len(r)} ratings from {r.viewer.nunique()} viewers; {r.groupby('stimulus_id').size().min()}–"
    f"{r.groupby('stimulus_id').size().max()} raters per speech. Reliability per list on viewers with all 14 ratings "
    f"({', '.join(f'list {l}: {n}' for l, n in complete.items())}), averaged over lists.", "",
    "## Reliability and sources of variance", "",
    f"- Engagement item: speech {e.pct_speech:.0f} %, viewer {e.pct_viewer:.0f} %, residual {e.pct_residual:.0f} % of rating variance; "
    f"ICC(2,1) = {e.ICC2_1:.2f} (single viewer), ICC(2,k) = {e.ICC2_k:.2f} (audience mean), split-half = {e.split_half:.2f}.",
    f"- Composite (12 items, nervousness reversed): speech {c.pct_speech:.0f} %, viewer {c.pct_viewer:.0f} %; "
    f"ICC(2,1) = {c.ICC2_1:.2f}, ICC(2,k) = {c.ICC2_k:.2f}, split-half = {c.split_half:.2f}.",
    f"- Across the 12 items: ICC(2,1) {R.loc[ITEMS, 'ICC2_1'].min():.2f}–{R.loc[ITEMS, 'ICC2_1'].max():.2f}, "
    f"ICC(2,k) {R.loc[ITEMS, 'ICC2_k'].min():.2f}–{R.loc[ITEMS, 'ICC2_k'].max():.2f}.", "",
    "## Item structure", "",
    f"- First principal component: {100 * share_speech[0]:.0f} % of item variance across speech means, "
    f"{100 * share_trial[0]:.0f} % across single ratings (eigenvalues {', '.join(f'{v:.2f}' for v in ev_trial[:3])}, …). "
    f"Cronbach's α (12 items, single ratings) = {alpha:.2f}.", "",
    "## Agreement with other audiences (speech level)", "",
    *[f"- VR {a.vr_rating} vs {a.description}: r = {a.r:.2f} [{a.ci_low:.2f}, {a.ci_high:.2f}], N = {a.n_speeches}"
      for a in agree.itertuples()], "",
    "## Immersion", "",
    *[f"- {i.scale}: M = {i['mean']:.2f}, SD = {i.sd:.2f}, α = {i.alpha:.2f}, N = {i.n}; "
      f"{100 * i.share_above_midpoint:.0f} % of viewers above the scale midpoint" for _, i in imm.iterrows()],
]
(OUT / "report.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
