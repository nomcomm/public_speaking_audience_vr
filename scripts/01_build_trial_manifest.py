"""Trial manifest: one row per viewer x speech, before any signal processing.

For every trial it records which files exist, their checksums and timing, the speech onset
(Vizard "animation started" event), how the physio recording is positioned relative to that onset,
and file-level problems. Every later exclusion refers back to this table.

Inputs:  <raw data>/{01_PART_A, 02_PART_B, PARK_FOR_NOW}/<viewer>/   (config.RAW, not shared)
           Physio_RaterID_*_StimulusID_*.csv    IOM sensor: clock time, skin conductance, PPG (~30 Hz)
           Evaluation_RaterID_*_StimulusID_*.csv 12 ratings
           <session>__experiment_data/trial_data/<session>__trial_data_<position>.csv   Vizard log (eye, events)
Output:  data/01_processed_data/trial_manifest.csv   (contains session dates/clock times: local only)
"""
import csv
import datetime as dt
import hashlib
import re
import zoneinfo

import numpy as np
import pandas as pd

import config

TZ = zoneinfo.ZoneInfo("America/Detroit")   # lab clock; Vizard logs unix time, the IOM logs local clock time
SPEECH_S = 60.0

FOLDER_STATUS = {"01_PART_A": "complete", "02_PART_B": "complete", "PARK_FOR_NOW": "partial_session"}


def md5(path):
    return hashlib.md5(path.read_bytes()).hexdigest()


def read_vizard_trial(path):
    """Speech label, onset/offset (unix) and sample count from a Vizard trial log.

    Headers are inconsistent across files, so rows are parsed by position: unix time is field 2,
    label field 4; event rows carry 'animation started' / 'animation ended' as a field.
    """
    with open(path, newline="") as fh:
        rows = list(csv.reader(fh))[1:]
    out = dict(et_n_samples=len(rows), label=rows[0][4] if rows else None, onset_unix=np.nan, offset_unix=np.nan)
    for r in rows:
        fields = [f.strip().lower() for f in r]
        if np.isnan(out["onset_unix"]) and "animation started" in fields:
            out["onset_unix"] = float(r[2])
        if np.isnan(out["offset_unix"]) and "animation ended" in fields:
            out["offset_unix"] = float(r[2])
    return out


def read_physio(path, session_date):
    """Timing and basic signal checks of an IOM physio file (first line is a dummy header)."""
    lines = path.read_text().splitlines()[1:]
    good = [ln.split(",") for ln in lines if ln.count(",") == 4]
    t = pd.to_datetime([g[0] for g in good], format="%H:%M:%S.%f", errors="coerce")
    ok = ~t.isna()
    t = t[ok]
    scl = np.array([float(g[1]) for g, k in zip(good, ok) if k])
    stamps = [dt.datetime.combine(session_date, x.time(), tzinfo=TZ).timestamp() for x in t]
    d = np.diff(stamps)
    return dict(
        physio_n_samples=len(stamps),
        physio_n_malformed_lines=len(lines) - int(ok.sum()),
        physio_start_unix=stamps[0] if stamps else np.nan,
        physio_end_unix=stamps[-1] if stamps else np.nan,
        physio_fs_median=1 / np.median(d) if len(d) else np.nan,
        physio_max_gap_s=d.max() if len(d) else np.nan,
        gsr_n_unique=len(np.unique(scl)),
        gsr_raw_sd=scl.std() if len(scl) else np.nan,
    )


rows = []
for part_dir in [config.RAW / p for p in FOLDER_STATUS]:
    for vdir in sorted(p for p in part_dir.iterdir() if p.is_dir()):
        viewer = re.search(r"AUD\d{3}", vdir.name).group()
        session = next(vdir.glob("*__experiment_data"))
        session_date = dt.datetime.strptime(session.name[:10], "%m-%d-%Y").date()
        status = FOLDER_STATUS[part_dir.name] if not vdir.name.startswith("XXX_") else "set_aside_undocumented"

        viz = {}
        for f in session.glob("trial_data/*__trial_data_*.csv"):
            info = read_vizard_trial(f)
            stim = info.pop("label").replace("_anim_cut.fbx", "")
            viz[stim] = dict(trial_position=int(f.stem.rsplit("_", 1)[1]), **info)

        stims = set(viz) | {f.stem.split("StimulusID_")[1] for f in vdir.glob("*_StimulusID_*.csv")}
        for stim in sorted(stims):
            physio = vdir / f"Physio_RaterID_{viewer}_StimulusID_{stim}.csv"
            rating = vdir / f"Evaluation_RaterID_{viewer}_StimulusID_{stim}.csv"
            r = dict(viewer=viewer, stimulus_id=stim, folder=vdir.relative_to(config.RAW).as_posix(),
                     viewer_status=status, session_date=session_date.isoformat(),
                     has_vizard=stim in viz, has_physio=physio.exists(), has_rating=rating.exists(),
                     **viz.get(stim, {}))
            if physio.exists():
                r["physio_md5"] = md5(physio)
                r.update(read_physio(physio, session_date))
            rows.append(r)

m = pd.DataFrame(rows)
m.insert(2, "list", np.where(m.folder.str.contains("PART_A"), "A",
                             np.where(m.folder.str.contains("PART_B"), "B", None)))
# parked viewers: list follows from the speeches they saw
stim_list = m.dropna(subset=["list"]).groupby("stimulus_id")["list"].first()
m["list"] = m.stimulus_id.map(stim_list)

# timing relative to speech onset
m["physio_start_rel_onset_s"] = m.physio_start_unix - m.onset_unix
m["physio_end_rel_onset_s"] = m.physio_end_unix - m.onset_unix
# "animation ended" closes the whole Vizard trial (speech + rating screen), not the 60-s speech
m["onset_to_trial_end_s"] = m.offset_unix - m.onset_unix

# file-level flags (channel-specific quality control comes later, in preprocessing)
# A file whose checksum occurs more than once is a copy unless its clock time fits this trial's onset
# (the genuine recording starts a few seconds before the animation).
aligned = m.physio_start_rel_onset_s.between(-15, 0)
m["flag_physio_duplicate"] = (m.groupby("physio_md5").physio_md5.transform("size") > 1) & ~aligned
m["flag_no_onset"] = m.has_vizard & m.onset_unix.isna()
m["flag_physio_truncated"] = m.physio_n_malformed_lines.fillna(0) > 0
m["flag_physio_short"] = m.physio_end_rel_onset_s < SPEECH_S - 0.5
m["flag_physio_starts_late"] = m.physio_start_rel_onset_s > 0
m["flag_gsr_flat"] = m.gsr_n_unique <= 1

m["physio_usable"] = (m.has_physio & ~m.flag_physio_duplicate & ~m.flag_no_onset
                      & ~m.flag_physio_starts_late)
m["physio_exclusion_reason"] = np.select(
    [~m.has_physio, m.flag_physio_duplicate, m.flag_no_onset, m.flag_physio_starts_late],
    ["no physio file", "duplicate of another file", "no speech onset in Vizard log", "recording starts after onset"],
    default="")

config.PROCESSED.mkdir(parents=True, exist_ok=True)
m.sort_values(["viewer", "trial_position"]).to_csv(config.PROCESSED / "trial_manifest.csv", index=False)

print(f"{m.viewer.nunique()} viewers, {len(m)} trials  |  status: {m.groupby('viewer_status').viewer.nunique().to_dict()}")
print("trials per viewer:", m.groupby("viewer").size().value_counts().sort_index().to_dict())
print("files present:", m[["has_vizard", "has_physio", "has_rating"]].sum().to_dict())
print("onset offset of physio start (s):", m.physio_start_rel_onset_s.describe().round(2).to_dict())
print("physio end re onset (s):", m.physio_end_rel_onset_s.describe().round(2).to_dict())
print("onset to trial end (s):", m.onset_to_trial_end_s.describe().round(2).to_dict())
print("physio fs (Hz):", m.physio_fs_median.describe().round(2).to_dict())
print("flags:", m.filter(like="flag_").sum().to_dict())
print("physio exclusions:", m.physio_exclusion_reason.value_counts().to_dict())
print("speeches per list:", m.groupby("list").stimulus_id.nunique().to_dict())
