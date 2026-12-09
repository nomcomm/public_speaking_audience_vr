"""One table of the key results, each with the file it is read from.

Nothing is computed here: every value is read from a table written by an earlier script, so this file
is the index from a reported number to its source. Run after all 03_* scripts.

Outputs: results/key_results.csv, results/key_results.md
"""
import pandas as pd

import config

R, A = config.RESULTS, config.ANALYSIS
rows = []


def add(group, what, value, src, fmt="{:.2f}"):
    rows.append(dict(group=group, result=what, value=fmt.format(value) if not isinstance(value, str) else value, source=src))


def pct(x):
    return f"{100 * x:.0f}%"


# ---------------------------------------------------------------- sample
q = pd.read_csv(A / "questionnaires.csv")
src = "data/02_analysis_dataset/questionnaires.csv"
add("Sample", "Viewers", len(q), src, "{:d}")
sm = pd.read_csv(A / "sample.csv", dtype=str).set_index("measure").value
for k in sm.index[sm.index.str.startswith("gender: ")]:
    add("Sample", f"Gender: {k.removeprefix('gender: ')}", int(sm[k]), "data/02_analysis_dataset/sample.csv", "{:d}")
tr = pd.read_csv(A / "trials.csv")
per = tr[tr.has_rating].groupby("viewer").size()
add("Sample", "Viewers with all 14 talks", int((per == 14).sum()), "data/02_analysis_dataset/trials.csv", "{:d}")
add("Sample", "Talks completed by the other viewers", ", ".join(str(x) for x in sorted(per[per < 14], reverse=True)), "data/02_analysis_dataset/trials.csv")
add("Sample", "Viewers per list", ", ".join(f"{k}: {v}" for k, v in tr.groupby("list").viewer.nunique().items()), "data/02_analysis_dataset/trials.csv")
s = pd.read_csv(R / "descriptives" / "sample_per_channel.csv")
for ch, d in s.groupby("channel", sort=False):
    add("Sample", f"{ch}: viewers used", int(d.viewers.sum()), "results/descriptives/sample_per_channel.csv", "{:d}")
    add("Sample", f"{ch}: recordings used", int(d.trials_used.sum()), "results/descriptives/sample_per_channel.csv", "{:d}")

# ---------------------------------------------------------------- virtual setting
im = pd.read_csv(R / "ratings" / "immersion.csv").set_index("scale")
src = "results/ratings/immersion.csv"
for scale, label in [("presence (1-5)", "Spatial presence (1-5)"), ("simulator sickness (1-4)", "Symptoms of discomfort (1-4)")]:
    add("Virtual setting", f"{label}: mean", im.loc[scale, "mean"], src)
    add("Virtual setting", f"{label}: SD", im.loc[scale, "sd"], src)
    add("Virtual setting", f"{label}: share of viewers above the scale midpoint", pct(im.loc[scale, "share_above_midpoint"]), src)

# ---------------------------------------------------------------- ratings
rel = pd.read_csv(R / "ratings" / "reliability.csv").set_index("item").loc["engaging"]
src = "results/ratings/reliability.csv"
add("Ratings", "Engagement: variance due to the talk", f"{rel.pct_speech:.0f}%", src)
add("Ratings", "Engagement: ICC(2,k)", rel.ICC2_k, src)
add("Ratings", "Engagement: split-half reliability", rel.split_half, src)
sm = pd.read_csv(R / "ratings" / "speech_means.csv").engaging
add("Ratings", "Engagement: lowest and highest talk mean", f"{sm.min():.2f}, {sm.max():.2f}", "results/ratings/speech_means.csv")
add("Ratings", "12 items: first principal component, share of variance across talks",
    pct(pd.read_csv(R / "ratings" / "item_structure.csv").share_speech_means.iloc[0]), "results/ratings/item_structure.csv")
ag = pd.read_csv(R / "ratings" / "agreement.csv")
ag = ag[ag.vr_rating == "engaging"].set_index("comparison")
for key, label in [("online_engagement_NVV", "online audience, with sound"), ("online_engagement_NV", "online audience, silent animation")]:
    r = ag.loc[key]
    add("Ratings", f"Agreement with {label}: r [95% CI], n talks", f"{r.r:.2f} [{r.ci_low:.2f}, {r.ci_high:.2f}], {int(r.n_speeches)}", "results/ratings/agreement.csv")

# ---------------------------------------------------------------- same talk vs different talks
LAB = {"gaze": "Gaze", "pupil": "Pupil size", "hr": "Heart rate", "gsr_phasic": "Skin conductance (phasic)",
       "pupil_gaze_adjusted": "Pupil size, gaze-adjusted", "gsr_level": "Skin conductance level",
       "gsr_level_detrended": "Skin conductance level, decline removed", "gsr_level_change": "Skin conductance level, rate of change",
       "gsr_scr_train": "Skin conductance responses (event series)"}
su = pd.read_csv(R / "isc" / "summary.csv").set_index("channel")
bl = pd.read_csv(R / "isc" / "by_list.csv")
ipt = pd.read_csv(R / "isc" / "identification_per_talk.csv").set_index("channel")
p3 = lambda p: "< .001" if p < .001 else f"{p:.3f}"
for ch, label in LAB.items():
    r, src = su.loc[ch], "results/isc/summary.csv"
    g = "Same vs different talk" if r.role == "confirmatory" else "Same vs different talk: checks"
    add(g, f"{label}: same talk, different talks", f"{r.matched:.3f}, {r.mismatched:.3f}", src)
    add(g, f"{label}: difference [95% CI]", f"{r.difference:.3f} [{r.ci_low:.3f}, {r.ci_high:.3f}]", src)
    add(g, f"{label}: d, p (permutation), viewers", f"{r.d_viewers:.2f}, {p3(r.p_perm)}, {int(r.n_viewers)}", src)
    add(g, f"{label}: share of viewers with a positive difference", pct(r.share_viewers_positive), src)
    add(g, f"{label}: talk identified (chance {r.chance:.1%}), p", f"{r.accuracy:.1%}, {p3(r.p_accuracy)}", src)
    if r.role == "confirmatory":
        add(g, f"{label}: test across the 28 talks, t and p", f"{r.t_speeches:.2f}, {p3(r.p_speeches)}", src)
        b = bl[bl.channel == ch].set_index("list")
        add(g, f"{label}: talk identified in list A, list B", f"{b.loc['A', 'accuracy']:.1%}, {b.loc['B', 'accuracy']:.1%}", "results/isc/by_list.csv")
        add(g, f"{label}: p in list A, list B", f"{p3(b.loc['A', 'p_perm'])}, {p3(b.loc['B', 'p_perm'])}", "results/isc/by_list.csv")
        i = ipt.loc[ch]
        add(g, f"{label}: talks identified above chance; median, lowest, highest",
            f"{int(i.talks_above_chance)} of 28; {i['median']:.0%}, {i.lowest:.0%}, {i.highest:.0%}", "results/isc/identification_per_talk.csv")
for r in pd.read_csv(R / "isc" / "combined_identification.csv").itertuples():
    add("Identification from combined measures", r.channels, f"{r.accuracy:.1%} (list A {r.list_A:.1%}, list B {r.list_B:.1%})", "results/isc/combined_identification.csv")
om = pd.read_csv(R / "isc" / "other_isc_measures.csv").groupby("channel")[["pairwise", "split_half"]].mean()
for ch, label in [("gaze_horizontal", "Gaze, horizontal"), ("gaze_vertical", "Gaze, vertical"), ("pupil", "Pupil size"), ("hr", "Heart rate"), ("gsr_phasic", "Skin conductance (phasic)")]:
    add("Pairwise correlation between viewers (mean over talks)", label, om.loc[ch, "pairwise"], "results/isc/other_isc_measures.csv", "{:.3f}")
sc = pd.read_csv(R / "isc" / "skin_conductance_responses.csv").iloc[0]
add("Skin conductance responses", "Responses per minute: mean, SD", f"{sc['mean']:.1f}, {sc['sd']:.1f}", "results/isc/skin_conductance_responses.csv")
add("Skin conductance responses", "Recordings without any response", pct(sc.share_zero), "results/isc/skin_conductance_responses.csv")
add("Skin conductance responses", "Talk means between random halves of viewers: r", sc.half_r, "results/isc/skin_conductance_responses.csv")
c = pd.read_csv(R / "descriptives" / "table1_correlations.csv", index_col=0)
c.index = [str(i).split(".")[0] for i in c.index]
get = lambda a, b: c.loc[str(max(a, b)), str(min(a, b))]
add("Alignment across talks", "Pupil alignment with heart rate alignment: r", get(8, 9), "results/descriptives/table1_correlations.csv", "{}")
add("Alignment across talks", "Gaze alignment with pupil alignment: r", get(7, 8), "results/descriptives/table1_correlations.csv", "{}")
add("Alignment across talks", "Gaze alignment with heart rate alignment: r", get(7, 9), "results/descriptives/table1_correlations.csv", "{}")

# ---------------------------------------------------------------- relation to rated engagement
rl = pd.read_csv(R / "strength" / "reliability.csv").set_index("measure")
for k, label in [("isc_gaze", "Gaze"), ("isc_hr", "Heart rate"), ("isc_pupil", "Pupil size"), ("isc_gsr_phasic", "Skin conductance"), ("alignment", "Composite of four")]:
    add("Reliability of alignment across talks", label, rl.loc[k, "reliability"], "results/strength/reliability.csv")
te = pd.read_csv(R / "strength" / "tests.csv")
for r in te.itertuples():
    val = (f"b = {100 * r.r:.2f} points [{100 * r.ci_low:.2f}, {100 * r.ci_high:.2f}]" if r.test.startswith("H2b")
           else f"r = {r.r:.2f} [{r.ci_low:.2f}, {r.ci_high:.2f}]")
    add("Alignment and rated engagement: tests", f"{r.test}; rating: {r.strength}", f"{val}, p = {r.p:.2f}, n = {r.n}", "results/strength/tests.csv")
chn = pd.read_csv(R / "strength" / "channels.csv")
for r in chn.itertuples():
    add("Alignment and rated engagement: single measures", f"{LAB.get(r.channel, r.channel)}: r with online rating [95% CI], p",
        f"{r.r_online:.2f} [{r.ci_low:.2f}, {r.ci_high:.2f}], {r.p:.3f}", "results/strength/channels.csv")
    add("Alignment and rated engagement: single measures", f"{LAB.get(r.channel, r.channel)}: r with viewers' own rating; r in list A, list B",
        f"{r.r_vr:.2f}; {r.r_list_A:.2f}, {r.r_list_B:.2f}", "results/strength/channels.csv")
for r in pd.read_csv(R / "exploratory" / "gaze_by_list.csv").itertuples():
    add("Gaze alignment and the performance", f"{r.predictor}: r [95% CI], p; list A, list B",
        f"{r.r:.2f} [{r.ci_low:.2f}, {r.ci_high:.2f}], {p3(r.p)}; {r.r_list_A:.2f}, {r.r_list_B:.2f}", "results/exploratory/gaze_by_list.csv")
for r in pd.read_csv(R / "strength" / "individual.csv").itertuples():
    add("Individual viewers (within talk)", f"{r.measure}: beta [95% CI], p", f"{r.beta:.2f} [{r.ci_low:.2f}, {r.ci_high:.2f}], {r.p:.3f}", "results/strength/individual.csv")
for r in pd.read_csv(R / "magnitude" / "effects.csv").itertuples():
    add("Size of responses", f"{r.measure}; {r.question}: beta, p", f"{r.beta:.2f}, {r.p:.3f}", "results/magnitude/effects.csv")
for r in pd.read_csv(R / "magnitude" / "change_over_minute.csv").itertuples():
    add("Change over the minute (first to last third)", f"{r.measure}: change in within-viewer SD, p", f"{r.mean_change:.2f}, {r.p:.3f}", "results/magnitude/change_over_minute.csv")
for r in pd.read_csv(R / "session" / "effects.csv").itertuples():
    add("Change over the session (first to last talk)", r.measure, f"{r.first_to_last:.3f}, p = {p3(r.p)}", "results/session/effects.csv")

# ---------------------------------------------------------------- robustness
k = pd.read_csv(R / "sensitivity" / "key_results.csv")
for col, label in [("gaze_d", "Gaze: d"), ("pupil_d", "Pupil size: d"), ("hr_d", "Heart rate: d"), ("gsr_phasic_d", "Skin conductance: d"),
                   ("h2a_composite_r", "Composite with online rating: r"), ("gaze_vs_motion_r", "Gaze with motion expressiveness: r"),
                   ("gaze_vs_nonverbal_r", "Gaze with nonverbal-only rating: r")]:
    add(f"Range across {len(k)} variants of the analysis", label, f"{k[col].min():.2f} to {k[col].max():.2f}", "results/sensitivity/key_results.csv")
v = pd.read_csv(R / "gaze" / "software_record_check.csv")
for r in v[v.table == "same vs different talk"].itertuples():
    add("Gaze by availability of the software's speaker record", f"{r.group} ({int(r.talks)} talks): same, different, d",
        f"{r.same_talk:.2f}, {r.different_talks:.2f}, {r.d:.2f}", "results/gaze/software_record_check.csv")
for r in v[v.table == "gaze alignment across talks"].itertuples():
    add("Gaze by availability of the software's speaker record", f"{r.predictor}: r with group held constant", r.r_group_held_constant, "results/gaze/software_record_check.csv")

out = pd.DataFrame(rows)
out.to_csv(R / "key_results.csv", index=False)
md = ["# Key results", "", "Written by `scripts/04_key_results.py`. Every value is read from the file named in the last column; that file is written by the script of the same stage (see `scripts/README.md`).", ""]
for grp, d in out.groupby("group", sort=False):
    md += [f"## {grp}", "", "| Result | Value | Source |", "|---|---|---|"] + [f"| {r.result} | {r.value} | `{r.source}` |" for r in d.itertuples()] + [""]
(R / "key_results.md").write_text("\n".join(md))
print(f"{len(out)} results written to results/key_results.md")
