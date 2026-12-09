"""What gaze alignment is, shown on the data (exploratory section).

Top: every viewer's horizontal gaze direction during the speech with the highest and with the lowest gaze
alignment. Where the speaker moves, the viewers' eyes move together; where the speaker stands still, each
viewer's gaze wanders on its own. Bottom: gaze alignment per speech against the speaker's motion
expressiveness and against the two online ratings, with a fit per list.

Inputs:  data/02_analysis_dataset (gaze), results/strength/speech_measures.csv, stimuli.csv
Outputs: results/exploratory/fig_gaze_explained.png
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import config

sp = pd.read_csv(config.RESULTS / "strength" / "speech_measures.csv")
sp = sp.merge(pd.read_csv(config.ANALYSIS / "stimuli.csv")[["stimulus_id", "speaker_motion_expressiveness"]], on="stimulus_id")
gt = pd.read_csv(config.ANALYSIS / "gaze_trials.csv")
gt = gt[gt.gaze_usable & gt.gaze_viewer_usable][["viewer", "stimulus_id"]]
yaw = pd.read_csv(config.ANALYSIS / "timeseries" / "gaze_yaw.csv").merge(gt, on=["viewer", "stimulus_id"])
tcols = [c for c in yaw.columns if c.startswith("t")]
t = np.array([float(c[1:]) for c in tcols])
smooth = lambda x: pd.Series(x).rolling(5, center=True, min_periods=1).mean().to_numpy()

fig = plt.figure(figsize=(14, 9.5))
gs = fig.add_gridspec(2, 6, height_ratios=[1, 1.1])
hi, lo = sp.loc[sp.isc_gaze.idxmax()], sp.loc[sp.isc_gaze.idxmin()]
for k, (r, word) in enumerate([(hi, "highest"), (lo, "lowest")]):
    a = fig.add_subplot(gs[0, 3 * k:3 * k + 3])
    y = yaw[yaw.stimulus_id == r.stimulus_id][tcols].to_numpy()
    for row in y:
        a.plot(t, smooth(row), color="0.55", lw=0.5, alpha=0.6)
    a.plot(t, smooth(np.nanmedian(y, 0)), color="#2a6fbb", lw=2.2, label="audience median")
    a.set_ylim(-20, 20); a.set_xlim(0, 60); a.axvspan(0, 5, color="0.93", lw=0)
    a.set_xlabel("time from speech onset (s)")
    a.set_title(f"Speech with the {word} gaze alignment ({r.stimulus_id})\ngaze ISC {r.isc_gaze:.2f}   motion expressiveness {r.speaker_motion_expressiveness:.2f}   "
                f"VR rating {r.vr_engagement:.1f} of 5", fontsize=10)
    a.spines[["top", "right"]].set_visible(False)
    if k == 0:
        a.set_ylabel("horizontal gaze direction (°)\none line per viewer"); a.legend(frameon=False, fontsize=8, loc="lower right")
col = {"A": "#2a6fbb", "B": "#d9822b"}
for k, (x, xl) in enumerate([("speaker_motion_expressiveness", "speaker's motion expressiveness"),
                             ("online_engagement_NV", "online rating, nonverbal-only version (1–7)"),
                             ("online_engagement_NVV", "online rating, audiovisual version (1–7)")]):
    a = fig.add_subplot(gs[1, 2 * k:2 * k + 2])
    txt = []
    for lst, g in sp.groupby("list"):
        g = g.dropna(subset=[x])
        a.scatter(g[x], g.isc_gaze, color=col[lst], s=30)
        b = np.polyfit(g[x], g.isc_gaze, 1)
        xs = np.linspace(g[x].min(), g[x].max(), 5)
        a.plot(xs, np.polyval(b, xs), color=col[lst], lw=1.3)
        txt.append(f"list {lst}: r = {g[x].corr(g.isc_gaze):.2f}")
    a.set_title("   ".join(txt), fontsize=10); a.set_xlabel(xl)
    a.spines[["top", "right"]].set_visible(False)
    if k == 0:
        a.set_ylabel("gaze alignment per speech\n(speech-specific ISC)")
fig.suptitle("Gaze alignment: viewers' eyes move together when the speaker moves (exploratory)", fontsize=12)
fig.tight_layout()
fig.savefig(config.RESULTS / "exploratory" / "fig_gaze_explained.png", dpi=120)
print("written", hi.stimulus_id, lo.stimulus_id)
