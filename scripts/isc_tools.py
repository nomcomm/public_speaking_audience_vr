"""Shared pieces of the inter-subject correlation analyses (03_isc.py, 03_strength.py)."""
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

import config

T = np.arange(int(config.SPEECH_S * config.FS)) / config.FS
WIN = (T >= config.WINDOW_S[0]) & (T < config.WINDOW_S[1])
MIN_N = int(config.ISC_MIN_OVERLAP * WIN.sum())

# channel -> (trial table, time-series files); several files = correlations averaged
CHANNELS = {
    "gaze": ("gaze", ["gaze_yaw", "gaze_pitch"]),
    "pupil": ("pupil", ["pupil_z"]),
    "hr": ("hr", ["hr_bpm"]),
    "gsr_phasic": ("gsr", ["gsr_phasic_z"]),
}
LABEL = {"gaze": "Gaze", "pupil": "Pupil", "hr": "Heart rate", "gsr_phasic": "Skin conductance",
         "pupil_gaze_adjusted": "Pupil, gaze-adjusted", "gaze_horizontal": "Gaze, horizontal only",
         "gaze_vertical": "Gaze, vertical only", "gsr_level": "Skin conductance level",
         "gsr_level_detrended": "Skin conductance level, decline removed", "gsr_level_change": "Skin conductance level, rate of change",
         "gsr_scr_train": "Skin conductance responses (event series)"}


def load(table, files, select=None):
    """Dict list -> (viewers, speeches, array [file, viewer, speech, time]) with unusable trials missing.

    select: optional function(trial table, table name) -> boolean mask, replacing the stored usable flags."""
    tr = pd.read_csv(config.ANALYSIS / f"{table}_trials.csv")
    tr = tr[tr[f"{table}_usable"] & tr[f"{table}_viewer_usable"]] if select is None else tr[select(tr, table)]
    series = [pd.read_csv(config.ANALYSIS / "timeseries" / f"{f}.csv").set_index(["viewer", "stimulus_id"]) for f in files]
    out = {}
    for lst, g in tr.groupby("list"):
        viewers, speeches = sorted(g.viewer.unique()), sorted(g.stimulus_id.unique())
        x = np.full((len(files), len(viewers), len(speeches), WIN.sum()), np.nan)
        for r in g.itertuples():
            for f, s in enumerate(series):
                x[f, viewers.index(r.viewer), speeches.index(r.stimulus_id)] = s.loc[(r.viewer, r.stimulus_id)].to_numpy()[WIN]
        out[lst] = (viewers, speeches, x)
    return out


def corr(a, b):
    ok = np.isfinite(a) & np.isfinite(b)
    if ok.sum() < MIN_N:
        return np.nan
    a, b = a[ok] - a[ok].mean(), b[ok] - b[ok].mean()
    d = np.sqrt((a @ a) * (b @ b))
    return (a @ b) / d if d > 0 else np.nan


def row_corr(a, b, min_n=MIN_N):
    """Correlation of matching rows of a and b, ignoring time points missing in either."""
    ok = np.isfinite(a) & np.isfinite(b)
    n = ok.sum(-1)
    a0, b0 = np.where(ok, a, 0.0), np.where(ok, b, 0.0)
    with np.errstate(invalid="ignore", divide="ignore"):
        a0 = np.where(ok, a0 - a0.sum(-1, keepdims=True) / n[..., None], 0.0)
        b0 = np.where(ok, b0 - b0.sum(-1, keepdims=True) / n[..., None], 0.0)
        r = (a0 * b0).sum(-1) / np.sqrt((a0 ** 2).sum(-1) * (b0 ** 2).sum(-1))
    return np.where(n >= min_n, r, np.nan)


def specific_isc(x, rows=None, min_n=MIN_N):
    """Speech-specific ISC [viewer, speech] for one time series x [viewer, speech, time].

    For each trial: correlation with the mean of the other viewers of the SAME speech, minus the mean
    correlation with the other viewers' means for each DIFFERENT speech of the list. Whatever all speeches
    have in common cancels, and the value is zero on average when nothing is specific to the speech.
    Templates never contain the viewer. `rows`: boolean [viewer, speech] mask of the viewers forming the
    audience for each speech (default: all with data); viewers outside it get no value for that speech.
    """
    have = np.isfinite(x).any(-1)
    rows = have if rows is None else rows & have
    xs = np.where(rows[..., None], x, np.nan)
    ok = np.isfinite(xs)
    x0 = np.where(ok, xs, 0.0)
    n_other = ok.sum(0)[None] - ok
    with np.errstate(invalid="ignore", divide="ignore"):
        temp = np.where(n_other >= config.ISC_MIN_TEMPLATE, (x0.sum(0)[None] - x0) / n_other, np.nan)   # [viewer, speech, time]
    n_s = x.shape[1]
    c = np.stack([row_corr(np.broadcast_to(xs[:, j][:, None], temp.shape), temp, min_n) for j in range(n_s)], 1)  # [viewer, own j, template k]
    eye = np.eye(n_s, dtype=bool)
    matched = np.diagonal(c, axis1=1, axis2=2)
    with np.errstate(invalid="ignore"):
        mismatched = np.nanmean(np.where(eye, np.nan, c), 2)
    return np.where(rows, matched - mismatched, np.nan)


def specific_isc_equal(x, rng, n_draws=20, min_n=MIN_N):
    """As specific_isc, with the same audience size for every speech (random subsets, averaged over draws)."""
    have = np.isfinite(x).any(-1)
    size = have.sum(0).min()
    acc, cnt = np.zeros(have.shape), np.zeros(have.shape)
    for _ in range(n_draws):
        rows = np.zeros_like(have)
        for j in range(have.shape[1]):
            rows[rng.choice(np.flatnonzero(have[:, j]), size, replace=False), j] = True
        r = specific_isc(x, rows, min_n)
        ok = np.isfinite(r)
        acc[ok] += r[ok]
        cnt[ok] += 1
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(cnt > 0, acc / cnt, np.nan), size


def z_in_list(df, col):
    return df.groupby("list")[col].transform(lambda s: (s - s.mean()) / s.std(ddof=1))


def partial_r(df, y, x):
    """Speech-level association of y and x with list held constant: partial r, 95% CI, p, n."""
    d = df.dropna(subset=[y, x])
    fit = smf.ols(f"{y} ~ {x} + C(list)", d).fit()
    t, dof = fit.tvalues[x], fit.df_resid
    r = t / np.sqrt(t ** 2 + dof)
    half = 1.96 / np.sqrt(dof - 1)
    return dict(r=r, ci_low=np.tanh(np.arctanh(r) - half), ci_high=np.tanh(np.arctanh(r) + half), p=fit.pvalues[x], n=len(d))
