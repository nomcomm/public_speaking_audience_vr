"""Sensitivity checks: do the main results depend on the analytic decisions?

Each row changes one decision and recomputes the same key numbers:
  - per channel: same-talk minus different-talk similarity (mean over viewers, and as effect size d)
  - H2a: alignment composite (four channels) vs online strength
  - gaze alignment vs online strength, vs the nonverbal-only rating, vs the speaker's motion expressiveness
Speech-level relations hold list constant. No permutation tests here; the point is whether sizes move.
Two kinds of change: analysis-level (window, exclusion threshold, sample) are applied directly;
preprocessing-level (pupil interpolation limit, pulse-peak criterion) rerun the preprocessing into a
temporary folder (data/01_processed_data/_sensitivity, not in git).

Run:     python 03_sensitivity.py
Outputs: results/sensitivity/key_results.csv, report.md
"""
import json
import os
import shutil
import subprocess
import sys
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
WORKER = "--worker" in sys.argv


def worker():
    import config
    from isc_tools import CHANNELS, load, partial_r, specific_isc, z_in_list
    opt = json.loads(os.environ.get("NSFPS_SENS", "{}"))

    def select(tr, table):
        share = {"gaze": "gaze_valid_share", "pupil": "pupil_valid_share", "hr": "hr_valid_share", "gsr": "gsr_valid_share"}[table]
        ok = tr[share] >= 1 - opt.get("max_invalid", config.MAX_INVALID)
        if table == "hr":
            ok &= tr.beat_coverage >= config.MIN_BEAT_COVERAGE
        if table == "gsr":
            ok &= tr.gsr_levels >= opt.get("gsr_min_levels", config.GSR_MIN_LEVELS)
        if opt.get("complete_only"):
            ok &= tr.viewer_status == "complete"
        if opt.get("drop_speech"):
            ok &= tr.stimulus_id != opt["drop_speech"]
        n = tr[ok].groupby("viewer").size().reindex(tr.viewer).fillna(0).to_numpy()
        return ok & (n >= config.MIN_TRIALS)

    out, speech = {}, {}
    for name, (table, files) in CHANNELS.items():
        v_means, s_vals, n_tr = [], {}, 0
        for lst, (viewers, speeches, x) in load(table, files, select).items():
            r = np.mean([specific_isc(x[f]) for f in range(x.shape[0])], 0)
            v_means += list(np.nanmean(r, 1))
            s_vals.update(dict(zip(speeches, np.nanmean(r, 0))))
            n_tr += int(np.isfinite(r).sum())
        v = np.array(v_means)
        v = v[np.isfinite(v)]
        out[f"{name}_difference"], out[f"{name}_d"], out[f"{name}_viewers"], out[f"{name}_trials"] = v.mean(), v.mean() / v.std(ddof=1), len(v), n_tr
        speech[f"isc_{name}"] = s_vals
    stim = pd.read_csv(config.ANALYSIS / "stimuli.csv")[["list", "stimulus_id", "online_engagement_NVV", "online_engagement_NV", "speaker_motion_expressiveness"]]
    sp = stim.merge(pd.DataFrame(speech), left_on="stimulus_id", right_index=True)
    for c in CHANNELS:
        sp[f"z_{c}"] = z_in_list(sp, f"isc_{c}")
    sp["alignment"] = sp[[f"z_{c}" for c in CHANNELS]].mean(1)
    for c in ("online_engagement_NVV", "online_engagement_NV", "speaker_motion_expressiveness"):
        sp["s_" + c] = z_in_list(sp, c)
    out["h2a_composite_r"] = partial_r(sp, "alignment", "s_online_engagement_NVV")["r"]
    out["gaze_vs_online_r"] = partial_r(sp, "isc_gaze", "s_online_engagement_NVV")["r"]
    out["gaze_vs_nonverbal_r"] = partial_r(sp, "isc_gaze", "s_online_engagement_NV")["r"]
    out["gaze_vs_motion_r"] = partial_r(sp, "isc_gaze", "s_speaker_motion_expressiveness")["r"]
    out["n_speeches"] = len(sp)
    print("RESULT " + json.dumps(out))


def run(label, overrides=None, sens=None, preprocess=()):
    """Runs the worker (after rerunning the listed preprocessing scripts, if any) and returns its numbers."""
    import config
    env = dict(os.environ)
    ov = dict(overrides or {})
    if preprocess:
        tmp = config.PROCESSED / "_sensitivity" / label.replace(" ", "_").replace("%", "pct")
        (tmp / "processed").mkdir(parents=True, exist_ok=True)
        shutil.copytree(config.ANALYSIS, tmp / "analysis", dirs_exist_ok=True)
        for f in ("trial_manifest.csv", "gaze_yaw.csv", "gaze_pitch.csv"):
            shutil.copy(config.PROCESSED / f, tmp / "processed" / f)
        ov.update(PROCESSED=str(tmp / "processed"), ANALYSIS=str(tmp / "analysis"), RESULTS=str(tmp / "results"))
        env["NSFPS_OVERRIDES"] = json.dumps(ov)
        for script, tables, series in preprocess:
            subprocess.run([sys.executable, script], env=env, check=True, stdout=subprocess.DEVNULL)
            for t in tables:
                shutil.copy(tmp / "processed" / f"{t}.csv", tmp / "analysis" / f"{t}.csv")
            for s in series:
                shutil.copy(tmp / "processed" / f"{s}.csv", tmp / "analysis" / "timeseries" / f"{s}.csv")
    env["NSFPS_OVERRIDES"] = json.dumps(ov)
    env["NSFPS_SENS"] = json.dumps(sens or {})
    res = subprocess.run([sys.executable, __file__, "--worker"], env=env, check=True, capture_output=True, text=True).stdout
    line = next(l for l in res.splitlines() if l.startswith("RESULT "))
    print("done:", label)
    return dict(variant=label, **json.loads(line[7:]))


if WORKER:
    worker()
else:
    import config
    PUPIL = ("01_preprocess_pupil.py", ["pupil_trials"], ["pupil_z"])
    PPG = ("01_preprocess_ppg.py", ["hr_trials"], ["hr_bpm"])
    out = config.RESULTS / "sensitivity"
    HAVE_RAW = config.RAW.exists() and any(config.RAW.glob("*/AUD*"))
    previous = pd.read_csv(out / "key_results.csv") if (out / "key_results.csv").exists() else None
    kept = []
    _run = run

    def run(label, overrides=None, sens=None, preprocess=()):
        """Variants that repeat the preprocessing need the raw recordings. Without them, the stored row is kept."""
        if preprocess and not HAVE_RAW:
            if previous is None or label not in set(previous.variant):
                raise SystemExit(f"'{label}' needs the raw recordings and no stored result exists.")
            kept.append(label)
            print("kept (needs raw recordings):", label)
            return previous[previous.variant == label].iloc[0].to_dict()
        return _run(label, overrides, sens, preprocess)

    rows = [
        run("Main analysis"),
        run("Window 0–60 s (onset included)", overrides={"WINDOW_S": [0, 60]}),
        run("Stricter trial exclusion (15% invalid)", sens={"max_invalid": 0.15}),
        run("Looser trial exclusion (40% invalid)", sens={"max_invalid": 0.40}),
        run("Complete sessions only, without AUD057", sens={"complete_only": True}),
        run("Without SUB071_SPEECH002", sens={"drop_speech": "SUB071_SPEECH002"}),
        run("Skin conductance: at least 10 A/D levels", sens={"gsr_min_levels": 10}),
        run("Pupil: gaps interpolated up to 0.5 s", overrides={"PUPIL_MAX_GAP_BINS": 5}, preprocess=[PUPIL]),
        run("Pulse peaks: prominence 30%", overrides={"PPG_MIN_PROMINENCE": 0.3}, preprocess=[PPG]),
        run("Pulse peaks: prominence 50%", overrides={"PPG_MIN_PROMINENCE": 0.5}, preprocess=[PPG]),
    ]
    shutil.rmtree(config.PROCESSED / "_sensitivity", ignore_errors=True)
    d = pd.DataFrame(rows)
    out.mkdir(parents=True, exist_ok=True)
    d.round(4).to_csv(out / "key_results.csv", index=False)
    ch = ["gaze", "pupil", "hr", "gsr_phasic"]
    lab = {"gaze": "Gaze", "pupil": "Pupil", "hr": "Heart rate", "gsr_phasic": "Skin conductance"}
    report = f"""# Sensitivity checks

Written by `scripts/03_sensitivity.py`. Each row changes one analytic decision; all else as in the main analysis. Values in this table are computed without equalizing audience size, so the first row can differ in the third decimal from the main reports.

## H1: same-talk minus different-talk similarity (effect size d over viewers; number of viewers)

| Variant | {' | '.join(lab[c] for c in ch)} |
|---|{'---|' * len(ch)}
{chr(10).join(f"| {r.variant} | " + ' | '.join(f"{r[c + '_difference']:.3f} (d = {r[c + '_d']:.2f}; n = {int(r[c + '_viewers'])})" for c in ch) + ' |' for _, r in d.iterrows())}

## Relations with strength and performance (speech level, list held constant)

| Variant | H2a: alignment composite vs online strength | Gaze vs online strength | Gaze vs nonverbal-only rating | Gaze vs motion expressiveness | Speeches in the data |
|---|---|---|---|---|---|
{chr(10).join(f"| {r.variant} | {r.h2a_composite_r:.2f} | {r.gaze_vs_online_r:.2f} | {r.gaze_vs_nonverbal_r:.2f} | {r.gaze_vs_motion_r:.2f} | {int(r.n_speeches)} |" for _, r in d.iterrows())}

{("Rows not recomputed in this run (they repeat the preprocessing and need the raw recordings; stored values kept): " + "; ".join(kept) + "." + chr(10) + chr(10)) if kept else ""}Not run: decomposition of skin conductance with cvxEDA (the phasic signal shows no talk-specific response under any setting above). Other variants reported elsewhere: pairwise and split-half ISC (`results/isc/report.md`); looking-away thresholds of 10° and 20°, gaze distance (`results/strength/report.md`).
"""
    (out / "report.md").write_text(report)
    print(report)
