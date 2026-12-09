"""Pupil: cleaned pupil diameter at 10 Hz, normalized within viewer.

Steps per trial: samples without a detected pupil, outside a plausible range, or changing implausibly
fast are removed; samples next to a blink or dropout are removed as well (partly closed lid); the rest
is averaged in 10 Hz bins; gaps of blink length are interpolated, longer gaps stay missing.
No luminance correction: stimulus-driven pupil responses are signal here (Schmälzle et al., 2026, JMP).
Normalization is within viewer across the whole session (z-score), never within trial.

Inputs:  data/01_processed_data/trial_manifest.csv, raw Vizard trial logs, gaze_{yaw,pitch}.csv
Outputs: data/01_processed_data/pupil_trials.csv   one row per trial: validity, blinks, level, change
         data/01_processed_data/pupil_z.csv        10 Hz, one row per trial, columns t0.0 ... t59.9
         results/pupil/                            quality report and tables
"""
import warnings

import numpy as np
import pandas as pd

import config
from vizard_log import fill_short_gaps, read_trial, trial_path

warnings.filterwarnings("ignore", message="(Mean of empty slice|All-NaN slice encountered|Degrees of freedom)")

PRE = 5.0                                              # seconds read before speech onset
N_PRE, N = int(PRE * config.FS), int(config.SPEECH_S * config.FS)
T_ALL = (np.arange(N_PRE + N) - N_PRE) / config.FS     # -5.0 ... 59.9
T = T_ALL[N_PRE:]
WIN = (T >= config.WINDOW_S[0]) & (T < config.WINDOW_S[1])
BASE = (T_ALL >= config.PUPIL_BASELINE_S[0]) & (T_ALL < config.PUPIL_BASELINE_S[1])
OUT = config.RESULTS / "pupil"
OUT.mkdir(parents=True, exist_ok=True)


def clean_and_bin(s):
    """Returns the 10 Hz trace (mm) over -5...60 s and counts of what was removed (speech period only)."""
    t, p = s.t.to_numpy(), s.pupil.to_numpy()
    speech = t >= 0
    lost = ~((p >= config.PUPIL_RANGE_MM[0]) & (p <= config.PUPIL_RANGE_MM[1]))
    # speed outliers among detected samples
    fast = np.zeros(len(p), bool)
    idx = np.flatnonzero(~lost)
    if len(idx) > 10:
        speed = np.abs(np.diff(p[idx]) / np.maximum(np.diff(t[idx]), 1e-3))
        near = np.diff(t[idx]) < 0.2
        med = np.median(speed[near])
        mad = np.median(np.abs(speed[near] - med))
        jump = near & (speed > med + config.PUPIL_SPEED_MADS * max(mad, 1e-3))
        fast[idx[1:][jump]] = True
        fast[idx[:-1][jump]] = True
    bad = lost | fast
    # padding: remove samples within PUPIL_PAD_S of a removed sample
    padded = np.zeros(len(p), bool)
    if bad.any():
        tb = t[bad]
        j = np.searchsorted(tb, t)
        d_prev = np.where(j > 0, t - tb[np.clip(j - 1, 0, len(tb) - 1)], np.inf)
        d_next = np.where(j < len(tb), tb[np.clip(j, 0, len(tb) - 1)] - t, np.inf)
        padded = ~bad & (np.minimum(d_prev, d_next) <= config.PUPIL_PAD_S)
    keep = ~bad & ~padded
    # blinks: dropouts of blink length during the speech, measured between the surrounding detected samples
    n_blinks, k = 0, np.flatnonzero(~lost & speech)
    by_window = [np.nan] * 3
    if len(k) > 1:
        gaps = np.diff(t[k])
        is_blink = (gaps >= config.BLINK_S[0] + 0.07) & (gaps <= config.BLINK_S[1] + 0.07)
        n_blinks = int(is_blink.sum())
        start = t[k][:-1][is_blink]                                      # blink onsets, for the three analysis windows
        edges = np.linspace(config.WINDOW_S[0], config.WINDOW_S[1], 4)
        by_window = [((start >= a) & (start < b)).sum() / ((b - a) / 60) for a, b in zip(edges[:-1], edges[1:])]
    b = np.floor((t + PRE) * config.FS).astype(int)
    trace = pd.Series(p[keep]).groupby(b[keep]).mean().reindex(range(N_PRE + N)).to_numpy()
    measured = np.isfinite(trace)
    trace = fill_short_gaps(trace, config.PUPIL_MAX_GAP_BINS)
    n = max(speech.sum(), 1)
    return trace, measured, dict(et_fs=speech.sum() / config.SPEECH_S, share_not_detected=(lost & speech).sum() / n,
                                 share_speed=(fast & ~lost & speech).sum() / n, share_padded=(padded & speech).sum() / n,
                                 n_blinks=n_blinks, blinks_w1=by_window[0], blinks_w2=by_window[1], blinks_w3=by_window[2])


# ---------------------------------------------------------------- read and clean all trials
m = pd.read_csv(config.PROCESSED / "trial_manifest.csv")
m = m[m.has_vizard & m.onset_unix.notna()].reset_index(drop=True)
mm = np.full((len(m), N_PRE + N), np.nan)
measured = np.zeros((len(m), N_PRE + N), bool)
info = []
for i, r in m.iterrows():
    s = read_trial(trial_path(r.folder, r.trial_position), r.onset_unix, -PRE, config.SPEECH_S)
    mm[i], measured[i], d = clean_and_bin(s)
    info.append(d)
m = pd.concat([m, pd.DataFrame(info)], axis=1)

# ---------------------------------------------------------------- validity and exclusions (speech period)
m["pupil_measured_share"] = measured[:, N_PRE:].mean(1)            # before interpolation
m["pupil_valid_share"] = np.isfinite(mm[:, N_PRE:]).mean(1)        # after interpolating blink-length gaps
m["pupil_usable"] = m.pupil_valid_share >= 1 - config.MAX_INVALID
n_usable = m[m.pupil_usable].groupby("viewer").size().reindex(m.viewer).fillna(0).to_numpy()
m["pupil_viewer_usable"] = n_usable >= config.MIN_TRIALS
m["pupil_exclusion_reason"] = np.select(
    [~m.pupil_usable, ~m.pupil_viewer_usable],
    [f"more than {config.MAX_INVALID:.0%} of the speech without valid pupil", f"viewer has fewer than {config.MIN_TRIALS} usable trials"],
    default="")
use = (m.pupil_usable & m.pupil_viewer_usable).to_numpy()

# ---------------------------------------------------------------- normalize within viewer across the session
viewers = m.viewer.to_numpy()
stats = pd.DataFrame({v: (np.nanmean(mm[(viewers == v) & m.pupil_usable.to_numpy(), N_PRE:]),
                          np.nanstd(mm[(viewers == v) & m.pupil_usable.to_numpy(), N_PRE:]))
                      for v in np.unique(viewers)}, index=["mean_mm", "sd_mm"]).T
m["pupil_viewer_mean_mm"] = stats.mean_mm.reindex(viewers).to_numpy()
m["pupil_viewer_sd_mm"] = stats.sd_mm.reindex(viewers).to_numpy()
z = (mm - m.pupil_viewer_mean_mm.to_numpy()[:, None]) / m.pupil_viewer_sd_mm.to_numpy()[:, None]
zs = z[:, N_PRE:]

# ---------------------------------------------------------------- trial measures
m["blinks_per_min"] = m.n_blinks / (config.SPEECH_S / 60)
m["pupil_mean_z"] = np.nanmean(np.where(WIN, zs, np.nan), 1)
m["pupil_sd_z"] = np.nanstd(np.where(WIN, zs, np.nan), 1)
base_ok = np.isfinite(z[:, BASE]).mean(1) >= 0.5
m["pupil_baseline_z"] = np.where(base_ok, np.nanmean(z[:, BASE], 1), np.nan)
m["pupil_change_z"] = m.pupil_mean_z - m.pupil_baseline_z

keep = ["viewer", "stimulus_id", "list", "trial_position", "viewer_status", "et_fs", "share_not_detected",
        "share_speed", "share_padded", "pupil_measured_share", "pupil_valid_share", "pupil_usable",
        "pupil_viewer_usable", "pupil_exclusion_reason", "blinks_per_min", "blinks_w1", "blinks_w2", "blinks_w3", "pupil_viewer_mean_mm",
        "pupil_viewer_sd_mm", "pupil_baseline_z", "pupil_mean_z", "pupil_sd_z", "pupil_change_z"]
m[keep].round(4).to_csv(config.PROCESSED / "pupil_trials.csv", index=False)
pd.concat([m[["viewer", "stimulus_id"]], pd.DataFrame(zs, columns=[f"t{t:.1f}" for t in T]).round(3)], axis=1) \
    .to_csv(config.PROCESSED / "pupil_z.csv", index=False)

# ================================================================ quality report
u = m[use]
excl = m.pupil_exclusion_reason.replace("", "used").value_counts().rename_axis("status").reset_index(name="trials")
excl.to_csv(OUT / "exclusions.csv", index=False)
pos = m.assign(third=pd.cut(m.trial_position, [0, 5, 10, 14], labels=["1-5", "6-10", "11-14"])) \
    .groupby("third", observed=True).agg(valid=("pupil_valid_share", "mean"), dropped=("pupil_usable", lambda x: 1 - x.mean()),
                                         blinks=("blinks_per_min", "median"), level=("pupil_mean_z", "mean"))

# generic time course: mean over usable trials, per list (what every speech has in common)
edges = [(-2, 0), (0, 2), (2, 5), (5, 20), (20, 40), (40, 60)]
gen = pd.DataFrame({lst: [np.nanmean(z[use & (m.list == lst).to_numpy()][:, (T_ALL >= a) & (T_ALL < b)]) for a, b in edges]
                    for lst in ("A", "B")}, index=[f"{a} to {b} s" for a, b in edges])
gen.index.name = "period"
gen.round(3).to_csv(OUT / "generic_time_course.csv")
from physio_log import speech_timecourses
speech_timecourses(m, use, {"pupil": z}, OUT / "speech_timecourses.csv")

sp = u.groupby(["list", "stimulus_id"]).agg(n_viewers=("viewer", "size"), pupil_mean_z=("pupil_mean_z", "mean"),
                                           pupil_change_z=("pupil_change_z", "mean"), blinks_per_min=("blinks_per_min", "mean")).reset_index()
sp.round(3).to_csv(OUT / "speech_summary.csv", index=False)

# how much of each viewer's pupil trace follows gaze direction (lid/foreshortening and local luminance)
gy = pd.read_csv(config.PROCESSED / "gaze_yaw.csv").set_index(["viewer", "stimulus_id"]).reindex(
    pd.MultiIndex.from_frame(m[["viewer", "stimulus_id"]])).to_numpy()
gp = pd.read_csv(config.PROCESSED / "gaze_pitch.csv").set_index(["viewer", "stimulus_id"]).reindex(
    pd.MultiIndex.from_frame(m[["viewer", "stimulus_id"]])).to_numpy()
r2 = {}
for v in u.viewer.unique():
    k = use & (viewers == v)
    y, a, b = zs[k][:, WIN].ravel(), gy[k][:, WIN].ravel(), gp[k][:, WIN].ravel()
    ok = np.isfinite(y) & np.isfinite(a) & np.isfinite(b)
    if ok.sum() > 500:
        X = np.c_[a[ok], b[ok], a[ok] ** 2, b[ok] ** 2, np.ones(ok.sum())]
        res = y[ok] - X @ np.linalg.lstsq(X, y[ok], rcond=None)[0]
        r2[v] = 1 - res.var() / y[ok].var()
r2 = pd.Series(r2)

q = lambda s: f"{s.median():.3f} (10th–90th percentile {s.quantile(.1):.3f}–{s.quantile(.9):.3f})"
report = f"""# Pupil preprocessing and quality

Written by `scripts/01_preprocess_pupil.py`. Speech period 0–60 s; measures over {config.WINDOW_S[0]:.0f}–{config.WINDOW_S[1]:.0f} s.

## Data
- {len(m)} trials, {m.viewer.nunique()} viewers. Eye-tracker rate: median {m.et_fs.median():.1f} Hz. One pupil value per sample (the headset's combined estimate).
- Share of samples removed per trial (medians): pupil not detected or out of range {m.share_not_detected.median():.3f}; implausible speed {m.share_speed.median():.4f}; next to a dropout (±{config.PUPIL_PAD_S * 1000:.0f} ms) {m.share_padded.median():.3f}.
- Blinks (dropouts of {config.BLINK_S[0]}–{config.BLINK_S[1]} s): {q(u.blinks_per_min)} per minute.
- 10 Hz bins with data before interpolation: {q(m.pupil_measured_share)}; after interpolating gaps ≤ {config.PUPIL_MAX_GAP_BINS / config.FS:.1f} s: {q(m.pupil_valid_share)}.

## Exclusions
- {'; '.join(f'{r.status}: {r.trials}' for r in excl.itertuples())}.
- Viewers dropped: {', '.join(sorted(m.loc[~m.pupil_viewer_usable, 'viewer'].unique())) or 'none'}.
- Used: {use.sum()} trials, {u.viewer.nunique()} viewers, {u.groupby('stimulus_id').size().min()}–{u.groupby('stimulus_id').size().max()} viewers per speech.

## Over the session

| Trials | Valid share | Trials dropped | Blinks per min (median) | Pupil level (z) |
|---|---|---|---|---|
{chr(10).join(f'| {i} | {r.valid:.3f} | {r.dropped:.3f} | {r.blinks:.1f} | {r.level:+.2f} |' for i, r in pos.iterrows())}

## Normalization
Viewer mean diameter {q(stats.mean_mm.dropna())} mm; viewer SD across the session {q(stats.sd_mm.dropna())} mm.

## Generic time course (mean z over all speeches of a list)

| Period | List A | List B |
|---|---|---|
{chr(10).join(f'| {i} | {r.A:+.2f} | {r.B:+.2f} |' for i, r in gen.iterrows())}

## Pupil and gaze direction
Share of a viewer's pupil variance (5–60 s, all trials) explained by gaze direction (horizontal, vertical and their squares): {q(r2)}; n = {len(r2)} viewers. This is the part that the gaze-adjusted ISC check in `03_isc.py` removes.

## Speeches
Speech means of pupil level range from {sp.pupil_mean_z.min():+.2f} to {sp.pupil_mean_z.max():+.2f} z; of change from baseline from {sp.pupil_change_z.min():+.2f} to {sp.pupil_change_z.max():+.2f} z. Baseline ({config.PUPIL_BASELINE_S[0]:.0f} to {config.PUPIL_BASELINE_S[1]:.0f} s) available in {m.pupil_baseline_z.notna().mean():.1%} of trials.
"""
(OUT / "report.md").write_text(report)
print(report)
