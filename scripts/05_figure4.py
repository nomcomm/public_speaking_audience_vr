"""Figure 4: gaze alignment follows the speaker's delivery.

A: horizontal gaze of all viewers in the talk with the highest and in the talk with the lowest gaze alignment.
B: gaze alignment against the expressiveness of the speaker's movement, one dot per talk.
C: gaze alignment against the engagement rating of the silent animation (online audience).
The correlations printed in B and C are the ones reported (list held constant; results/exploratory/gaze_by_list.csv).

Inputs:  data/02_analysis_dataset/timeseries/gaze_yaw.csv, stimuli.csv; results/strength/speech_measures.csv,
         results/exploratory/gaze_by_list.csv
Outputs: results/figures/figure4.png, figure4.pdf
"""
import numpy as np
import pandas as pd

import config
from fig_style import BLUE, DARK, WIDTH, letter, plt, save

OUT = config.RESULTS / "figures"
sp = pd.read_csv(config.RESULTS / "strength" / "speech_measures.csv")
sp = sp.merge(pd.read_csv(config.ANALYSIS / "stimuli.csv")[["stimulus_id", "speaker_motion_expressiveness"]], on="stimulus_id")
rep = pd.read_csv(config.RESULTS / "exploratory" / "gaze_by_list.csv").set_index("predictor")
tr = pd.read_csv(config.ANALYSIS / "gaze_trials.csv")                 # recordings that entered the analysis
yaw = pd.read_csv(config.ANALYSIS / "timeseries" / "gaze_yaw.csv").merge(tr[tr.gaze_usable & tr.gaze_viewer_usable][["viewer", "stimulus_id"]], on=["viewer", "stimulus_id"])
t = np.arange(int(config.SPEECH_S * config.FS)) / config.FS

H, SIDE = 2.65, 1.78
fig = plt.figure(figsize=(WIDTH, H))
w, h, y0 = SIDE / WIDTH, SIDE / H, 0.19
X0 = [0.085, 0.415, 0.74]

# ---- A: gaze of all viewers, most and least aligned talk
order = sp.sort_values("isc_gaze")
HI, LO = order.iloc[-1].stimulus_id, order.iloc[0].stimulus_id
# the two example talks carry the same marker in all panels: filled blue (highest), open blue (lowest)
MARK = {HI: dict(facecolor=BLUE, edgecolor=BLUE), LO: dict(facecolor="white", edgecolor=BLUE)}
gap = 0.08 * h
rh = (h - gap) / 2
for i, (row, label) in enumerate([(order.iloc[-1], "Talk with the highest gaze alignment"), (order.iloc[0], "Talk with the lowest gaze alignment")]):
    ax = fig.add_axes([X0[0], y0 + (1 - i) * (rh + gap), w, rh])
    x = yaw[yaw.stimulus_id == row.stimulus_id].drop(columns=["viewer", "stimulus_id"]).to_numpy(float)
    x = x - np.nanmean(x, 1, keepdims=True)
    ax.plot(t, x.T, color=BLUE, lw=0.3, alpha=0.25)
    ax.plot(t, np.nanmedian(x, 0), color=BLUE, lw=1.3)
    ax.set_ylim(-22, 22); ax.set_xlim(0, 60); ax.set_xticks([0, 20, 40, 60]); ax.set_yticks([-20, 0, 20]); ax.tick_params(axis="y", labelsize=6)
    ax.text(0.075, 0.97, label, transform=ax.transAxes, fontsize=6.5, va="top", bbox=dict(fc="white", ec="none", alpha=0.75, pad=0.6))
    ax.scatter([0.045], [0.905], transform=ax.transAxes, s=11, lw=0.9, zorder=5, clip_on=False, **MARK[row.stimulus_id])
    if i == 0:
        ax.set_xticklabels([]); ax.set_title("Where viewers look", loc="left"); letter(ax, "A", dx=-0.13)
    else:
        ax.set_xlabel("Time in the talk (s)")
fig.text(X0[0] - 0.062, y0 + h / 2, "Horizontal gaze (°)", rotation=90, va="center", fontsize=8)


def scatter(k, xcol, key, xlabel, title, let):
    ax = fig.add_axes([X0[k], y0, w, h])
    d = sp.dropna(subset=[xcol])
    rest = d[~d.stimulus_id.isin(MARK)]
    ax.scatter(rest[xcol], rest.isc_gaze, s=14, color=DARK, edgecolor="white", lw=0.4)
    for sid, style in MARK.items():
        ax.scatter(d.loc[d.stimulus_id == sid, xcol], d.loc[d.stimulus_id == sid, "isc_gaze"], s=11, lw=0.9, zorder=5, **style)
    b = np.polyfit(d[xcol], d.isc_gaze, 1)
    xx = np.array([d[xcol].min(), d[xcol].max()])
    ax.plot(xx, np.polyval(b, xx), color=DARK, lw=0.8, zorder=0)
    ax.text(0.05, 0.93, f"r = {rep.loc[key, 'r']:.2f}".replace("0.", "."), transform=ax.transAxes, fontsize=8)
    ax.set_box_aspect(1); ax.set_ylim(-0.03, 0.52)
    ax.set_xlabel(xlabel); ax.set_ylabel("Gaze alignment")
    ax.set_title(title, loc="left"); letter(ax, let, dx=-0.13)


scatter(1, "speaker_motion_expressiveness", "Motion expressiveness", "Expressiveness of movement", "Speaker's movement", "B")
scatter(2, "online_engagement_NV", "Online rating, nonverbal only", "Rating of silent animation (1–7)", "Rating without sound", "C")
save(fig, OUT, "figure4")
print("highest:", order.iloc[-1].stimulus_id, round(order.iloc[-1].isc_gaze, 3), "| lowest:", order.iloc[0].stimulus_id, round(order.iloc[0].isc_gaze, 3))
