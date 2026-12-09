"""Shared look of the figures: colors, type sizes, panel letters."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, ORANGE, RED, GREY, DARK = "#2a6fbb", "#d9822b", "#b03a48", "#8a8a8a", "#333333"
COLOR = {"gaze": BLUE, "pupil": ORANGE, "hr": RED, "gsr_phasic": GREY}
NAME = {"gaze": "Gaze", "pupil": "Pupil size", "hr": "Heart rate", "gsr_phasic": "Skin conductance"}
LIST_COLOR = {"A": BLUE, "B": ORANGE}
WIDTH = 7.1                                   # inches, full page width (180 mm)

plt.rcParams.update({"font.family": "Arial", "font.size": 8, "axes.titlesize": 8.5, "axes.labelsize": 8, "xtick.labelsize": 7,
                     "ytick.labelsize": 7, "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.6,
                     "xtick.major.width": 0.6, "ytick.major.width": 0.6, "legend.frameon": False, "legend.fontsize": 7,
                     "pdf.fonttype": 42, "savefig.dpi": 300})


def letter(ax, s, dx=-0.02, dy=1.04):
    ax.text(dx, dy, s, transform=ax.transAxes, fontsize=11, fontweight="bold", va="bottom", ha="right")


def save(fig, out, name):
    out.mkdir(parents=True, exist_ok=True)
    fig.savefig(out / f"{name}.png")
    fig.savefig(out / f"{name}.pdf", metadata={"CreationDate": None})   # no date, so a rerun gives the same file
    plt.close(fig)
