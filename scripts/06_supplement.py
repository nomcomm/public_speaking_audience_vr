"""Supplementary figures and the table of the 28 talks.

Nothing is tested here: the figures show tables written by the 03_* scripts and the time series of the
recordings that entered the analysis.

  fig_s1_gaze_record        gaze alignment against movement and silent rating, talks with and without the software's record
  fig_s2_skin_conductance   skin conductance around the start of a talk and over the session
  fig_s3_identification     talk watched against talk assigned, every measure and the combinations
  fig_s4_alignment          alignment of every measure against movement and the three ratings
  fig_s5_session            measures by position of the talk in the session
  talks/<stimulus_id>       one figure per talk: all recordings and the mean of the four measures
  table_talks.csv           one row per talk

Inputs:  data/02_analysis_dataset; results/{isc,strength,gaze,gsr,session,descriptives}
Outputs: results/supplement/
"""
import numpy as np
import pandas as pd

import config
from fig_style import BLUE, COLOR, DARK, GREY, NAME, WIDTH, letter, plt, save

R, A = config.RESULTS, config.ANALYSIS
OUT = R / "supplement"
CH = ["gaze", "pupil", "hr", "gsr_phasic"]
FILES = {"gaze": "gaze_yaw", "pupil": "pupil_z", "hr": "hr_bpm", "gsr_phasic": "gsr_phasic_z"}
TABLE = {"gaze": "gaze", "pupil": "pupil", "hr": "hr", "gsr_phasic": "gsr"}
UNIT = {"gaze": "horizontal, °", "pupil": "SD", "hr": "beats/min", "gsr_phasic": "SD"}
EDITED = "SUB071_SPEECH002"                                  # talk whose audio was edited

sp = pd.read_csv(R / "strength" / "speech_measures.csv")
stim = pd.read_csv(A / "stimuli.csv")
sp = sp.merge(stim[["stimulus_id", "speaker_motion_expressiveness", "speaker_words_per_min"]], on="stimulus_id")
per_talk = pd.read_csv(R / "isc" / "speeches.csv")
corr = pd.read_csv(R / "descriptives" / "table1_correlations.csv", index_col=0)      # list held constant
corr.index = [int(i.split(".")[0]) for i in corr.index]
t = np.arange(int(config.SPEECH_S * config.FS)) / config.FS


def rtxt(r):
    return f"r = {r:.2f}".replace("0.", ".").replace("-", "−")


def used(ch):
    """Time series of the recordings that entered the analysis of a measure."""
    tr = pd.read_csv(A / f"{TABLE[ch]}_trials.csv")
    tr = tr[tr[f"{TABLE[ch]}_usable"] & tr[f"{TABLE[ch]}_viewer_usable"]][["viewer", "stimulus_id"]]
    return pd.read_csv(A / "timeseries" / f"{FILES[ch]}.csv").merge(tr, on=["viewer", "stimulus_id"])


series = {ch: used(ch) for ch in CH}

# ================================================================ table of the 28 talks
r = pd.read_csv(A / "ratings.csv").groupby("stimulus_id").engaging.agg(raters="count", rating_sd="std")
tab = sp[["list", "stimulus_id", "vr_engagement", "online_engagement_NVV", "online_engagement_NV", "speaker_motion_expressiveness",
          "speaker_words_per_min", "isc_gaze", "isc_pupil", "isc_hr", "isc_gsr_phasic", "looking_away"]].join(r, on="stimulus_id")
for ch in CH:
    d = per_talk[per_talk.channel == ch].set_index("stimulus_id")
    tab[f"viewers_{ch}"] = tab.stimulus_id.map(d.n_viewers)
    tab[f"identified_{ch}"] = tab.stimulus_id.map(d.accuracy)
tab = tab.rename(columns={"list": "set", "vr_engagement": "rating_auditorium", "online_engagement_NVV": "rating_online_with_sound",
                          "online_engagement_NV": "rating_online_silent", "speaker_motion_expressiveness": "movement_expressiveness",
                          "speaker_words_per_min": "words_per_min", "isc_gaze": "alignment_gaze", "isc_pupil": "alignment_pupil",
                          "isc_hr": "alignment_hr", "isc_gsr_phasic": "alignment_gsr_phasic"})
tab = tab.sort_values(["set", "rating_auditorium"], ascending=[True, False]).reset_index(drop=True)
tab.insert(1, "talk", [f"{s}{k + 1:02d}" for s, g in tab.groupby("set") for k in range(len(g))])   # A01 = highest rated talk of set A
tab["audio_edited"] = tab.stimulus_id == EDITED
(OUT / "talks").mkdir(parents=True, exist_ok=True)
tab.round(4).to_csv(OUT / "table_talks.csv", index=False)
CODE = dict(zip(tab.stimulus_id, tab.talk))

# ================================================================ S1: gaze alignment, talks with and without the software's record
reg = pd.read_csv(R / "gaze" / "speech_summary.csv").set_index("stimulus_id").sightlab_registered
rec = pd.read_csv(R / "gaze" / "software_record_check.csv")
rec = rec[rec.table == "gaze alignment across talks"].set_index("predictor")
H, SIDE = 2.65, 1.78
fig = plt.figure(figsize=(WIDTH, H))
w, h, y0 = SIDE / WIDTH, SIDE / H, 0.19
for k, (xcol, key, xlabel, title) in enumerate([
        ("speaker_motion_expressiveness", "Motion expressiveness", "Expressiveness of movement", "Speaker's movement"),
        ("online_engagement_NV", "Online rating, nonverbal only", "Rating of silent animation (1–7)", "Rating without sound")]):
    ax = fig.add_axes([[0.085, 0.415][k], y0, w, h])
    d = sp.dropna(subset=[xcol]).join(reg, on="stimulus_id")
    for flag, style, lab in [(True, dict(facecolor=DARK, edgecolor=DARK), "record present"), (False, dict(facecolor="white", edgecolor=DARK), "record missing or low")]:
        g = d[d.sightlab_registered == flag]
        ax.scatter(g[xcol], g.isc_gaze, s=13, lw=0.8, label=f"{lab} ({len(g)})", **style)
        if len(g) > 2:
            b = np.polyfit(g[xcol], g.isc_gaze, 1)
            xx = np.array([g[xcol].min(), g[xcol].max()])
            ax.plot(xx, np.polyval(b, xx), color=DARK, lw=0.8, ls="-" if flag else "--", zorder=0)
    ax.text(0.05, 0.93, rtxt(rec.loc[key, "r_group_held_constant"]), transform=ax.transAxes, fontsize=8)
    ax.text(0.05, 0.84, f"with record {rtxt(rec.loc[key, 'r_within_present'])[4:]}, without {rtxt(rec.loc[key, 'r_within_missing'])[4:]}",
            transform=ax.transAxes, fontsize=6)
    ax.set_box_aspect(1); ax.set_ylim(-0.03, 0.52)
    ax.set_xlabel(xlabel); ax.set_ylabel("Gaze alignment"); ax.set_title(title, loc="left"); letter(ax, "AB"[k], dx=-0.13)
    if k == 1:
        ax.legend(loc="center left", bbox_to_anchor=(1.03, 0.5), title="Software's record of\ngaze on the speaker", title_fontsize=7, handletextpad=0.2)
save(fig, OUT, "fig_s1_gaze_record")

# ================================================================ S2: skin conductance around the start of a talk and over the session
on = pd.read_csv(R / "gsr" / "onset_locked.csv")
onr = pd.read_csv(R / "gsr" / "onset_locked_responses.csv")
ses = pd.read_csv(R / "gsr" / "session_course.csv")
fig = plt.figure(figsize=(WIDTH, H))
X0 = [0.085, 0.415, 0.74]
ax = fig.add_axes([X0[0], y0, w, h])
for col, color, lab in [("level", DARK, "Level (tonic)"), ("phasic", GREY, "Phasic component")]:
    ax.fill_between(on.t, on[f"{col}_mean"] - on[f"{col}_ci"], on[f"{col}_mean"] + on[f"{col}_ci"], color=color, alpha=0.18, lw=0)
    ax.plot(on.t, on[f"{col}_mean"], color=color, lw=1.2, label=lab)
ax.axvline(0, color="k", lw=0.6, ls=":"); ax.axhline(0, color="k", lw=0.4)
ax.set_xlim(-5, 60); ax.set_xticks([0, 20, 40, 60]); ax.set_xlabel("Time from start of talk (s)"); ax.set_ylabel("Skin conductance (SD)")
ax.legend(loc="upper right", handlelength=1.2); ax.set_title("Around the start of a talk", loc="left"); letter(ax, "A", dx=-0.13)

ax = fig.add_axes([X0[1], y0, w, h])
ax.errorbar(onr.t, onr.responses_per_min, yerr=onr.ci, fmt="o-", ms=2.5, lw=0.8, color=DARK, elinewidth=0.6)
ax.axvline(0, color="k", lw=0.6, ls=":")
ax.set_xlim(-5, 60); ax.set_xticks([0, 20, 40, 60]); ax.set_ylim(0, None)
ax.set_xlabel("Time from start of talk (s)"); ax.set_ylabel("Responses per minute"); ax.set_title("Discrete responses", loc="left"); letter(ax, "B", dx=-0.13)

ax = fig.add_axes([X0[2], y0, w, h])
for p_ in ses.itertuples():                                   # each talk: before the start, first 20 s, last 20 s
    ax.plot(p_.trial_position + np.array([-0.3, 0, 0.3]), [p_.level_before_onset, p_.level_first_20s, p_.level_last_20s], color=DARK, lw=1.0,
            marker="o", ms=1.8)
ax.axhline(0, color="k", lw=0.4)
ax.set_xticks([1, 4, 7, 10, 14]); ax.set_xlabel("Position of the talk in the session"); ax.set_ylabel("Level (SD)")
ax.set_title("Over the session", loc="left"); letter(ax, "C", dx=-0.13)
save(fig, OUT, "fig_s2_skin_conductance")

# ================================================================ S3: identification matrices
co = pd.read_csv(R / "isc" / "combined_identification.csv").set_index("channels").accuracy
su = pd.read_csv(R / "isc" / "summary.csv").set_index("channel").accuracy
PANELS = [("gaze", "Gaze", su["gaze"], "Blues"), ("pupil", "Pupil size", su["pupil"], "Oranges"), ("hr", "Heart rate", su["hr"], "Reds"),
          ("gsr_phasic", "Skin conductance", su["gsr_phasic"], "Greys"),
          ("pupil_hr", "Pupil size + heart rate", co["Pupil + Heart rate"], "Greys"),
          ("gaze_pupil_hr", "Gaze + pupil + heart rate", co["Gaze + Pupil + Heart rate"], "Greys"),
          ("gaze_pupil_hr_weighted", "Same three, weighted", co["Gaze + Pupil + Heart rate, weighted"], "Greys")]
Hm, S = 4.1, 1.42
fig = plt.figure(figsize=(WIDTH, Hm))
w3, h3 = S / WIDTH, S / Hm
for k, (name, title, acc, cmapname) in enumerate(PANELS):
    ax = fig.add_axes([0.06 + (k % 4) * 0.24, 0.58 - (k // 4) * 0.47, w3, h3])
    a, b = (pd.read_csv(R / "isc" / f"confusion_{name}_list{l}.csv", index_col=0) for l in "AB")
    a, b = (m.loc[[s for s in tab.stimulus_id if s in m.index], [s for s in tab.stimulus_id if s in m.index]].to_numpy() for m in (a, b))  # talks ordered by rating
    n = len(a)
    M = np.full((2 * n, 2 * n), np.nan); M[:n, :n] = a; M[n:, n:] = b
    cmap = plt.get_cmap(cmapname).copy(); cmap.set_bad("#f2f2f2")
    im = ax.imshow(M, cmap=cmap, vmin=0, vmax=1, interpolation="nearest")
    ax.set_xticks([n / 2 - 0.5, 1.5 * n - 0.5], ["Set A", "Set B"]); ax.set_yticks([n / 2 - 0.5, 1.5 * n - 0.5], ["Set A", "Set B"], rotation=90, va="center")
    ax.tick_params(length=0, labelsize=6.5)
    for s_ in ax.spines.values(): s_.set_visible(False)
    ax.set_title(f"{title}: {100 * acc:.0f}%", loc="left", fontsize=7)
    if k % 4 == 0: ax.set_ylabel("Talk watched")
    if k >= 4: ax.set_xlabel("Talk assigned")
    letter(ax, "ABCDEFG"[k], dx=-0.06, dy=1.05)
cax = fig.add_axes([0.80, 0.16, 0.012, h3 * 0.8]); cb = fig.colorbar(plt.cm.ScalarMappable(norm=plt.Normalize(0, 1), cmap="Greys"), cax=cax, ticks=[0, 0.5, 1])
cb.ax.set_yticklabels(["0%", "50%", "100%"]); cb.ax.tick_params(labelsize=6.5, length=2); cb.outline.set_linewidth(0.4)
cb.set_label("Share of the recordings of a talk", fontsize=6.5)
save(fig, OUT, "fig_s3_identification")

# ================================================================ S4: alignment of every measure against movement and the ratings
COLS = [("speaker_motion_expressiveness", 4, "Expressiveness of movement"), ("online_engagement_NV", 3, "Rating, silent animation (1–7)"),
        ("online_engagement_NVV", 2, "Rating, online with sound (1–7)"), ("vr_engagement", 1, "Rating in auditorium (1–5)")]
ROW = {"gaze": 7, "pupil": 8, "hr": 9, "gsr_phasic": 10}
Hg, S = 7.6, 1.36
fig = plt.figure(figsize=(WIDTH, Hg))
w4, h4 = S / WIDTH, S / Hg
for i, ch in enumerate(CH):
    for k, (xcol, num, xlabel) in enumerate(COLS):
        ax = fig.add_axes([0.09 + k * 0.235, 0.775 - i * 0.235, w4, h4])
        d = sp.dropna(subset=[xcol])
        ax.scatter(d[xcol], d[f"isc_{ch}"], s=10, color=COLOR[ch] if ch != "gsr_phasic" else DARK, edgecolor="white", lw=0.3)
        b = np.polyfit(d[xcol], d[f"isc_{ch}"], 1)
        xx = np.array([d[xcol].min(), d[xcol].max()])
        ax.plot(xx, np.polyval(b, xx), color=DARK, lw=0.7, zorder=0)
        ax.text(0.05, 0.9, rtxt(corr.loc[ROW[ch], str(num)]), transform=ax.transAxes, fontsize=7)
        ax.set_box_aspect(1)
        lo, hi = sp[f"isc_{ch}"].min(), sp[f"isc_{ch}"].max()
        ax.set_ylim(lo - 0.08 * (hi - lo), hi + 0.25 * (hi - lo)); ax.tick_params(labelsize=6)
        if k == 0: ax.set_ylabel(f"{NAME[ch]} alignment")
        if i == 3: ax.set_xlabel(xlabel, fontsize=7)
save(fig, OUT, "fig_s4_alignment")

# ================================================================ S5: over the session
pos = pd.read_csv(R / "session" / "by_position.csv")
SHOW = [("Engagement rating (1–5)", "Engagement rating (1–5)"), ("Valid eye tracking (share of speech)", "Valid eye tracking (share)"),
        ("Blinks per minute", "Blinks per minute"), ("Pupil size (z)", "Pupil size (SD)"),
        ("Looking away (share of speech)", "Looking away (share)"), ("Heart rate (BPM)", "Heart rate (beats/min)"),
        ("Skin conductance level (z)", "Skin conductance level (SD)"), ("Skin conductance responses per minute", "Skin cond. responses/min"),
        ("Gaze alignment (speech-specific ISC)", "Gaze alignment"), ("Pupil alignment (speech-specific ISC)", "Pupil size alignment"),
        ("Heart rate alignment (speech-specific ISC)", "Heart rate alignment"), ("Skin conductance alignment (speech-specific ISC)", "Skin cond. alignment")]
fig, axes = plt.subplots(3, 4, figsize=(WIDTH, 5.0), sharex=True)
for ax, (m, lab) in zip(axes.ravel(), SHOW):
    d = pos[pos.measure == m]
    ax.errorbar(d.trial_position, d["mean"], yerr=d["sem"], fmt="o-", ms=2, lw=0.8, color=DARK, elinewidth=0.5)
    ax.set_title(lab, loc="left", fontsize=7.5); ax.set_xticks([1, 4, 7, 10, 14]); ax.tick_params(labelsize=6)
for ax in axes[-1]:
    ax.set_xlabel("Position in the session")
fig.tight_layout(h_pad=1.2, w_pad=0.8)
save(fig, OUT, "fig_s5_session")

# ================================================================ one figure per talk
acc = per_talk.pivot(index="stimulus_id", columns="channel", values="accuracy")
for row in tab.itertuples():
    fig, axes = plt.subplots(4, 1, figsize=(WIDTH, 3.9), sharex=True)
    for ax, ch in zip(axes, CH):
        d = series[ch]
        x = d[d.stimulus_id == row.stimulus_id].drop(columns=["viewer", "stimulus_id"]).to_numpy(float)
        x = x - np.nanmean(x, 1, keepdims=True)                 # each viewer around their own mean in this talk
        color = COLOR[ch]
        ax.plot(t, x.T, color=color, lw=0.3, alpha=0.22)
        enough = np.isfinite(x).sum(0) >= 0.5 * len(x)          # mean where at least half the viewers have data
        mean = np.full(x.shape[1], np.nan); mean[enough] = np.nanmean(x[:, enough], 0)
        ax.plot(t, mean, color=color if ch != "gsr_phasic" else DARK, lw=1.3)
        lim = np.nanpercentile(np.abs(x), 97)
        ax.set_ylim(-lim, lim); ax.set_xlim(0, 60); ax.set_xticks(range(0, 61, 10))
        ax.yaxis.set_major_locator(plt.MaxNLocator(2, symmetric=True)); ax.tick_params(axis="y", labelsize=6)
        ax.axvspan(0, config.WINDOW_S[0], color="#eeeeee", lw=0, zorder=0)       # not part of the analysis window
        ax.text(0.012, 0.95, f"{NAME[ch]} ({UNIT[ch]})", transform=ax.transAxes, fontsize=7, va="top", color=color if ch != "gsr_phasic" else DARK,
                bbox=dict(fc="white", ec="none", alpha=0.75, pad=0.6))
        ax.text(0.995, 0.95, f"{len(x)} viewers · alignment {getattr(row, f'alignment_{ch}'):.2f} · identified {100 * acc.loc[row.stimulus_id, ch]:.0f}%"
                .replace("0.", ".").replace("-", "−"), transform=ax.transAxes, fontsize=6.5, va="top", ha="right",
                bbox=dict(fc="white", ec="none", alpha=0.75, pad=0.6))
    axes[-1].set_xlabel("Time in the talk (s)")
    online = "not rated" if np.isnan(row.rating_online_with_sound) else f"{row.rating_online_with_sound:.2f}"
    axes[0].set_title(f"Talk {row.talk} ({row.stimulus_id}), set {row.set}. Engagement rating: auditorium {row.rating_auditorium:.2f} (1–5), "
                      f"online with sound {online}, silent {row.rating_online_silent:.2f} (1–7)" + (". Audio edited" if row.audio_edited else ""),
                      loc="left", fontsize=7.5)
    fig.tight_layout(h_pad=0.25)
    fig.savefig(OUT / "talks" / f"{row.talk}_{row.stimulus_id}.png", dpi=140, pil_kwargs={"optimize": True})
    plt.close(fig)
print(tab[["talk", "stimulus_id", "rating_auditorium", "alignment_gaze", "identified_gaze"]].to_string())
