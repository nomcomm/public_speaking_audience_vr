"""Reading the IOM sensor files (skin conductance and PPG), shared by the PPG and GSR preprocessing.

Each file: a dummy header line, then `clock time, skin conductance (A/D counts, steps of 8), PPG, 0, constant`.
Nominal rate 31.25 Hz with about 5 % dropped samples. Time is expressed relative to speech onset using the
recording's start offset from the trial manifest (shared wall clock with the Vizard log).
"""
import numpy as np
import pandas as pd

import config

FS_RAW = 31.25
PRE = 5.0                                            # seconds kept before speech onset
N_PRE, N = int(PRE * config.FS), int(config.SPEECH_S * config.FS)
T_ALL = (np.arange(N_PRE + N) - N_PRE) / config.FS   # -5.0 ... 59.9 at 10 Hz
T = T_ALL[N_PRE:]
WIN = (T >= config.WINDOW_S[0]) & (T < config.WINDOW_S[1])
BASE = T_ALL < 0


def _num(x):
    try:
        return float(x)
    except ValueError:
        return np.nan


def read_physio(folder, viewer, stimulus_id, start_rel_onset_s):
    """t (s from speech onset), gsr (counts), ppg (device units) for one trial."""
    path = config.RAW / folder / f"Physio_RaterID_{viewer}_StimulusID_{stimulus_id}.csv"
    rows = [ln.split(",") for ln in path.read_text().splitlines()[1:] if ln.count(",") == 4]
    clock = pd.to_datetime([r[0] for r in rows], format="%H:%M:%S.%f", errors="coerce")
    sod = (clock.hour * 3600 + clock.minute * 60 + clock.second + clock.microsecond / 1e6).to_numpy(float)
    gsr = np.array([_num(r[1]) for r in rows])
    ppg = np.array([_num(r[2]) for r in rows])
    ok = np.isfinite(sod) & np.isfinite(gsr) & np.isfinite(ppg)
    sod, gsr, ppg = sod[ok], gsr[ok], ppg[ok]
    return sod - sod[0] + start_rel_onset_s, gsr, ppg


def usable_flags(m, usable, label):
    """Adds <label>_viewer_usable and returns the mask of trials that enter the analysis."""
    n = m[usable].groupby("viewer").size().reindex(m.viewer).fillna(0).to_numpy()
    m[f"{label}_viewer_usable"] = n >= config.MIN_TRIALS
    return (usable & m[f"{label}_viewer_usable"]).to_numpy()


def session_table(m, valid_col, usable_col, extra):
    third = pd.cut(m.trial_position, [0, 5, 10, 14], labels=["1-5", "6-10", "11-14"])
    return m.assign(third=third).groupby("third", observed=True).agg(
        valid=(valid_col, "mean"), dropped=(usable_col, lambda x: 1 - x.mean()), **extra)


def speech_timecourses(m, use, arrays, path):
    """Mean, SE and n over viewers for every speech and time point (-5 ... 60 s); long format, for plotting.

    arrays: dict name -> [trial, time] array on the T_ALL time base (already normalized within viewer)."""
    rows = []
    for stim, idx in m[use].groupby("stimulus_id").indices.items():
        idx = m[use].index[idx]
        d = dict(stimulus_id=stim, time_s=T_ALL)
        for name, a in arrays.items():
            x = a[idx]
            n = np.isfinite(x).sum(0)
            d[name], d[name + "_se"], d[name + "_n"] = np.nanmean(x, 0), np.nanstd(x, 0, ddof=1) / np.sqrt(np.maximum(n, 1)), n
        rows.append(pd.DataFrame(d))
    pd.concat(rows).round(4).to_csv(path, index=False)
