"""Figure 3: responses are shared and specific to the talk.

A: each viewer's correlation with the other viewers for different talks and for the same talk, per measure.
B: gaze: talk assigned to each recording against the talk watched (both sets of talks).
C: share of recordings for which the talk was identified, single measures and combinations.

Inputs:  results/isc/viewers.csv, confusion_gaze_list*.csv, summary.csv, combined_identification.csv
Outputs: results/figures/figure3.png, figure3.pdf
"""
import numpy as np
import pandas as pd

import config
from fig_style import COLOR, NAME, WIDTH, DARK, GREY, letter, plt, save

ISC, OUT = config.RESULTS / "isc", config.RESULTS / "figures"
CH = ["gaze", "pupil", "hr", "gsr_phasic"]
H, SIDE = 2.75, 1.78
fig = plt.figure(figsize=(WIDTH, H))
w, h, y0 = SIDE / WIDTH, SIDE / H, 0.24
X0 = [0.085, 0.415, 0.74]

# ---- A: same vs different talk
ax = fig.add_axes([X0[0], y0, w, h])
v = pd.read_csv(ISC / "viewers.csv")
for k, ch in enumerate(CH):
    d = v[v.channel == ch]
    x0, x1 = k * 3, k * 3 + 1
    ax.plot([x0, x1], [d.mismatched, d.matched], color=COLOR[ch], lw=0.3, alpha=0.3)
    ax.scatter(np.full(len(d), x0), d.mismatched, s=3, color=COLOR[ch], alpha=0.45, lw=0)
    ax.scatter(np.full(len(d), x1), d.matched, s=3, color=COLOR[ch], alpha=0.45, lw=0)
    ax.plot([x0, x1], [d.mismatched.mean(), d.matched.mean()], color=DARK, lw=1.4, marker="o", ms=3)
    ax.text(x0 + 0.5, 0.415, NAME[ch].replace(" ", "\n"), ha="center", va="top", fontsize=6.5, color=COLOR[ch] if ch != "gsr_phasic" else DARK)
ax.axhline(0, color="k", lw=0.5)
ax.set_xticks([i for k in range(4) for i in (k * 3, k * 3 + 1)], ["different", "same"] * 4, fontsize=5.5, rotation=45, ha="right", rotation_mode="anchor")
ax.set_xlim(-0.7, 10.7); ax.set_ylim(-0.09, 0.42); ax.tick_params(axis="x", length=2)
ax.set_ylabel("Correlation with other viewers")
ax.set_title("Different vs. same talk", loc="left"); letter(ax, "A", dx=-0.13)

# ---- B: gaze, talk watched vs talk assigned (the two sets as two blocks)
ax = fig.add_axes([X0[1], y0, w, h])
a, b = (pd.read_csv(ISC / f"confusion_gaze_list{l}.csv", index_col=0).to_numpy() for l in "AB")
n = len(a)
M = np.full((2 * n, 2 * n), np.nan); M[:n, :n] = a; M[n:, n:] = b
cmap = plt.cm.Blues.copy(); cmap.set_bad("#f2f2f2")
im = ax.imshow(M, cmap=cmap, vmin=0, vmax=1, interpolation="nearest")
ax.set_xticks([n / 2 - 0.5, 1.5 * n - 0.5], ["Set A", "Set B"]); ax.set_yticks([n / 2 - 0.5, 1.5 * n - 0.5], ["Set A", "Set B"], rotation=90, va="center")
ax.tick_params(length=0)
ax.set_xlabel("Talk assigned"); ax.set_ylabel("Talk watched")
for s_ in ax.spines.values(): s_.set_visible(False)
cax = fig.add_axes([X0[1] + w * 0.80, y0 + h * 0.58, 0.008, h * 0.34]); cb = fig.colorbar(im, cax=cax, ticks=[0, 0.5, 1]); cb.ax.tick_params(labelsize=6, length=2); cb.outline.set_linewidth(0.4)
cb.ax.set_yticklabels(["0%", "50%", "100%"])
ax.set_title("Gaze: which talk is it?", loc="left"); letter(ax, "B", dx=-0.13)

# ---- C: identification
ax = fig.add_axes([X0[2] + 0.075, y0, w - 0.075, h])
su = pd.read_csv(ISC / "summary.csv").set_index("channel")
co = pd.read_csv(ISC / "combined_identification.csv").set_index("channels")
rows = [(NAME[c], su.loc[c, "accuracy"], COLOR[c]) for c in CH] + \
       [("Pupil + heart rate", co.loc["Pupil + Heart rate", "accuracy"], DARK),
        ("Gaze + pupil +\nheart rate", co.loc["Gaze + Pupil + Heart rate, weighted", "accuracy"], DARK)]
ypos = [0, 1, 2, 3, 4.6, 5.6]
ax.barh(ypos, [100 * r[1] for r in rows], color=[r[2] for r in rows], height=0.68)
for y, r in zip(ypos, rows):
    ax.text(100 * r[1] + 1.5, y, f"{100 * r[1]:.0f}%", va="center", fontsize=6.5)
ax.axvline(100 / 14, color="k", lw=0.7, ls=":"); ax.text(100 / 14 + 1, 6.35, "chance", fontsize=6, va="center")
ax.set_yticks(ypos, [r[0] for r in rows], fontsize=6.5); ax.invert_yaxis(); ax.set_ylim(6.7, -0.6)
ax.set_xlim(0, 62); ax.set_xticks([0, 20, 40, 60]); ax.set_xlabel("% of recordings")
ax.set_title("Talk identified", loc="left"); letter(ax, "C", dx=-0.72)

save(fig, OUT, "figure3")
