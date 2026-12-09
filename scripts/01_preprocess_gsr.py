"""Skin conductance (IOM sensor): phasic component and level at 10 Hz, normalized within viewer.

The device reports A/D counts in steps of 8, in relative units; what carries information is change over
time. Per trial: counts are averaged in 10 Hz bins, abrupt jumps are removed and short gaps interpolated,
the trace is low-pass filtered, and the phasic component is obtained with a 0.05 Hz high-pass filter.
Both the phasic component and the level are scaled by the viewer's variability across the whole session,
never within trial. Trials without a usable signal (flat, or too few A/D levels) are dropped.

Inputs:  data/01_processed_data/trial_manifest.csv, raw IOM files
Outputs: data/01_processed_data/gsr_trials.csv                 one row per trial: signal quality, measures
         data/01_processed_data/gsr_{phasic,level}_z.csv        10 Hz, one row per trial, columns t0.0 ... t59.9
         results/gsr/                                           quality report and tables
"""
import warnings

import numpy as np
import pandas as pd
from scipy import signal, stats

import config
from physio_log import BASE, N, N_PRE, T, T_ALL, WIN, read_physio, session_table, speech_timecourses, usable_flags
from vizard_log import fill_short_gaps

warnings.filterwarnings("ignore", message="(Mean of empty slice|All-NaN slice encountered|Degrees of freedom)")
OUT = config.RESULTS / "gsr"
OUT.mkdir(parents=True, exist_ok=True)
LEAD = 7.0                                             # seconds before onset used for filtering (edge effects)
N_LEAD = int(LEAD * config.FS)
T_LONG = (np.arange(N_LEAD + N) - N_LEAD) / config.FS  # -7.0 ... 59.9
KEEP = T_LONG >= T_ALL[0]                              # the -5 ... 60 s part
LOW = signal.butter(2, config.GSR_LOWPASS_HZ, btype="low", fs=config.FS, output="sos")
HIGH = signal.butter(2, config.GSR_HIGHPASS_HZ, btype="high", fs=config.FS, output="sos")

# ---------------------------------------------------------------- read: 10 Hz bin means of the raw counts
m = pd.read_csv(config.PROCESSED / "trial_manifest.csv")
m = m[m.physio_usable & m.onset_unix.notna()].reset_index(drop=True)
raw = np.full((len(m), N_LEAD + N), np.nan)
for i, r in m.iterrows():
    t, gsr, _ = read_physio(r.folder, r.viewer, r.stimulus_id, r.physio_start_rel_onset_s)
    b = np.floor((t + LEAD) * config.FS).astype(int)
    k = (b >= 0) & (b < N_LEAD + N)
    raw[i] = pd.Series(gsr[k]).groupby(b[k]).mean().reindex(range(N_LEAD + N)).to_numpy()
    sp = (t >= 0) & (t < config.SPEECH_S)
    m.loc[i, "gsr_levels"] = len(np.unique(gsr[sp]))
    m.loc[i, "gsr_range_counts"] = np.ptp(gsr[sp]) if sp.any() else 0
m["gsr_has_signal"] = m.gsr_levels >= config.GSR_MIN_LEVELS

# ---------------------------------------------------------------- artifacts: abrupt jumps, judged per viewer
viewers = m.viewer.to_numpy()
jump = np.zeros_like(raw, bool)
for v in np.unique(viewers):
    k = (viewers == v) & m.gsr_has_signal.to_numpy()
    if not k.any():
        continue
    d = np.diff(raw[k], axis=1)
    med = np.nanmedian(d)
    mad = max(np.nanmedian(np.abs(d - med)), 1.0)
    big = np.abs(d - med) > config.GSR_JUMP_MADS * 1.4826 * mad
    jk = np.zeros_like(raw[k], bool)
    jk[:, 1:] |= big
    jk[:, :-1] |= big
    jump[k] = jk
m["gsr_share_jumps"] = jump[:, N_LEAD:].mean(1)
clean = np.where(jump, np.nan, raw)

# ---------------------------------------------------------------- filter
level = np.full_like(raw, np.nan)
phasic = np.full_like(raw, np.nan)
for i in np.flatnonzero(m.gsr_has_signal.to_numpy()):
    x = fill_short_gaps(clean[i], config.GSR_MAX_GAP_BINS)
    ok = np.isfinite(x)
    if ok.mean() < 0.5:
        continue
    first, last = np.flatnonzero(ok)[[0, -1]]
    seg = pd.Series(x[first:last + 1]).interpolate().to_numpy()       # bridge long gaps for filtering only
    lo = signal.sosfiltfilt(LOW, seg)
    level[i, first:last + 1] = lo
    phasic[i, first:last + 1] = signal.sosfiltfilt(HIGH, lo)
    level[i, ~ok] = phasic[i, ~ok] = np.nan                           # long gaps stay missing
level, phasic = level[:, KEEP], phasic[:, KEEP]
sp_level, sp_phasic = level[:, N_PRE:], phasic[:, N_PRE:]

# ---------------------------------------------------------------- validity and exclusions
m["gsr_valid_share"] = np.isfinite(sp_phasic).mean(1)
m["gsr_usable"] = m.gsr_has_signal & (m.gsr_valid_share >= 1 - config.MAX_INVALID)
use = usable_flags(m, m.gsr_usable, "gsr")
m["gsr_exclusion_reason"] = np.select(
    [m.gsr_levels <= 1, ~m.gsr_has_signal, ~m.gsr_usable, ~m.gsr_viewer_usable],
    ["flat signal (sensor not recording)", f"fewer than {config.GSR_MIN_LEVELS} A/D levels during the speech",
     f"more than {config.MAX_INVALID:.0%} of the speech invalid", f"viewer has fewer than {config.MIN_TRIALS} usable trials"],
    default="")

# ---------------------------------------------------------------- normalize within viewer across the session
ok_trial = m.gsr_usable.to_numpy()
vstat = pd.DataFrame({v: (np.nanstd(sp_phasic[(viewers == v) & ok_trial]) if ((viewers == v) & ok_trial).any() else np.nan,
                          np.nanmean(sp_level[(viewers == v) & ok_trial]) if ((viewers == v) & ok_trial).any() else np.nan,
                          np.nanstd(sp_level[(viewers == v) & ok_trial]) if ((viewers == v) & ok_trial).any() else np.nan)
                      for v in np.unique(viewers)}, index=["phasic_sd", "level_mean", "level_sd"]).T
ps, lm, ls = (vstat[c].reindex(viewers).to_numpy()[:, None] for c in ("phasic_sd", "level_mean", "level_sd"))
phasic_z, level_z = phasic / ps, (level - lm) / ls
pz, lz = phasic_z[:, N_PRE:], level_z[:, N_PRE:]

# ---------------------------------------------------------------- trial measures
m["gsr_phasic_sd"] = np.nanstd(np.where(WIN, pz, np.nan), 1)          # amount of phasic activity
m["gsr_level_mean_z"] = np.nanmean(np.where(WIN, lz, np.nan), 1)
base_ok = np.isfinite(level_z[:, BASE]).mean(1) >= 0.5
m["gsr_baseline_z"] = np.where(base_ok, np.nanmean(level_z[:, BASE], 1), np.nan)
m["gsr_level_change_z"] = m.gsr_level_mean_z - m.gsr_baseline_z
scr = np.full(len(m), np.nan)
skew = np.full(len(m), np.nan)
for i in np.flatnonzero(ok_trial):
    x = pz[i][WIN]
    x = x[np.isfinite(x)]
    if len(x) > 100:
        peaks, _ = signal.find_peaks(x, prominence=config.SCR_MIN_PROMINENCE)
        scr[i] = len(peaks) / (len(x) / config.FS / 60)
        skew[i] = stats.skew(np.diff(sp_level[i][np.isfinite(sp_level[i])]))
m["scr_per_min"] = scr
m["gsr_rise_skew"] = skew                                              # > 0: fast rises, slow recoveries (conductance)

keep = ["viewer", "stimulus_id", "list", "trial_position", "viewer_status", "gsr_levels", "gsr_range_counts",
        "gsr_has_signal", "gsr_share_jumps", "gsr_valid_share", "gsr_usable", "gsr_viewer_usable",
        "gsr_exclusion_reason", "gsr_phasic_sd", "scr_per_min", "gsr_baseline_z", "gsr_level_mean_z",
        "gsr_level_change_z", "gsr_rise_skew"]
m[keep].round(4).to_csv(config.PROCESSED / "gsr_trials.csv", index=False)
cols = [f"t{t:.1f}" for t in T]
for name, a in [("phasic", pz), ("level", lz)]:
    pd.concat([m[["viewer", "stimulus_id"]], pd.DataFrame(a, columns=cols).round(3)], axis=1) \
        .to_csv(config.PROCESSED / f"gsr_{name}_z.csv", index=False)

# ================================================================ quality report
u = m[use]
excl = m.gsr_exclusion_reason.replace("", "used").value_counts().rename_axis("status").reset_index(name="trials")
excl.to_csv(OUT / "exclusions.csv", index=False)
by_list = m.assign(used=use).groupby("list").agg(trials=("used", "size"), used=("used", "sum"),
                                                viewers_used=("viewer", lambda s: s[use[s.index]].nunique()))
per_speech = u.groupby(["list", "stimulus_id"]).size().groupby("list").agg(["min", "max"])
pos = session_table(m[m.gsr_has_signal], "gsr_valid_share", "gsr_usable",
                    dict(scr=("scr_per_min", "mean"), level=("gsr_level_mean_z", "mean")))
edges = [(-5, 0), (0, 2), (2, 5), (5, 20), (20, 40), (40, 60)]
gen = pd.DataFrame({lst: [np.nanmean(level_z[use & (m.list == lst).to_numpy()][:, (T_ALL >= a) & (T_ALL < b)]) for a, b in edges]
                    for lst in ("A", "B")}, index=[f"{a} to {b} s" for a, b in edges])
gen.index.name = "period"
gen.round(3).to_csv(OUT / "generic_time_course.csv")
speech_timecourses(m, use, {"gsr_level": level_z, "gsr_phasic": phasic_z}, OUT / "speech_timecourses.csv")

# ---------------------------------------------------------------- the response every talk shares: onset-locked and over the session
# Mean over a viewer's usable trials first, then mean and 95% CI over viewers (all talks together).
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

events = np.zeros_like(phasic_z)                                        # discrete responses: peaks of the phasic component
for i in np.flatnonzero(np.asarray(use)):
    okx = np.isfinite(phasic_z[i])
    pk, _ = signal.find_peaks(np.where(okx, phasic_z[i], 0.0), prominence=config.SCR_MIN_PROMINENCE)
    events[i, pk] = 1.0
    events[i, ~okx] = np.nan
BIN = int(2 * config.FS)                                                # responses per minute in 2 s bins
n_bins = len(T_ALL) // BIN
ev_rate = np.nanmean(events[:, :n_bins * BIN].reshape(len(events), n_bins, BIN), 2) * config.FS * 60
t_bins = T_ALL[:n_bins * BIN].reshape(n_bins, BIN).mean(1)


def over_viewers(a, rows):
    """Viewer means of a[rows] -> mean, CI half-width over viewers."""
    v = pd.DataFrame(a[rows]).groupby(viewers[rows]).mean()
    return v.mean().to_numpy(), 1.96 * v.sem().to_numpy()


rows_use = np.asarray(use)
on = {k: over_viewers(a, rows_use) for k, a in [("level", level_z), ("phasic", phasic_z)]}
on_ev = over_viewers(ev_rate, rows_use)
pd.DataFrame({"t": T_ALL, "level_mean": on["level"][0], "level_ci": on["level"][1],
              "phasic_mean": on["phasic"][0], "phasic_ci": on["phasic"][1]}).round(4).to_csv(OUT / "onset_locked.csv", index=False)
pd.DataFrame({"t": t_bins, "responses_per_min": on_ev[0], "ci": on_ev[1]}).round(3).to_csv(OUT / "onset_locked_responses.csv", index=False)
sess = (m[use].assign(pre=np.nanmean(level_z[rows_use][:, BASE], 1), early=np.nanmean(level_z[rows_use][:, (T_ALL >= 0) & (T_ALL < 20)], 1),
                      late=np.nanmean(level_z[rows_use][:, T_ALL >= 40], 1))
        .groupby("trial_position").agg(n=("viewer", "size"), level_before_onset=("pre", "mean"), level_first_20s=("early", "mean"),
                                       level_last_20s=("late", "mean"), responses_per_min=("scr_per_min", "mean")))
sess.round(3).to_csv(OUT / "session_course.csv")

fig, ax = plt.subplots(2, 2, figsize=(12, 8))
marks = [(-4, "auditorium appears"), (-2, "speaker appears"), (0, "talk starts")]
for a_, (mean, ci), lab, col in [(ax[0, 0], on["level"], "Tonic level (viewer SD units)", "#2a6fbb"),
                                  (ax[0, 1], on["phasic"], "Phasic component (viewer SD units)", "#c0504d")]:
    a_.fill_between(T_ALL, mean - ci, mean + ci, color=col, alpha=0.25, lw=0)
    a_.plot(T_ALL, mean, color=col, lw=1.8)
    a_.set_ylabel(lab)
ax[1, 0].bar(t_bins, on_ev[0], width=1.8, color="0.6", yerr=on_ev[1], error_kw=dict(lw=0.8))
ax[1, 0].set_ylabel("Skin conductance responses per minute")
for a_ in (ax[0, 0], ax[0, 1], ax[1, 0]):
    for x_, txt in marks:
        a_.axvline(x_, color="k", lw=0.7, ls=":")
        a_.text(x_ + 0.25, 0.98, txt, transform=a_.get_xaxis_transform(), rotation=90, ha="left", va="top", fontsize=7)
    a_.set_xlabel("Time from the start of the talk (s)")
    a_.set_xlim(T_ALL[0], T_ALL[-1])
ax[0, 1].axhline(0, color="k", lw=0.5)
for col_, lab, c_ in [("level_before_onset", "5 s before the talk", "0.4"), ("level_first_20s", "first 20 s", "#2a6fbb"), ("level_last_20s", "last 20 s", "#9dc3e6")]:
    ax[1, 1].plot(sess.index, sess[col_], marker="o", ms=4, color=c_, label=lab)
ax[1, 1].axhline(0, color="k", lw=0.5)
ax[1, 1].set_xlabel("Position of the talk in the session")
ax[1, 1].set_ylabel("Tonic level (viewer SD units)")
ax[1, 1].legend(frameon=False, fontsize=8)
fig.suptitle(f"Skin conductance around the start of a talk, all talks together ({m[use].viewer.nunique()} viewers, {int(use.sum())} recordings; mean and 95% CI over viewers)", fontsize=11, y=0.995)
fig.tight_layout(rect=(0, 0, 1, 0.96))
fig.savefig(OUT / "fig_onset.png", dpi=130)
plt.close(fig)

# ---------------------------------------------------------------- every viewer's session
# The sensor was recorded from about 7 s before each talk to its end, not during the ratings in between, so a
# session is 14 segments. Each segment is drawn at its place in the session (minutes from the first talk).
SESS = OUT / "sessions"
SESS.mkdir(exist_ok=True)
for old in SESS.glob("*.png"):
    old.unlink()
t0 = m.groupby("viewer").onset_unix.transform("min").to_numpy()
start_min = (m.onset_unix.to_numpy() - t0) / 60
sig = m.gsr_has_signal.to_numpy() & np.isfinite(level_z).any(1)
ids = sorted(set(viewers[sig & m.gsr_viewer_usable.to_numpy()]))


def draw(a_, v, arr, color):
    for i in np.flatnonzero((viewers == v) & sig):
        x = start_min[i] + T_ALL / 60
        a_.axvspan(start_min[i], start_min[i] + config.SPEECH_S / 60, color="0.93", lw=0)
        a_.axvline(start_min[i], color="0.6", lw=0.5)
        a_.plot(x, arr[i], color=color if rows_use[i] else "0.6", lw=0.8)


PER_PAGE = 8
for page, k in enumerate(range(0, len(ids), PER_PAGE), 1):
    chunk = ids[k:k + PER_PAGE]
    fig, ax = plt.subplots(len(chunk), 2, figsize=(15, 1.55 * len(chunk) + 1), squeeze=False)
    for r, v in enumerate(chunk):
        draw(ax[r, 0], v, level_z, "#2a6fbb")
        draw(ax[r, 1], v, phasic_z, "#c0504d")
        ax[r, 1].axhline(0, color="k", lw=0.4)
        ax[r, 0].set_ylabel(v, rotation=0, ha="right", va="center", fontsize=9)
        for c in (0, 1):
            ax[r, c].tick_params(labelsize=7)
            if r < len(chunk) - 1:
                ax[r, c].set_xticklabels([])
    ax[0, 0].set_title("Tonic level (viewer SD units)", fontsize=10)
    ax[0, 1].set_title("Phasic component (viewer SD units)", fontsize=10)
    for c in (0, 1):
        ax[-1, c].set_xlabel("Minutes from the start of the first talk")
    fig.suptitle("Skin conductance over the session, one row per viewer. Grey bands: the 14 talks (line at the start of each talk); "
                 "the sensor was not recorded between talks. Grey traces: recordings excluded from analysis.", fontsize=9, y=0.995)
    fig.tight_layout(rect=(0, 0, 1, 0.975))
    fig.savefig(SESS / f"sessions_page{page:02d}.png", dpi=110)
    plt.close(fig)

for name, arr, color in [("tonic", level_z, "#2a6fbb"), ("phasic", phasic_z, "#c0504d")]:
    ncol = 8
    nrow = int(np.ceil(len(ids) / ncol))
    fig, ax = plt.subplots(nrow, ncol, figsize=(20, 1.9 * nrow), squeeze=False)
    for a_ in ax.ravel():
        a_.set_xticks([]); a_.set_yticks([])
        for sp_ in a_.spines.values():
            sp_.set_visible(False)
    for a_, v in zip(ax.ravel(), ids):
        draw(a_, v, arr, color)
        a_.set_title(v, fontsize=8, pad=1)
    fig.suptitle(f"Skin conductance, {name} {'level' if name == 'tonic' else 'component'}, whole session, one panel per viewer (grey bands: talks)", fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    fig.savefig(SESS / f"overview_{name}.png", dpi=110)
    plt.close(fig)
print(f"session figures: {len(ids)} viewers, {page} pages -> {SESS}")
sp = u.groupby(["list", "stimulus_id"]).agg(n_viewers=("viewer", "size"), scr_per_min=("scr_per_min", "mean"),
                                           gsr_phasic_sd=("gsr_phasic_sd", "mean"), gsr_level_change_z=("gsr_level_change_z", "mean")).reset_index()
sp.round(3).to_csv(OUT / "speech_summary.csv", index=False)
no_signal = m[~m.gsr_has_signal].groupby("viewer").size()
all_flat = sorted(v for v, n in no_signal.items() if n == (viewers == v).sum())

q = lambda s: f"{s.median():.3f} (10th–90th percentile {s.quantile(.1):.3f}–{s.quantile(.9):.3f})"
report = f"""# Skin conductance preprocessing and quality

Written by `scripts/01_preprocess_gsr.py`. Speech period 0–60 s; measures over {config.WINDOW_S[0]:.0f}–{config.WINDOW_S[1]:.0f} s.

## Data
- {len(m)} trials with a usable physio file, {m.viewer.nunique()} viewers. A/D counts in steps of 8, relative units.
- Distinct A/D levels during the speech, trials with a signal: {q(m.gsr_levels[m.gsr_has_signal])}; range {q(m.gsr_range_counts[m.gsr_has_signal])} counts.
- Viewers without any signal (sensor not recording in every trial): {', '.join(all_flat) or 'none'}.
- Abrupt jumps removed: {q(m.gsr_share_jumps[m.gsr_has_signal])} of the speech per trial.

## Exclusions
- {'; '.join(f'{r.status}: {r.trials}' for r in excl.itertuples())}.
- Used: {use.sum()} trials, {u.viewer.nunique()} viewers.

| List | Trials | Used | Viewers used | Viewers per speech |
|---|---|---|---|---|
{chr(10).join(f'| {i} | {r.trials} | {r.used} | {r.viewers_used} | {per_speech.loc[i, "min"]}–{per_speech.loc[i, "max"]} |' for i, r in by_list.iterrows())}

## Polarity
The sign of the device signal was not documented. In {np.nanmean(u.gsr_rise_skew > 0):.0%} of used trials the trace rises faster than it falls (median skewness of the sample-to-sample change {u.gsr_rise_skew.median():+.2f}), the shape of skin conductance responses. Higher counts are therefore treated as higher conductance.

## Measures
- Responses per minute (peaks of the phasic component with prominence ≥ {config.SCR_MIN_PROMINENCE} viewer SD): {q(u.scr_per_min)}.
- Level change from the pre-speech baseline (−5 to 0 s): {q(u.gsr_level_change_z)} viewer SD.

## Over the session (trials with a signal)

| Trials | Valid share | Trials dropped | Responses per min | Level (z) |
|---|---|---|---|---|
{chr(10).join(f'| {i} | {r.valid:.3f} | {r.dropped:.3f} | {r.scr:.2f} | {r.level:+.2f} |' for i, r in pos.iterrows())}

## Generic time course (level, z within viewer, mean over all speeches of a list)

| Period | List A | List B |
|---|---|---|
{chr(10).join(f'| {i} | {r.A:+.2f} | {r.B:+.2f} |' for i, r in gen.iterrows())}
"""
(OUT / "report.md").write_text(report)
print(report)
