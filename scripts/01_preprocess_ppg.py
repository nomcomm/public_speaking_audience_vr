"""Heart rate from the finger PPG (IOM sensor), at 10 Hz.

The PPG is band-pass filtered, pulse peaks are detected (peaks that stand out against the local signal range), and each interval between successive peaks is
accepted or rejected (plausible duration, close to its neighbours). Heart rate is 60 / interval, placed
at the interval's midpoint and interpolated to 10 Hz; it is left missing where accepted beats are more
than HR_MAX_GAP_S apart. A trial is used if accepted intervals cover at least MIN_BEAT_COVERAGE of the speech.
The headset's own heart-rate estimate (Vizard log) serves as an independent check of trial means.

Inputs:  data/01_processed_data/trial_manifest.csv, raw IOM files, raw Vizard trial logs (headset HR)
Outputs: data/01_processed_data/hr_trials.csv   one row per trial: beat quality, mean, baseline, change
         data/01_processed_data/hr_bpm.csv      10 Hz, one row per trial, columns t0.0 ... t59.9
         results/hr/                            quality report and tables
"""
import warnings

import numpy as np
import pandas as pd
from scipy import interpolate, signal

import config
from physio_log import BASE, FS_RAW, N, N_PRE, T, T_ALL, WIN, read_physio, session_table, speech_timecourses, usable_flags
from vizard_log import read_trial, trial_path

warnings.filterwarnings("ignore", message="(Mean of empty slice|All-NaN slice encountered|Degrees of freedom)")
OUT = config.RESULTS / "hr"
OUT.mkdir(parents=True, exist_ok=True)
FS_UP = FS_RAW * config.PPG_UPSAMPLE
SOS = signal.butter(3, config.PPG_BAND_HZ, btype="band", fs=FS_UP, output="sos")


def heart_rate(t, ppg):
    """10 Hz heart rate over -5...60 s, plus beat statistics for the speech period."""
    grid = np.arange(t[0], t[-1], 1 / FS_UP)
    x = signal.sosfiltfilt(SOS, interpolate.PchipInterpolator(t, ppg)(grid))
    # the device signal has a sharp systolic peak followed by an undershoot and a smaller second bump;
    # a peak counts as a pulse if it stands out against the local signal range, so the second bump is ignored
    w = int(3 * FS_UP)
    xs = pd.Series(x)
    local_range = (xs.rolling(w, center=True, min_periods=w // 3).quantile(0.95)
                   - xs.rolling(w, center=True, min_periods=w // 3).quantile(0.05)).to_numpy()
    peaks, props = signal.find_peaks(x, distance=int(config.IBI_RANGE_S[0] * FS_UP), prominence=0)
    peaks = peaks[props["prominences"] >= config.PPG_MIN_PROMINENCE * local_range[peaks]]
    # the recording ends within half a second of the speech; the filter is unreliable at the very end
    peaks = peaks[(grid[peaks] > grid[0] + config.PPG_EDGE_S) & (grid[peaks] < grid[-1] - config.PPG_EDGE_S)]
    bt = grid[peaks]
    ibi = np.diff(bt)
    if len(ibi) < 10:
        return np.full(N_PRE + N, np.nan), dict(n_beats=len(bt), beat_coverage=0.0, share_rejected=1.0)
    local = pd.Series(ibi).rolling(11, center=True, min_periods=4).median().to_numpy()
    good = (ibi >= config.IBI_RANGE_S[0]) & (ibi <= config.IBI_RANGE_S[1]) & (np.abs(ibi - local) <= config.IBI_MAX_DEV * local)
    mid, hr = (bt[:-1] + bt[1:])[good] / 2, 60 / ibi[good]
    out = np.full(N_PRE + N, np.nan)
    if len(mid) > 2:
        out = np.interp(T_ALL, mid, hr, left=np.nan, right=np.nan)
        nxt = np.searchsorted(mid, T_ALL).clip(1, len(mid) - 1)
        out[(mid[nxt] - mid[nxt - 1]) > config.HR_MAX_GAP_S] = np.nan
    # share of the speech covered by accepted intervals
    a, b = np.clip(bt[:-1][good], 0, config.SPEECH_S), np.clip(bt[1:][good], 0, config.SPEECH_S)
    in_speech = (bt[1:] > 0) & (bt[:-1] < config.SPEECH_S)
    return out, dict(n_beats=int(in_speech.sum()), beat_coverage=(b - a).sum() / config.SPEECH_S,
                     share_rejected=1 - good[in_speech].mean() if in_speech.any() else 1.0)


m = pd.read_csv(config.PROCESSED / "trial_manifest.csv")
m = m[m.physio_usable & m.onset_unix.notna()].reset_index(drop=True)
bpm = np.full((len(m), N_PRE + N), np.nan)
info = []
for i, r in m.iterrows():
    t, _, ppg = read_physio(r.folder, r.viewer, r.stimulus_id, r.physio_start_rel_onset_s)
    k = (t >= -7.5) & (t < config.SPEECH_S + 0.5)
    bpm[i], d = heart_rate(t[k], ppg[k])
    d["ppg_sd"] = ppg[k].std()
    if r.has_vizard:                                    # headset heart rate, mean over the speech
        h = read_trial(trial_path(r.folder, r.trial_position), r.onset_unix).headset_hr
        h = h[h > 0]
        d["headset_hr"] = h.mean() if len(h) > 100 else np.nan
    info.append(d)
m = pd.concat([m, pd.DataFrame(info)], axis=1)

speech = bpm[:, N_PRE:]
m["hr_valid_share"] = np.isfinite(speech).mean(1)
m["hr_usable"] = (m.beat_coverage >= config.MIN_BEAT_COVERAGE) & (m.hr_valid_share >= 1 - config.MAX_INVALID)
use = usable_flags(m, m.hr_usable, "hr")
m["hr_exclusion_reason"] = np.select(
    [~m.hr_usable, ~m.hr_viewer_usable],
    [f"accepted beats cover less than {config.MIN_BEAT_COVERAGE:.0%} of the speech", f"viewer has fewer than {config.MIN_TRIALS} usable trials"],
    default="")

m["hr_mean"] = np.nanmean(np.where(WIN, speech, np.nan), 1)
m["hr_sd"] = np.nanstd(np.where(WIN, speech, np.nan), 1)
base_ok = np.isfinite(bpm[:, BASE]).mean(1) >= 0.5
m["hr_baseline"] = np.where(base_ok, np.nanmean(bpm[:, BASE], 1), np.nan)
m["hr_change"] = m.hr_mean - m.hr_baseline
m["hr_viewer_mean"] = m[use].groupby("viewer").hr_mean.mean().reindex(m.viewer).to_numpy()

keep = ["viewer", "stimulus_id", "list", "trial_position", "viewer_status", "n_beats", "beat_coverage", "share_rejected",
        "hr_valid_share", "hr_usable", "hr_viewer_usable", "hr_exclusion_reason", "hr_viewer_mean", "hr_baseline",
        "hr_mean", "hr_sd", "hr_change", "headset_hr"]
m[keep].round(4).to_csv(config.PROCESSED / "hr_trials.csv", index=False)
pd.concat([m[["viewer", "stimulus_id"]], pd.DataFrame(speech, columns=[f"t{t:.1f}" for t in T]).round(2)], axis=1) \
    .to_csv(config.PROCESSED / "hr_bpm.csv", index=False)

# ================================================================ quality report
u = m[use]
excl = m.hr_exclusion_reason.replace("", "used").value_counts().rename_axis("status").reset_index(name="trials")
excl.to_csv(OUT / "exclusions.csv", index=False)
pos = session_table(m, "beat_coverage", "hr_usable", dict(hr=("hr_mean", "mean")))
edges = [(-5, 0), (0, 2), (2, 5), (5, 20), (20, 40), (40, 60)]
dev = bpm - m.hr_viewer_mean.to_numpy()[:, None]
gen = pd.DataFrame({lst: [np.nanmean(dev[use & (m.list == lst).to_numpy()][:, (T_ALL >= a) & (T_ALL < b)]) for a, b in edges]
                    for lst in ("A", "B")}, index=[f"{a} to {b} s" for a, b in edges])
gen.index.name = "period"
gen.round(3).to_csv(OUT / "generic_time_course.csv")
speech_timecourses(m, use, {"hr": dev}, OUT / "speech_timecourses.csv")     # BPM relative to the viewer's mean
sp = u.groupby(["list", "stimulus_id"]).agg(n_viewers=("viewer", "size"), hr_mean=("hr_mean", "mean"), hr_change=("hr_change", "mean")).reset_index()
sp.round(3).to_csv(OUT / "speech_summary.csv", index=False)
hs = u.dropna(subset=["headset_hr"])
hv = hs.groupby("viewer")[["hr_mean", "headset_hr"]].mean()
hw = hs[["hr_mean", "headset_hr"]] - hs.groupby("viewer")[["hr_mean", "headset_hr"]].transform("mean")

q = lambda s: f"{s.median():.3f} (10th–90th percentile {s.quantile(.1):.3f}–{s.quantile(.9):.3f})"
report = f"""# Heart rate preprocessing and quality

Written by `scripts/01_preprocess_ppg.py`. Speech period 0–60 s; measures over {config.WINDOW_S[0]:.0f}–{config.WINDOW_S[1]:.0f} s.

## Data
- {len(m)} trials with a usable physio file, {m.viewer.nunique()} viewers. PPG at {FS_RAW} Hz; peak timing refined on a {FS_UP:.0f} Hz grid.
- Beats per speech: {q(m.n_beats)}. Share of beat intervals rejected: {q(m.share_rejected)}.
- Share of the speech covered by accepted intervals: {q(m.beat_coverage)}.

## Exclusions
- {'; '.join(f'{r.status}: {r.trials}' for r in excl.itertuples())}.
- Viewers dropped: {', '.join(sorted(m.loc[~m.hr_viewer_usable, 'viewer'].unique())) or 'none'}.
- Used: {use.sum()} trials, {u.viewer.nunique()} viewers, {u.groupby('stimulus_id').size().min()}–{u.groupby('stimulus_id').size().max()} viewers per speech.

## Heart rate
- Trial mean: {q(u.hr_mean)} BPM. Within-trial SD: {q(u.hr_sd)} BPM. Viewer means range {u.hr_viewer_mean.min():.0f}–{u.hr_viewer_mean.max():.0f} BPM.

## Check against the headset's heart-rate sensor
Trials with both measures: {len(hs)} ({hs.viewer.nunique()} viewers). Trial means: r = {hs.hr_mean.corr(hs.headset_hr):.2f}, median absolute difference {(hs.hr_mean - hs.headset_hr).abs().median():.1f} BPM. Viewer means: r = {hv.hr_mean.corr(hv.headset_hr):.2f}. Within viewer (trial deviations from the viewer's mean): r = {hw.hr_mean.corr(hw.headset_hr):.2f}.

## Over the session

| Trials | Beat coverage | Trials dropped | Mean HR |
|---|---|---|---|
{chr(10).join(f'| {i} | {r.valid:.3f} | {r.dropped:.3f} | {r.hr:.1f} |' for i, r in pos.iterrows())}

## Generic time course (BPM relative to the viewer's session mean)

| Period | List A | List B |
|---|---|---|
{chr(10).join(f'| {i} | {r.A:+.2f} | {r.B:+.2f} |' for i, r in gen.iterrows())}

## Speeches
Speech means of heart rate change from baseline range from {sp.hr_change.min():+.2f} to {sp.hr_change.max():+.2f} BPM.
"""
(OUT / "report.md").write_text(report)
print(report)
