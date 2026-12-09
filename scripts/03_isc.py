"""H1: each speech leaves a speech-specific shared response in the audience.

For every viewer and channel, the viewer's time course for a speech (5-60 s) is correlated with the mean
time course of other viewers for the same speech (matched) and for each other speech of the list
(mismatched). Every speech evokes a similar onset and drift response, so only matched > mismatched shows
a response that is specific to the speech. Templates never contain the viewer and have the same size
for all speeches of a list (random subsample of the other viewers).

Test: speech labels are permuted within viewer. Reported with viewers and with speeches as the unit,
and per list (two audiences, two sets of speeches). Decoding: each trial is assigned to the speech whose
template it matches best (chance 1/14).

Inputs:  data/02_analysis_dataset/{gaze,pupil,hr,gsr}_trials.csv and timeseries/*.csv
Outputs: results/isc/  summary.csv, by_list.csv, viewers.csv, speeches.csv, trials.csv, confusion_*.csv (single measures and combinations), combined_identification.csv, identification_per_talk.csv, skin_conductance_responses.csv,
                       other_isc_measures.csv, report.md, fig_h1.png
"""
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import ndimage, signal, stats

import config
from isc_tools import CHANNELS, LABEL, MIN_N, WIN, corr, load

warnings.filterwarnings("ignore", message="(Mean of empty slice|All-NaN slice encountered|Degrees of freedom|invalid value)")
OUT = config.RESULTS / "isc"
OUT.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(config.RANDOM_SEED)
CHECKS = {
    "pupil_gaze_adjusted": ("pupil", ["pupil_z"]),      # pupil after removing what follows gaze direction
    "gaze_horizontal": ("gaze", ["gaze_yaw"]),
    "gaze_vertical": ("gaze", ["gaze_pitch"]),
    "gsr_level": ("gsr", ["gsr_level_z"]),
    # skin conductance in other forms (derived below from the level or the phasic component)
    "gsr_level_detrended": ("gsr", ["gsr_level_z"]),    # level with the linear decline of each recording removed
    "gsr_level_change": ("gsr", ["gsr_level_z"]),       # rate of change of the level (2 s running mean)
    "gsr_scr_train": ("gsr", ["gsr_phasic_z"]),         # discrete responses (peaks) as a smoothed event series
}
SCR_SMOOTH_S = 2.0


def per_trial(data, f):
    """Apply f to every time series [time] of a loaded channel."""
    out = {}
    for lst, (viewers, speeches, x) in data.items():
        y = np.full_like(x, np.nan)
        for idx in np.ndindex(x.shape[:-1]):
            if np.isfinite(x[idx]).sum() >= MIN_N:
                y[idx] = f(x[idx])
        out[lst] = (viewers, speeches, y)
    return out


def detrend(a):
    ok, t = np.isfinite(a), np.arange(len(a))
    return a - np.polyval(np.polyfit(t[ok], a[ok], 1), t)


def rate_of_change(a):
    ok = np.isfinite(a)
    d = np.r_[0.0, np.diff(np.where(ok, a, 0.0))]
    d[~(ok & np.r_[False, ok[:-1]])] = 0.0
    return np.where(ok, ndimage.uniform_filter1d(d, int(2 * config.FS)), np.nan)


def scr_train(a):
    ok = np.isfinite(a)
    peaks, _ = signal.find_peaks(np.where(ok, a, 0.0), prominence=config.SCR_MIN_PROMINENCE)
    e = np.zeros(len(a))
    e[peaks] = 1.0
    return np.where(ok, ndimage.gaussian_filter1d(e, SCR_SMOOTH_S * config.FS), np.nan)


def remove_gaze(pupil, gaze):
    """Per viewer: residual of pupil after regression on gaze direction (yaw, pitch and their squares)."""
    out = {}
    for lst, (viewers, speeches, x) in pupil.items():
        gv, gs, g = gaze[lst]
        res = np.full_like(x, np.nan)
        for i, v in enumerate(viewers):
            if v not in gv:
                continue
            gi = np.full((2, len(speeches), x.shape[-1]), np.nan)
            for j, s in enumerate(speeches):
                if s in gs:
                    gi[:, j] = g[:, gv.index(v), gs.index(s)]
            y, a, b = x[0, i].ravel(), gi[0].ravel(), gi[1].ravel()
            ok = np.isfinite(y) & np.isfinite(a) & np.isfinite(b)
            if ok.sum() < 500:
                continue
            X = np.c_[a, b, a ** 2, b ** 2, np.ones(len(a))]
            beta = np.linalg.lstsq(X[ok], y[ok], rcond=None)[0]
            r = np.full(len(y), np.nan)
            r[ok] = y[ok] - X[ok] @ beta
            res[0, i] = r.reshape(len(speeches), -1)
        out[lst] = (viewers, speeches, res)
    return out


def template(x, others):
    """Mean over the given viewers, missing where fewer than ISC_MIN_TEMPLATE contribute."""
    return np.where(np.isfinite(x[others]).sum(0) >= config.ISC_MIN_TEMPLATE, np.nanmean(x[others], 0), np.nan)


def similarity(x):
    """C[viewer, own speech j, template speech k], averaged over the channel's time series."""
    n_f, n_v, n_s, _ = x.shape
    has = np.isfinite(x).any(-1).all(0)                         # viewer x speech: trial available
    size = has.sum(0).min() - 1                                 # common template size
    C = np.full((n_v, n_s, n_s), np.nan)
    for i in range(n_v):
        temps = np.full((n_f, n_s, x.shape[-1]), np.nan)
        for k in range(n_s):
            others = np.flatnonzero(has[:, k] & (np.arange(n_v) != i))
            others = rng.choice(others, size, replace=False)
            for f in range(n_f):
                temps[f, k] = template(x[f, :, k], others)
        for j in np.flatnonzero(has[i]):
            C[i, j] = np.mean([[corr(x[f, i, j], temps[f, k]) for k in range(n_s)] for f in range(n_f)], 0)
    return C, size


def analyse(data):
    """Matched vs mismatched similarity, label permutation test and decoding, lists combined."""
    rows_v, rows_s, rows_t, conf, perm_m, perm_a, sizes, sims = [], [], [], {}, [], [], {}, {}
    for lst, (viewers, speeches, x) in data.items():
        C, sizes[lst] = similarity(x)
        sims[lst] = (viewers, speeches, C)
        n_s = len(speeches)
        eye = np.eye(n_s, dtype=bool)
        have = np.isfinite(np.diagonal(C, axis1=1, axis2=2))                       # viewer x speech
        matched = np.where(have, np.diagonal(C, axis1=1, axis2=2), np.nan)
        mism = np.nanmean(np.where(eye, np.nan, C), 2)
        pred = np.where(have, np.nanargmax(np.where(np.isfinite(C), C, -np.inf), 2), -1)
        for i, v in enumerate(viewers):
            if have[i].any():
                rows_v.append(dict(list=lst, viewer=v, n_trials=have[i].sum(), matched=np.nanmean(matched[i]),
                                   mismatched=np.nanmean(mism[i]), accuracy=(pred[i][have[i]] == np.flatnonzero(have[i])).mean()))
            for j in np.flatnonzero(have[i]):
                rows_t.append(dict(list=lst, viewer=v, stimulus_id=speeches[j], isc=matched[i, j], isc_mismatched=mism[i, j],
                                   decoded_as=speeches[pred[i, j]]))
        for j, s in enumerate(speeches):
            rows_s.append(dict(list=lst, stimulus_id=s, n_viewers=have[:, j].sum(), matched=np.nanmean(matched[:, j]),
                               mismatched=np.nanmean(mism[:, j]), accuracy=(pred[:, j][have[:, j]] == j).mean()))
        cm = np.zeros((n_s, n_s))
        for i, j in zip(*np.nonzero(have)):
            cm[j, pred[i, j]] += 1
        conf[lst] = pd.DataFrame(cm / cm.sum(1, keepdims=True), index=speeches, columns=speeches)
        # permutation: each viewer's trials are paired with randomly chosen speech labels
        pm, pa, nt = np.zeros(config.N_PERM), np.zeros(config.N_PERM), 0
        for i in range(len(viewers)):
            J = np.flatnonzero(have[i])
            if not len(J):
                continue
            perms = rng.permuted(np.tile(np.arange(n_s), (config.N_PERM, 1)), axis=1)[:, J]
            pm += np.nanmean(C[i][J[None, :], perms], 1)
            pa += (pred[i][J][None, :] == perms).sum(1)
            nt += len(J)
        perm_m.append((pm, have.any(1).sum()))
        perm_a.append((pa, nt))
    v, s, t = pd.DataFrame(rows_v), pd.DataFrame(rows_s), pd.DataFrame(rows_t)
    v["difference"], s["difference"] = v.matched - v.mismatched, s.matched - s.mismatched

    def stat(lists):
        vv, ss = v[v.list.isin(lists)], s[s.list.isin(lists)]
        k = [i for i, l in enumerate(data) if l in lists]
        null_m = sum(perm_m[i][0] for i in k) / sum(perm_m[i][1] for i in k)
        null_a = sum(perm_a[i][0] for i in k) / sum(perm_a[i][1] for i in k)
        obs_m = vv.matched.mean()
        obs_a = (t[t.list.isin(lists)].stimulus_id == t[t.list.isin(lists)].decoded_as).mean()
        ci = stats.t.interval(0.95, len(vv) - 1, vv.difference.mean(), stats.sem(vv.difference))
        return dict(
            n_viewers=len(vv), n_speeches=len(ss), matched=obs_m, mismatched=vv.mismatched.mean(),
            difference=vv.difference.mean(), ci_low=ci[0], ci_high=ci[1],
            p_perm=(1 + (np.abs(null_m - null_m.mean()) >= abs(obs_m - null_m.mean())).sum()) / (1 + config.N_PERM),
            t_viewers=stats.ttest_1samp(vv.difference, 0).statistic, d_viewers=vv.difference.mean() / vv.difference.std(ddof=1),
            share_viewers_positive=(vv.difference > 0).mean(),
            t_speeches=stats.ttest_1samp(ss.difference, 0).statistic, p_speeches=stats.ttest_1samp(ss.difference, 0).pvalue,
            share_speeches_positive=(ss.difference > 0).mean(),
            accuracy=obs_a, chance=1 / 14, accuracy_null_95=np.quantile(null_a, 0.95),
            p_accuracy=(1 + (null_a >= obs_a).sum()) / (1 + config.N_PERM))
    return dict(all=stat(list(data)), **{l: stat([l]) for l in data}), v, s, t, conf, sizes, sims


def other_measures(data):
    """Pairwise and split-half ISC per speech (first time series of the channel), for comparison with earlier work."""
    rows = []
    for lst, (viewers, speeches, x) in data.items():
        for j, sp in enumerate(speeches):
            d = pd.DataFrame(x[0, :, j].T).dropna(axis=1, how="all")
            c = d.corr(min_periods=MIN_N).to_numpy()
            pair = np.nanmean(c[np.triu_indices_from(c, 1)])
            halves = []
            for _ in range(200):
                p = rng.permutation(d.shape[1])
                a, b = d.iloc[:, p[:len(p) // 2]].mean(1), d.iloc[:, p[len(p) // 2:]].mean(1)
                halves.append(corr(a.to_numpy(), b.to_numpy()))
            rows.append(dict(list=lst, stimulus_id=sp, pairwise=pair, split_half=np.nanmean(halves)))
    return pd.DataFrame(rows)


# ================================================================ run
loaded = {name: load(*spec) for name, spec in {**CHANNELS, **CHECKS}.items()}
loaded["pupil_gaze_adjusted"] = remove_gaze(loaded["pupil"], loaded["gaze"])
loaded["gsr_level_detrended"] = per_trial(loaded["gsr_level_detrended"], detrend)
loaded["gsr_level_change"] = per_trial(loaded["gsr_level_change"], rate_of_change)
loaded["gsr_scr_train"] = per_trial(loaded["gsr_scr_train"], scr_train)

summary, by_list, viewers_all, speeches_all, trials_all, confusion, other, sims_all = [], [], [], [], [], {}, [], {}
for name in [*CHANNELS, *CHECKS]:
    res, v, s, t, conf, sizes, sims_all[name] = analyse(loaded[name])
    role = "confirmatory" if name in CHANNELS else "check"
    summary.append(dict(channel=name, role=role, **res["all"]))
    by_list += [dict(channel=name, list=l, template_size=sizes[l], **res[l]) for l in sizes]
    viewers_all.append(v.assign(channel=name))
    speeches_all.append(s.assign(channel=name))
    trials_all.append(t.assign(channel=name))
    confusion[name] = conf
    o = other_measures(loaded[name]).assign(channel=name)
    other.append(o)
    print(f"{name:20s} matched {res['all']['matched']:.3f}  mismatched {res['all']['mismatched']:.3f}  "
          f"p {res['all']['p_perm']:.4f}  decoding {res['all']['accuracy']:.3f}")



def channel_weight(c, lst):
    """How well a channel separates the right talk from the others in one list: mean z-score of the right talk."""
    C = sims_all[c][lst][2]
    z = (C - np.nanmean(C, 2, keepdims=True)) / np.nanstd(C, 2, keepdims=True)
    return max(np.nanmean(np.diagonal(z, axis1=1, axis2=2)), 0.0)


combined_confusion = {}


def combined_identification(channels, weighted=False):
    """Identify the talk from several channels at once: each channel's similarities of a trial to the 14
    candidate talks are z-scored, then averaged over the channels available for that trial. With
    weighted=True each channel is weighted by how well it separates talks in the OTHER list (other viewers,
    other talks), so the weights are not fitted to the trials being identified."""
    hits, n, null = 0, 0, np.zeros(config.N_PERM)
    per_list = {}
    for lst in ("A", "B"):
        w = np.array([channel_weight(c, "B" if lst == "A" else "A") if weighted else 1.0 for c in channels])
        speeches = sims_all[channels[0]][lst][1]
        viewers = sorted(set().union(*[sims_all[c][lst][0] for c in channels]))
        Z = np.full((len(channels), len(viewers), len(speeches), len(speeches)), np.nan)
        for k, c in enumerate(channels):
            vs, sp_, C = sims_all[c][lst]
            assert sp_ == speeches
            z = (C - np.nanmean(C, 2, keepdims=True)) / np.nanstd(C, 2, keepdims=True)
            Z[k, [viewers.index(v) for v in vs]] = z
        ok = np.isfinite(Z)
        with np.errstate(invalid="ignore", divide="ignore"):          # viewer x own talk x candidate talk
            M = (np.where(ok, Z, 0.0) * w[:, None, None, None]).sum(0) / (ok * w[:, None, None, None]).sum(0)
        have = np.isfinite(M).any(2)
        pred = np.where(have, np.nanargmax(np.where(np.isfinite(M), M, -np.inf), 2), -1)
        h = int((pred == np.arange(len(speeches))[None])[have].sum())
        per_list[lst] = h / have.sum()
        cm = np.zeros((len(speeches), len(speeches)))                 # talk watched x talk assigned
        for i, j in zip(*np.nonzero(have)):
            cm[j, pred[i, j]] += 1
        combined_confusion[("_".join(channels) + ("_weighted" if weighted else ""), lst)] = pd.DataFrame(
            cm / cm.sum(1, keepdims=True), index=speeches, columns=speeches)
        hits, n = hits + h, n + int(have.sum())
        for i in range(len(viewers)):
            J = np.flatnonzero(have[i])
            if len(J):
                perms = rng.permuted(np.tile(np.arange(len(speeches)), (config.N_PERM, 1)), axis=1)[:, J]
                null += (pred[i][J][None, :] == perms).sum(1)
    return dict(channels=" + ".join(LABEL[c] for c in channels) + (", weighted" if weighted else ""), accuracy=hits / n, list_A=per_list["A"], list_B=per_list["B"],
                trials=n, null_95=np.quantile(null / n, 0.95), p=(1 + (null / n >= hits / n).sum()) / (1 + config.N_PERM))


combos = [["gaze"], ["pupil"], ["hr"], ["pupil", "hr"], ["gaze", "pupil", "hr"], ["gaze", "pupil", "hr", "gsr_phasic"]]
combined = pd.DataFrame([combined_identification(c) for c in combos]
                        + [combined_identification(c, weighted=True) for c in combos[-2:]])
combined.round(4).to_csv(OUT / "combined_identification.csv", index=False)
for (name, lst), cm in combined_confusion.items():                   # combinations of measures without skin conductance
    if "_" in name and "gsr" not in name:
        cm.round(3).to_csv(OUT / f"confusion_{name}_list{lst}.csv")

summary = pd.DataFrame(summary)
conf_rows = summary.role == "confirmatory"
p = summary.loc[conf_rows, "p_perm"].to_numpy()
order = np.argsort(p)
holm = np.empty(len(p))
holm[order] = np.maximum.accumulate(p[order] * (len(p) - np.arange(len(p)))).clip(max=1)
summary.loc[conf_rows, "p_holm"] = holm
by_list = pd.DataFrame(by_list)
viewers_all, speeches_all, trials_all, other = (pd.concat(x, ignore_index=True) for x in (viewers_all, speeches_all, trials_all, other))
summary.round(4).to_csv(OUT / "summary.csv", index=False)
by_list.round(4).to_csv(OUT / "by_list.csv", index=False)
viewers_all.round(4).to_csv(OUT / "viewers.csv", index=False)
speeches_all.round(4).to_csv(OUT / "speeches.csv", index=False)
trials_all.round(4).to_csv(OUT / "trials.csv", index=False)
other_sum = other.groupby("channel")[["pairwise", "split_half"]].agg(["mean", "min", "max"]).round(3)
other.round(4).to_csv(OUT / "other_isc_measures.csv", index=False)
for name in CHANNELS:
    for lst, cm in confusion[name].items():
        cm.round(3).to_csv(OUT / f"confusion_{name}_list{lst}.csv")

# identification per talk: for how many talks is the talk identified above chance?
per_talk = (speeches_all[speeches_all.channel.isin(CHANNELS)].groupby("channel", sort=False).accuracy
            .agg(talks_above_chance=lambda a: int((a > 1 / 14).sum()), median="median", lowest="min", highest="max"))
per_talk.round(3).to_csv(OUT / "identification_per_talk.csv")

# do talks differ consistently in the number of skin conductance responses? (viewer-centred rate, random halves of viewers)
g = pd.read_csv(config.ANALYSIS / "gsr_trials.csv")
g = g[g.gsr_usable & g.gsr_viewer_usable].copy()
g["rate_c"] = g.scr_per_min - g.groupby("viewer").scr_per_min.transform("mean")
halves = []
for _ in range(1000):
    r_l = []
    for lst, gl in g.groupby("list"):
        vs = gl.viewer.unique()
        h = set(rng.choice(vs, len(vs) // 2, replace=False))
        a, b = gl[gl.viewer.isin(h)].groupby("stimulus_id").rate_c.mean(), gl[~gl.viewer.isin(h)].groupby("stimulus_id").rate_c.mean()
        r_l.append(np.corrcoef(a, b.reindex(a.index))[0, 1])
    halves.append(np.mean(r_l))
scr = dict(mean=g.scr_per_min.mean(), sd=g.scr_per_min.std(), share_zero=(g.scr_per_min == 0).mean(),
           half_r=np.mean(halves), half_lo=np.quantile(halves, .025), half_hi=np.quantile(halves, .975))
pd.DataFrame([scr]).round(4).to_csv(OUT / "skin_conductance_responses.csv", index=False)

# ================================================================ figure
fig, ax = plt.subplots(3, 4, figsize=(15, 10.5), gridspec_kw=dict(height_ratios=[1, 1.15, 1.15]))
for c, name in enumerate(CHANNELS):
    v = viewers_all[viewers_all.channel == name]
    r = summary[summary.channel == name].iloc[0]
    a = ax[0, c]
    for _, row in v.iterrows():
        a.plot([0, 1], [row.mismatched, row.matched], color="0.75", lw=0.6, zorder=1)
    a.scatter(np.zeros(len(v)), v.mismatched, s=10, color="0.45", zorder=2)
    a.scatter(np.ones(len(v)), v.matched, s=10, color="#2a6fbb", zorder=2)
    a.plot([0, 1], [v.mismatched.mean(), v.matched.mean()], color="k", lw=2.5, marker="o", zorder=3)
    a.axhline(0, color="k", lw=0.5)
    a.set_xticks([0, 1], ["different speech", "same speech"])
    a.set_xlim(-0.4, 1.4)
    a.set_title(f"{LABEL[name]}\nsame {r.matched:.2f} vs different {r.mismatched:.2f}, p = {r.p_perm:.4f}".replace("p = 0.0001", "p < .001"), fontsize=10)
    if c == 0:
        a.set_ylabel("correlation with the other viewers\n(one line per viewer)")
    for row, lst in enumerate(sorted(confusion[name]), 1):
        cm = confusion[name][lst]
        acc = by_list[(by_list.channel == name) & (by_list.list == lst)].accuracy.iloc[0]
        im = ax[row, c].imshow(cm.to_numpy(), vmin=0, vmax=max(0.5, np.nanmax(cm.to_numpy())), cmap="Blues")
        ax[row, c].set_title(f"list {lst}: {acc:.0%} of trials identified (chance 7%)", fontsize=9)
        ax[row, c].set_xticks([]); ax[row, c].set_yticks([])
        if c == 0:
            ax[row, c].set_ylabel("speech watched")
        if row == 2:
            ax[row, c].set_xlabel("speech assigned")
fig.suptitle("H1: speech-specific shared responses (5–60 s)", fontsize=13)
fig.tight_layout()
fig.savefig(OUT / "fig_h1.png", dpi=130)

# ================================================================ report
def line(r):
    return (f"| {LABEL.get(r.channel, r.channel)} | {r.n_viewers} | {r.matched:.3f} | {r.mismatched:.3f} | {r.difference:.3f} "
            f"[{r.ci_low:.3f}, {r.ci_high:.3f}] | {r.d_viewers:.2f} | {r.share_viewers_positive:.0%} | {r.share_speeches_positive:.0%} | "
            f"{'< .001' if r.p_perm < .001 else f'{r.p_perm:.3f}'} | {r.accuracy:.1%} |")

head = "| Channel | Viewers | Same speech | Different speech | Difference [95% CI] | d | Viewers > 0 | Speeches > 0 | p (permutation) | Trials identified |\n|---|---|---|---|---|---|---|---|---|---|"
conf_s, chk = summary[conf_rows], summary[~conf_rows]
bl = by_list[by_list.channel.isin(CHANNELS)]
report = f"""# H1: speech-specific shared responses

Written by `scripts/03_isc.py`. Window {config.WINDOW_S[0]:.0f}–{config.WINDOW_S[1]:.0f} s; {config.N_PERM} label permutations within viewer; two-sided.
"Same speech": correlation of a viewer's time course with the mean of other viewers of that speech. "Different speech": with the mean of other viewers of each other speech of the list. Chance for identifying the speech is 7.1 %.

## Confirmatory channels

{head}
{chr(10).join(line(r) for r in conf_s.itertuples())}

Holm-adjusted p across the four channels: {', '.join(f'{LABEL[r.channel]} {"< .001" if r.p_holm < .001 else f"{r.p_holm:.3f}"}' for r in conf_s.itertuples())}.
With speeches as the unit (n = 28): {', '.join(f'{LABEL[r.channel]} t = {r.t_speeches:.2f}, p {"< .001" if r.p_speeches < .001 else f"= {r.p_speeches:.3f}"}' for r in conf_s.itertuples())}.

## Per list (two audiences, two sets of speeches)

| Channel | List | Viewers | Template size | Same | Different | Difference | p | Trials identified |
|---|---|---|---|---|---|---|---|---|
{chr(10).join(f'| {LABEL[r.channel]} | {r.list} | {r.n_viewers} | {r.template_size} | {r.matched:.3f} | {r.mismatched:.3f} | {r.difference:.3f} | {"< .001" if r.p_perm < .001 else f"{r.p_perm:.3f}"} | {r.accuracy:.1%} |' for r in bl.itertuples())}

## Identifying the talk from several channels together
Each channel's similarities of a trial to the 14 candidate talks are z-scored and averaged over channels; the talk with the highest value is chosen. "Weighted": each channel counts in proportion to how well it separates talks in the other list (other viewers, other talks). Chance is 7.1 %.

| Channels | Trials identified | List A | List B | Trials | p |
|---|---|---|---|---|---|
{chr(10).join(f'| {r.channels} | {r.accuracy:.1%} | {r.list_A:.1%} | {r.list_B:.1%} | {r.trials} | {"< .001" if r.p < .001 else f"{r.p:.3f}"} |' for r in combined.itertuples())}

## Identification per talk
Share of a talk's viewers for whom that talk was identified, summarized over the 28 talks (chance 1/14 = 7.1%).

| Channel | Talks above chance | Median | Lowest | Highest |
|---|---|---|---|---|
{chr(10).join(f'| {LABEL[c]} | {int(r.talks_above_chance)} of 28 | {r["median"]:.0%} | {r.lowest:.0%} | {r.highest:.0%} |' for c, r in per_talk.iterrows())}

## Checks

{head}
{chr(10).join(line(r) for r in chk.itertuples())}

"Pupil, gaze-adjusted" is the pupil trace after removing, per viewer, what follows gaze direction.

Skin conductance in other forms: the level (tonic), the level with the linear decline of each recording removed, the rate of change of the level (2 s running mean), and discrete responses (peaks of the phasic component with prominence of at least {config.SCR_MIN_PROMINENCE:g} viewer SD) as an event series smoothed with a {SCR_SMOOTH_S:g} s Gaussian. The rate-of-change row is one of four additional forms examined and is not corrected for that.
Skin conductance responses: {scr["mean"]:.1f} per minute on average (SD {scr["sd"]:.1f}); {scr["share_zero"]:.0%} of recordings have none. Talks do not differ consistently in the number of responses: correlation of talk means between random halves of the viewers r = {scr["half_r"]:.2f} (95% of splits {scr["half_lo"]:.2f} to {scr["half_hi"]:.2f}).

## Other ISC measures, for comparison with earlier work (mean over speeches, range)

| Channel | Pairwise | Split-half |
|---|---|---|
{chr(10).join(f'| {LABEL.get(c, c)} | {r[("pairwise", "mean")]:.3f} ({r[("pairwise", "min")]:.3f} to {r[("pairwise", "max")]:.3f}) | {r[("split_half", "mean")]:.3f} ({r[("split_half", "min")]:.3f} to {r[("split_half", "max")]:.3f}) |' for c, r in other_sum.loc[[*CHANNELS, *CHECKS]].iterrows())}

Gaze here is the horizontal component. These measures include the response that all speeches share; they are not evidence for H1 by themselves.
"""
(OUT / "report.md").write_text(report)
print(report)
