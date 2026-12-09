"""Reading Vizard/SightLab trial logs, shared by the gaze and pupil preprocessing.

The logs are parsed by position relative to the FIXATION/SACCADE field: header rows are corrupted
(they lose names from trial to trial while the data rows stay complete), and two viewers (AUD001,
AUD002) were recorded with an older column layout without SightLab's object flag.
"""
import csv

import numpy as np
import pandas as pd

import config


def _num(x):
    try:
        return float(x)
    except ValueError:
        return np.nan


def trial_path(folder, trial_position):
    session = next((config.RAW / folder).glob("*__experiment_data"))
    return next(session.glob(f"trial_data/*__trial_data_{int(trial_position)}.csv"))


def read_trial(path, onset_unix, t_min=0.0, t_max=config.SPEECH_S):
    """Samples with t_min <= t < t_max (s from speech onset).

    Columns: t, pupil (mm; 0 = not detected), yaw, pitch (gaze direction, deg, from head and eye angles),
    valid (pupil detected and angles plausible), flag (SightLab: gaze on the speaker object; NaN in the
    old layout), hit_yaw, hit_pitch (direction from the head to the logged gaze hit point, if any),
    headset_hr (the headset's own heart-rate estimate, BPM; 0 = none).
    """
    out = []
    with open(path, newline="", errors="ignore") as fh:
        rows = csv.reader(fh)
        next(rows)
        for r in rows:
            f = next((i for i in (24, 21) if i < len(r) and r[i] in ("FIXATION", "SACCADE")), None)
            if f is None:
                continue
            t = _num(r[2]) - onset_unix
            if not t_min <= t < t_max:
                continue
            new_layout = f == 24
            full = len(r) >= (32 if new_layout else 28)          # last field (event) present
            pupil = _num(r[30] if new_layout else r[-2] if full else r[-1])
            headset_hr = _num(r[29] if new_layout else r[-3] if full else r[-2])
            lyaw, lpitch, ryaw, rpitch = _num(r[f - 12]), _num(r[f - 11]), _num(r[f - 9]), _num(r[f - 8])
            hx, hy, hz, hyaw, hpitch = (_num(r[f - k]) for k in (6, 5, 4, 3, 2))
            yaw = hyaw + (lyaw + ryaw) / 2
            pitch = -(hpitch + (lpitch + rpitch) / 2)
            flag = (r[f + 3].strip() == "SpeakerAnimation") if new_layout else np.nan
            hit_yaw = hit_pitch = np.nan
            if new_layout:
                ix, iy, iz = _num(r[6]), _num(r[7]), _num(r[8])
                if (ix, iy, iz) != (0.0, 0.0, 0.0) and abs(ix) < 50:
                    hit_yaw = np.degrees(np.arctan2(ix - hx, iz - hz))
                    hit_pitch = np.degrees(np.arctan2(iy - hy, np.hypot(ix - hx, iz - hz)))
            valid = pupil > 0 and abs(yaw) < 90 and abs(pitch) < 90
            out.append((t, pupil, yaw, pitch, valid, flag, hit_yaw, hit_pitch, headset_hr))
    return pd.DataFrame(out, columns=["t", "pupil", "yaw", "pitch", "valid", "flag", "hit_yaw", "hit_pitch", "headset_hr"])


def fill_short_gaps(x, max_bins):
    """Linear interpolation of interior gaps of at most max_bins samples; longer gaps stay missing."""
    x = np.asarray(x, float).copy()
    nan = np.isnan(x)
    if not nan.any() or nan.all():
        return x
    filled = pd.Series(x).interpolate(limit_area="inside").to_numpy()
    edges = np.flatnonzero(np.diff(np.r_[False, nan, False].astype(int)))
    for start, stop in zip(edges[::2], edges[1::2]):
        if stop - start <= max_bins:
            x[start:stop] = filled[start:stop]
    return x
