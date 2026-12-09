"""Figure 2: one talk with all measures, the engagement ratings of the 28 talks, and agreement with the online audience.

Inputs:  data/02_analysis_dataset/timeseries/*.csv, ratings.csv; results/strength/speech_measures.csv
Outputs: results/figures/figure2.png, figure2.pdf
"""
import numpy as np
import pandas as pd
from scipy import stats

import config
from fig_style import COLOR, NAME, WIDTH, DARK, letter, plt, save

OUT = config.RESULTS / "figures"
sp = pd.read_csv(config.RESULTS / "strength" / "speech_measures.csv")
FILES = {"gaze": "gaze_yaw", "pupil": "pupil_z", "hr": "hr_bpm", "gsr_phasic": "gsr_phasic_z"}
UNIT = {"gaze": "°", "pupil": "SD", "hr": "beats/min", "gsr_phasic": "SD"}

# example talk: the one with the highest summed alignment of gaze, pupil size and heart rate (not the talk with edited audio)
cand = sp[sp.stimulus_id != "SUB071_SPEECH002"]
talk = cand.loc[(cand.z_gaze + cand.z_pupil + cand.z_hr).idxmax(), "stimulus_id"]
t = np.arange(int(config.SPEECH_S * config.FS)) / config.FS

# three square panels of equal size, placed by hand so that they align
H = 2.65
SIDE = 1.78                                                   # inches
fig = plt.figure(figsize=(WIDTH, H))
w, h, y0 = SIDE / WIDTH, SIDE / H, 0.19
X0 = [0.085, 0.415, 0.74]


def square(k):
    return fig.add_axes([X0[k], y0, w, h])

# ---- A: one talk, all measures
for i, ch in enumerate(FILES):
    gap = 0.05 * h
    rh = (h - 3 * gap) / 4
    ax = fig.add_axes([X0[0], y0 + (3 - i) * (rh + gap), w, rh])
    tb = ch.split("_")[0]                                           # recordings that entered the analysis of this measure
    tr = pd.read_csv(config.ANALYSIS / f"{tb}_trials.csv")
    tr = tr[tr[f"{tb}_usable"] & tr[f"{tb}_viewer_usable"]][["viewer", "stimulus_id"]]
    d = pd.read_csv(config.ANALYSIS / "timeseries" / f"{FILES[ch]}.csv").merge(tr, on=["viewer", "stimulus_id"])
    x = d[d.stimulus_id == talk].drop(columns=["viewer", "stimulus_id"]).to_numpy(float)
    x = x - np.nanmean(x, 1, keepdims=True)                       # each viewer around their own mean
    ax.plot(t, x.T, color=COLOR[ch], lw=0.3, alpha=0.22)
    mean = np.where(np.isfinite(x).sum(0) >= 0.5 * np.isfinite(x).any(1).sum(), np.nanmean(x, 0), np.nan)   # where at least half the viewers have data
    ax.plot(t, mean, color=COLOR[ch], lw=1.3)
    lim = np.nanpercentile(np.abs(x), 97)
    ax.set_ylim(-lim, lim); ax.set_xlim(0, 60)
    ax.text(0.015, 0.97, f"{NAME[ch]} ({UNIT[ch]})", transform=ax.transAxes, fontsize=6.5, va="top", color=COLOR[ch] if ch != "gsr_phasic" else DARK,
            bbox=dict(fc="white", ec="none", alpha=0.75, pad=0.6))
    ax.yaxis.set_major_locator(plt.MaxNLocator(2, symmetric=True)); ax.tick_params(axis="y", labelsize=6)
    ax.set_xticks([0, 20, 40, 60])
    if i < 3:
        ax.set_xticklabels([])
    else:
        ax.set_xlabel("Time in the talk (s)")
    if i == 0:
        ax.set_title(f"One talk, {x.shape[0]} viewers", loc="left"); letter(ax, "A", dx=-0.13)

# ---- B: the 28 talks
r = pd.read_csv(config.ANALYSIS / "ratings.csv")
m = r.groupby(["list", "stimulus_id"]).engaging.agg(["mean", "sem"]).reset_index().sort_values("mean").reset_index(drop=True)
ax = square(1)
ax.errorbar(m.index, m["mean"], yerr=1.96 * m["sem"], fmt="o", ms=3, lw=0.7, color=DARK)
ax.set_box_aspect(1)
ax.set_ylim(1, 5); ax.set_yticks(range(1, 6)); ax.set_xticks([])
ax.set_xlabel("28 talks, ordered by rating"); ax.set_ylabel("Engagement rating (1–5)")
ax.set_title("Ratings of the 28 talks", loc="left"); letter(ax, "B", dx=-0.13)

# ---- C: agreement with the online audience
ax = square(2)
d = sp.dropna(subset=["online_engagement_NVV"])
ax.scatter(d.online_engagement_NVV, d.vr_engagement, s=14, color=DARK, edgecolor="white", lw=0.4)
ax.set_box_aspect(1); ax.set_ylim(1, 5); ax.set_yticks(range(1, 6)); ax.set_xlim(1.5, 6.5); ax.set_xticks(range(2, 7))
b = np.polyfit(d.online_engagement_NVV, d.vr_engagement, 1)
xx = np.array([d.online_engagement_NVV.min(), d.online_engagement_NVV.max()])
ax.plot(xx, np.polyval(b, xx), color=DARK, lw=0.8, zorder=0)
ax.text(0.05, 0.93, f"r = {stats.pearsonr(d.online_engagement_NVV, d.vr_engagement)[0]:.2f}".replace("0.", "."), transform=ax.transAxes, fontsize=8)
ax.set_xlabel("Rating by online audience (1–7)"); ax.set_ylabel("Rating in virtual auditorium (1–5)")
ax.set_title("Agreement across audiences", loc="left"); letter(ax, "C", dx=-0.13)

save(fig, OUT, "figure2")
print("example talk:", talk)
