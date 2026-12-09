"""Gaze: direction of gaze at 10 Hz, distance from the speaker, looking away.

Where a viewer looks is computed from head and eye angles, which exist for every sample. The speaker's
position is not taken from SightLab's object flag (`view status` = SpeakerAnimation): that flag is never
set for 8 of the 28 speeches and requires the gaze ray to hit the body mesh. Instead, the reference at
each moment is the median gaze direction of the other viewers of the same speech, which lies on the
avatar (checked below on the speeches where the flag works). The flag is kept as a convergent check.

Vizard logs are read by `vizard_log.py` (by position; header rows are corrupted).

Inputs:  data/01_processed_data/trial_manifest.csv, raw Vizard trial logs
Outputs: data/01_processed_data/gaze_trials.csv              one row per trial: validity, measures
         data/01_processed_data/gaze_{yaw,pitch,dist}.csv     10 Hz, one row per trial, columns t0.0 ... t59.9
         results/gaze/                                        validity report and tables
"""
import warnings

import numpy as np
import pandas as pd

import config
from vizard_log import fill_short_gaps, read_trial, trial_path

warnings.filterwarnings("ignore", message="(Mean of empty slice|All-NaN slice encountered)")

N = int(config.SPEECH_S * config.FS)
T = np.arange(N) / config.FS
WIN = (T >= config.WINDOW_S[0]) & (T < config.WINDOW_S[1])
OUT = config.RESULTS / "gaze"
OUT.mkdir(parents=True, exist_ok=True)


def to_bins(s):
    """10 Hz medians of valid samples; gaps of up to GAZE_MAX_GAP_BINS interpolated."""
    b = (s.t * config.FS).astype(int).clip(0, N - 1)
    v = s[s.valid].assign(bin=b[s.valid])
    g = v.groupby("bin")[["yaw", "pitch", "flag"]].agg({"yaw": "median", "pitch": "median", "flag": "mean"})
    g = g.reindex(range(N))
    measured = g.yaw.notna().to_numpy()
    return (fill_short_gaps(g.yaw, config.GAZE_MAX_GAP_BINS), fill_short_gaps(g.pitch, config.GAZE_MAX_GAP_BINS),
            g.flag.to_numpy(float), measured)


# ---------------------------------------------------------------- read all trials
m = pd.read_csv(config.PROCESSED / "trial_manifest.csv")
m = m[m.has_vizard & m.onset_unix.notna()].reset_index(drop=True)
yaw = np.full((len(m), N), np.nan)
pitch = np.full((len(m), N), np.nan)
flag = np.full((len(m), N), np.nan)
measured = np.zeros((len(m), N), bool)
geom = []
for i, r in m.iterrows():
    s = read_trial(trial_path(r.folder, r.trial_position), r.onset_unix)
    m.loc[i, "et_fs"] = len(s) / config.SPEECH_S
    m.loc[i, "raw_valid_share"] = s.valid.mean() if len(s) else 0.0
    if len(s):
        yaw[i], pitch[i], flag[i], measured[i] = to_bins(s)
        h = s[s.valid & s.hit_yaw.notna()]
        geom.append(h[["yaw", "pitch", "hit_yaw", "hit_pitch"]].iloc[::10])
geom = pd.concat(geom)

# ---------------------------------------------------------------- viewer offset (eye-tracker calibration bias)
viewers = m.viewer.to_numpy()
off = pd.DataFrame({v: (np.nanmedian(yaw[viewers == v]), np.nanmedian(pitch[viewers == v]))
                    for v in np.unique(viewers)}, index=["yaw", "pitch"]).T
off = off - off.median()
yaw -= off.yaw.reindex(viewers).to_numpy()[:, None]
pitch -= off.pitch.reindex(viewers).to_numpy()[:, None]

# ---------------------------------------------------------------- reference: median gaze of the other viewers
ref_yaw = np.full_like(yaw, np.nan)
ref_pitch = np.full_like(pitch, np.nan)
for stim, idx in m.groupby("stimulus_id").indices.items():
    for i in idx:
        others = idx[idx != i]
        enough = np.isfinite(yaw[others]).sum(0) >= config.GAZE_MIN_OTHERS
        ref_yaw[i] = np.where(enough, np.nanmedian(yaw[others], 0), np.nan)
        ref_pitch[i] = np.where(enough, np.nanmedian(pitch[others], 0), np.nan)
dist = np.hypot(yaw - ref_yaw, pitch - ref_pitch)

# ---------------------------------------------------------------- trial measures
ok = np.isfinite(dist)
w = ok & WIN
m["gaze_valid_share"] = np.isfinite(yaw).mean(1)
m["gaze_usable"] = m.gaze_valid_share >= 1 - config.MAX_INVALID
with np.errstate(invalid="ignore", divide="ignore"):
    m["looking_away"] = ((dist > config.GAZE_AWAY_DEG) & w).sum(1) / w.sum(1)
    for k in config.GAZE_AWAY_SENS:
        m[f"looking_away_{k:.0f}"] = ((dist > k) & w).sum(1) / w.sum(1)
    m["gaze_dist_mean"] = np.nanmean(np.where(w, dist, np.nan), 1)
    m["gaze_dist_median"] = np.nanmedian(np.where(w, dist, np.nan), 1)
    m["sightlab_on_speaker"] = np.nanmean(np.where(WIN, flag, np.nan), 1)
n_usable = m[m.gaze_usable].groupby("viewer").size().reindex(m.viewer).fillna(0).to_numpy()
m["gaze_viewer_usable"] = n_usable >= config.MIN_TRIALS
m["gaze_exclusion_reason"] = np.select(
    [~m.gaze_usable, ~m.gaze_viewer_usable],
    [f"more than {config.MAX_INVALID:.0%} of the speech without valid gaze", f"viewer has fewer than {config.MIN_TRIALS} usable trials"],
    default="")
use = (m.gaze_usable & m.gaze_viewer_usable).to_numpy()

keep = ["viewer", "stimulus_id", "list", "trial_position", "viewer_status", "et_fs", "raw_valid_share",
        "gaze_valid_share", "gaze_usable", "gaze_viewer_usable", "gaze_exclusion_reason", "looking_away",
        *[f"looking_away_{k:.0f}" for k in config.GAZE_AWAY_SENS], "gaze_dist_mean", "gaze_dist_median",
        "sightlab_on_speaker"]
m[keep].round(4).to_csv(config.PROCESSED / "gaze_trials.csv", index=False)
cols = [f"t{t:.1f}" for t in T]
for name, a in [("yaw", yaw), ("pitch", pitch), ("dist", dist)]:
    pd.concat([m[["viewer", "stimulus_id"]], pd.DataFrame(a, columns=cols).round(2)], axis=1) \
        .to_csv(config.PROCESSED / f"gaze_{name}.csv", index=False)

# ================================================================ validity report
u = m[use]
sp = u.groupby(["list", "stimulus_id"]).agg(
    n_viewers=("viewer", "size"), sightlab_on_speaker=("sightlab_on_speaker", "mean"),
    looking_away=("looking_away", "mean"), gaze_dist_mean=("gaze_dist_mean", "mean"),
    gaze_median_yaw=("stimulus_id", lambda s: np.nanmedian(yaw[s.index])),
    gaze_median_pitch=("stimulus_id", lambda s: np.nanmedian(pitch[s.index]))).reset_index()
sp["sightlab_registered"] = sp.sightlab_on_speaker > config.SIGHTLAB_OK_SHARE
sp.round(3).to_csv(OUT / "speech_summary.csv", index=False)
reg = m.stimulus_id.isin(sp.stimulus_id[sp.sightlab_registered]).to_numpy() & use

# 1 gaze direction vs logged hit points
g = geom[(geom.hit_yaw.abs() < 60) & (geom.hit_pitch.abs() < 60)]
geo = {a: (np.corrcoef(g[a], g[f"hit_{a}"])[0, 1], (g[a] - g[f"hit_{a}"] - (g[a] - g[f"hit_{a}"]).median()).std())
       for a in ("yaw", "pitch")}

# 2 audience-median gaze vs avatar position (median direction of flagged bins), registered speeches
on = flag >= 0.5
diffs = []
for stim, idx in m[reg].groupby("stimulus_id").indices.items():
    idx = m[reg].index[idx]
    ay = np.nanmedian(np.where(on[idx], yaw[idx], np.nan), 0)
    ap = np.nanmedian(np.where(on[idx], pitch[idx], np.nan), 0)
    diffs.append(np.c_[np.nanmedian(yaw[idx], 0) - ay, np.nanmedian(pitch[idx], 0) - ap][WIN])
diffs = np.abs(np.vstack(diffs))

# 3 SightLab flag as a function of distance from the reference
d_reg, f_reg = dist[reg][:, WIN].ravel(), flag[reg][:, WIN].ravel()
sel = np.isfinite(d_reg) & np.isfinite(f_reg)
edges = [0, 2, 4, 6, 8, 10, 15, 25, 180]
fd = pd.DataFrame({"distance_deg": pd.cut(d_reg[sel], edges), "flag": f_reg[sel]}) \
    .groupby("distance_deg", observed=True).flag.agg(share_flagged="mean", n_bins="size").reset_index()
fd.round(3).to_csv(OUT / "flag_by_distance.csv", index=False)

# 4 agreement of the measures with the flag: trial, within-viewer, viewer, speech level
r_ = m[reg]
within = r_[["sightlab_on_speaker", "looking_away", "gaze_dist_mean"]] - \
    r_.groupby("viewer")[["sightlab_on_speaker", "looking_away", "gaze_dist_mean"]].transform("mean")
vw = r_.groupby("viewer")[["sightlab_on_speaker", "looking_away", "gaze_dist_mean"]].mean().dropna()
ss = sp[sp.sightlab_registered]
val = pd.DataFrame([
    dict(level="trial", n=len(r_.dropna(subset=["sightlab_on_speaker"])),
         r_looking_away=r_.sightlab_on_speaker.corr(r_.looking_away), r_gaze_dist=r_.sightlab_on_speaker.corr(r_.gaze_dist_mean)),
    dict(level="trial, within viewer", n=len(within.dropna()),
         r_looking_away=within.sightlab_on_speaker.corr(within.looking_away), r_gaze_dist=within.sightlab_on_speaker.corr(within.gaze_dist_mean)),
    dict(level="viewer", n=len(vw), r_looking_away=vw.sightlab_on_speaker.corr(vw.looking_away),
         r_gaze_dist=vw.sightlab_on_speaker.corr(vw.gaze_dist_mean)),
    dict(level="speech", n=len(ss), r_looking_away=ss.sightlab_on_speaker.corr(ss.looking_away),
         r_gaze_dist=ss.sightlab_on_speaker.corr(ss.gaze_dist_mean)),
])
val.round(3).to_csv(OUT / "validity.csv", index=False)

excl = m.gaze_exclusion_reason.replace("", "used").value_counts().rename_axis("status").reset_index(name="trials")
excl.to_csv(OUT / "exclusions.csv", index=False)

# 5 loss of valid gaze over the session
pos = m.assign(third=pd.cut(m.trial_position, [0, 5, 10, 14], labels=["1-5", "6-10", "11-14"])) \
    .groupby("third", observed=True).agg(valid=("gaze_valid_share", "mean"), dropped=("gaze_usable", lambda x: 1 - x.mean()))

# 6 direction of gaze when looking away
away = (dist > config.GAZE_AWAY_DEG) & w & use[:, None]
dp_away = np.nanmedian((pitch - ref_pitch)[away])

q = lambda s: f"{s.median():.3f} (10th–90th percentile {s.quantile(.1):.3f}–{s.quantile(.9):.3f})"
unreg = sp[~sp.sightlab_registered]
report = f"""# Gaze preprocessing and validity

Written by `scripts/01_preprocess_gaze.py`. Analysis window {config.WINDOW_S[0]:.0f}–{config.WINDOW_S[1]:.0f} s unless stated.

## Data
- {len(m)} trials with a Vizard log and speech onset, {m.viewer.nunique()} viewers. Eye-tracker rate: median {m.et_fs.median():.1f} Hz.
- Valid gaze (pupil detected) per trial, share of 10 Hz bins after interpolating gaps ≤ {config.GAZE_MAX_GAP_BINS / config.FS:.1f} s: {q(m.gaze_valid_share)}.
- Valid gaze declines over the session: trials 1–5 {pos.valid['1-5']:.3f}, 6–10 {pos.valid['6-10']:.3f}, 11–14 {pos.valid['11-14']:.3f}; share of trials dropped {pos.dropped['1-5']:.3f}, {pos.dropped['6-10']:.3f}, {pos.dropped['11-14']:.3f}. Speech order was random per viewer, so this does not favor any speech; whether it reflects headset slippage or closed eyes is open.
- Viewers dropped (fewer than {config.MIN_TRIALS} usable trials): {', '.join(sorted(m.loc[~m.gaze_viewer_usable, 'viewer'].unique()))}.
- Exclusions: {'; '.join(f'{r.status}: {r.trials}' for r in excl.itertuples())}. Used: {use.sum()} trials, {m[use].viewer.nunique()} viewers, {u.groupby('stimulus_id').size().min()}–{u.groupby('stimulus_id').size().max()} viewers per speech.

## 1. Gaze direction from head and eye angles
Against the direction of the logged gaze hit point (samples where the ray hit an object, n = {len(g)}): horizontal r = {geo['yaw'][0]:.3f}, residual SD {geo['yaw'][1]:.1f}°; vertical r = {geo['pitch'][0]:.3f}, residual SD {geo['pitch'][1]:.1f}°.
Constant offsets between viewers (removed): SD {off.yaw.std():.1f}° horizontal, {off.pitch.std():.1f}° vertical.

## 2. SightLab's speaker flag
- Registered (speech mean on-speaker share > {config.SIGHTLAB_OK_SHARE}): {int(sp.sightlab_registered.sum())} speeches, mean share {ss.sightlab_on_speaker.mean():.2f} (range {ss.sightlab_on_speaker.min():.2f}–{ss.sightlab_on_speaker.max():.2f}).
- Not or barely registered: {len(unreg)} speeches ({', '.join(f'{r.stimulus_id.split("_")[0]} {r.sightlab_on_speaker:.2f}' for r in unreg.sort_values('sightlab_on_speaker').itertuples())}).
- Gaze direction is the same in both groups: median horizontal {ss.gaze_median_yaw.mean():.1f}° vs {unreg.gaze_median_yaw.mean():.1f}°, vertical {ss.gaze_median_pitch.mean():.1f}° vs {unreg.gaze_median_pitch.mean():.1f}°; looking away {ss.looking_away.mean():.3f} vs {unreg.looking_away.mean():.3f}. The missing flags are a registration failure, not viewing behavior.

## 3. The audience-median gaze lies on the speaker
In the registered speeches, the audience-median gaze direction differs from the avatar's position (median direction of flagged bins at the same moment) by {diffs[:, 0][np.isfinite(diffs[:, 0])].mean():.1f}° horizontally and {diffs[:, 1][np.isfinite(diffs[:, 1])].mean():.1f}° vertically (mean absolute difference).

## 4. The flag is strict
Share of 10 Hz bins flagged on-speaker by distance from the audience-median gaze (registered speeches):

| Distance | Share flagged | Bins |
|---|---|---|
{chr(10).join(f'| {r.distance_deg} | {r.share_flagged:.2f} | {r.n_bins} |' for r in fd.itertuples())}

## 5. Agreement of the gaze measures with the flag (registered speeches)

| Level | n | r with looking away | r with gaze distance |
|---|---|---|---|
{chr(10).join(f'| {r.level} | {r.n} | {r.r_looking_away:.2f} | {r.r_gaze_dist:.2f} |' for r in val.itertuples())}

## 6. The measures
- Looking away (> {config.GAZE_AWAY_DEG:.0f}° from the audience-median gaze), share of the speech per trial: mean {u.looking_away.mean():.3f}, median {q(u.looking_away)}. At {config.GAZE_AWAY_SENS[0]:.0f}°: mean {u[f'looking_away_{config.GAZE_AWAY_SENS[0]:.0f}'].mean():.3f}; at {config.GAZE_AWAY_SENS[1]:.0f}°: mean {u[f'looking_away_{config.GAZE_AWAY_SENS[1]:.0f}'].mean():.3f}.
- When looking away, gaze is a median {abs(dp_away):.1f}° {'below' if dp_away < 0 else 'above'} the reference.
- Gaze distance (mean, degrees) per trial: {q(u.gaze_dist_mean)}.
- Variance of looking away between viewers: {u.groupby('viewer').looking_away.mean().var() / u.looking_away.var():.2f} of the total; range of speech means {sp.looking_away.min():.3f}–{sp.looking_away.max():.3f}.
"""
(OUT / "report.md").write_text(report)
print(report)
