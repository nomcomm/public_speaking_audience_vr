"""Per-speech plots of the audience's responses, and an overview of all speeches.

One page per speech: every viewer's horizontal gaze, and the audience mean (with standard error) of gaze
distance from the speaker, pupil, heart rate, skin conductance level and its phasic component, from 5 s
before the speech to its end. The dashed line is the mean over the other speeches of the same list (the
response every speech has in common); what departs from it is specific to the speech.

Inputs:  results/{pupil,hr,gsr}/speech_timecourses.csv, data/02_analysis_dataset (gaze), results/isc, results/strength
Outputs: results/speeches/<stimulus_id>.png (28 pages), results/speeches/overview_all_speeches.png
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import config

OUT = config.RESULTS / "speeches"
OUT.mkdir(parents=True, exist_ok=True)

tc = None
for ch in ("pupil", "hr", "gsr"):
    d = pd.read_csv(config.RESULTS / ch / "speech_timecourses.csv")
    tc = d if tc is None else tc.merge(d, on=["stimulus_id", "time_s"])
sp = pd.read_csv(config.RESULTS / "strength" / "speech_measures.csv").set_index("stimulus_id")
isc = pd.read_csv(config.RESULTS / "isc" / "speeches.csv").pivot(index="stimulus_id", columns="channel", values="difference")
gt = pd.read_csv(config.ANALYSIS / "gaze_trials.csv")
gt = gt[gt.gaze_usable & gt.gaze_viewer_usable][["viewer", "stimulus_id"]]
yaw = pd.read_csv(config.ANALYSIS / "timeseries" / "gaze_yaw.csv").merge(gt, on=["viewer", "stimulus_id"])
dist = pd.read_csv(config.ANALYSIS / "timeseries" / "gaze_dist.csv").merge(gt, on=["viewer", "stimulus_id"])
tcols = [c for c in yaw.columns if c.startswith("t")]
tg = np.array([float(c[1:]) for c in tcols])
# gaze distance per speech: mean and SE over viewers, added to the time-course table
rows = []
for stim, g in dist.groupby("stimulus_id"):
    x = g[tcols].to_numpy()
    n = np.isfinite(x).sum(0)
    rows.append(pd.DataFrame(dict(stimulus_id=stim, time_s=tg, gaze_dist=np.nanmean(x, 0), gaze_dist_se=np.nanstd(x, 0, ddof=1) / np.sqrt(n))))
tc = tc.merge(pd.concat(rows), on=["stimulus_id", "time_s"], how="left")
tc["list"] = tc.stimulus_id.map(sp["list"])

ROWS = [("gaze_dist", "Gaze: distance\nfrom speaker (°)", "#2a6fbb"), ("pupil", "Pupil (z)", "#7b4fa3"),
        ("hr", "Heart rate\n(BPM vs own mean)", "#c0392b"), ("gsr_level", "Skin conductance\nlevel (z)", "#d9822b"),
        ("gsr_phasic", "Skin conductance\nphasic (z)", "#8a6d1c")]
ISC = {"gaze_dist": "gaze", "pupil": "pupil", "hr": "hr", "gsr_phasic": "gsr_phasic"}


def smooth(x, k=5):
    return pd.Series(x).rolling(k, center=True, min_periods=1).mean().to_numpy()


for stim, d in tc.groupby("stimulus_id"):
    lst = sp.loc[stim, "list"]
    others = tc[(tc.list == lst) & (tc.stimulus_id != stim)].groupby("time_s").mean(numeric_only=True)
    fig, ax = plt.subplots(6, 1, figsize=(11, 13), sharex=True, gridspec_kw=dict(height_ratios=[1.3, 1, 1, 1, 1, 1]))
    y = yaw[yaw.stimulus_id == stim][tcols].to_numpy()
    for row in y:
        ax[0].plot(tg, smooth(row), color="0.6", lw=0.4, alpha=0.6)
    ax[0].plot(tg, smooth(np.nanmedian(y, 0)), color="#2a6fbb", lw=2)
    ax[0].set_ylim(-25, 25)
    ax[0].set_ylabel("Gaze: horizontal\ndirection (°)\neach viewer, median")
    for a, (col, label, color) in zip(ax[1:], ROWS):
        a.plot(others.index, smooth(others[col]), color="0.35", lw=1, ls="--")
        a.fill_between(d.time_s, smooth(d[col] - d[col + "_se"]), smooth(d[col] + d[col + "_se"]), color=color, alpha=0.25, lw=0)
        a.plot(d.time_s, smooth(d[col]), color=color, lw=1.6)
        a.set_ylabel(label)
        if col in ISC and stim in isc.index:
            a.text(0.995, 0.92, f"speech-specific similarity {isc.loc[stim, ISC[col]]:+.2f}", transform=a.transAxes, ha="right", va="top", fontsize=8)
    for a in ax:
        a.axvline(0, color="k", lw=0.8)
        a.axvspan(-5, 0, color="0.93", lw=0)
        a.spines[["top", "right"]].set_visible(False)
    ax[-1].set_xlabel("time from speech onset (s)")
    ax[-1].set_xlim(-5, 60)
    r = sp.loc[stim]
    nvv = "n/a" if np.isnan(r.online_engagement_NVV) else f"{r.online_engagement_NVV:.1f}"
    fig.suptitle(f"{stim}   (list {lst})\nVR audience engagement {r.vr_engagement:.2f} of 5   |   online: audiovisual {nvv}, nonverbal only {r.online_engagement_NV:.1f} (of 7)\n"
                 "solid: this speech, mean ± SE over viewers   dashed: mean of the other speeches of the list", fontsize=10)
    fig.tight_layout()
    fig.savefig(OUT / f"{stim}.png", dpi=100)
    plt.close(fig)

# ---------------------------------------------------------------- overview: all speeches per channel
fig, ax = plt.subplots(len(ROWS), 1, figsize=(11, 12), sharex=True)
for a, (col, label, color) in zip(ax, ROWS):
    for stim, d in tc.groupby("stimulus_id"):
        a.plot(d.time_s, smooth(d[col], 9), color=color, lw=0.5, alpha=0.45)
    for lst, ls in (("A", "-"), ("B", "--")):
        g = tc[tc.list == lst].groupby("time_s")[col].mean()
        a.plot(g.index, smooth(g, 5), color="k", lw=2, ls=ls, label=f"mean of list {lst}")
    a.axvline(0, color="k", lw=0.8); a.axvspan(-5, 0, color="0.93", lw=0); a.set_ylabel(label)
    a.spines[["top", "right"]].set_visible(False)
ax[0].legend(frameon=False, fontsize=8, ncol=2)
ax[-1].set_xlabel("time from speech onset (s)"); ax[-1].set_xlim(-5, 60)
fig.suptitle("All 28 speeches: audience mean per speech (thin lines) and list means (black)", fontsize=11)
fig.tight_layout()
fig.savefig(OUT / "overview_all_speeches.png", dpi=110)
print(f"{tc.stimulus_id.nunique()} speech pages and the overview written to {OUT}")
