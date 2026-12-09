"""Paths and shared parameters for the pipeline."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT.parent / "1_study" / "data"      # raw recordings, kept outside the repository (not shared)
EXTERNAL = RAW / "external"
PROCESSED = ROOT / "data" / "01_processed_data"
ANALYSIS = ROOT / "data" / "02_analysis_dataset"
RESULTS = ROOT / "results"

PARTS = {"A": RAW / "01_PART_A", "B": RAW / "02_PART_B"}

RANDOM_SEED = 42
N_SPLITS = 1000            # random split-halves for reliability estimates

# ratings: 12 items, 1-5; names as in the EEG study (2026_NSFPS_audience_eeg_isc)
RATING_ITEMS = ["engaging", "interesting", "enthusiastic", "charismatic", "competent", "nervous", "good_speaker",
                "interesting_topic", "informative", "clear", "credible", "easy_to_follow"]
RATING_SCALE_MAX = 5
REVERSED_ITEMS = ["nervous"]
PRIMARY_RATING = "engaging"

# time base and exclusion rules shared by all signal channels
SPEECH_S = 60.0
FS = 10                    # Hz, common sampling rate after preprocessing
WINDOW_S = (5.0, 60.0)     # analysis window; the first 5 s hold the generic onset response
MAX_INVALID = 0.25         # a trial is dropped for a channel if more than this share of 0-60 s is invalid
MIN_TRIALS = 7             # a viewer is dropped for a channel with fewer usable trials

# gaze
GAZE_AWAY_DEG = 15.0       # "looking away": gaze farther than this from the audience-median gaze
GAZE_AWAY_SENS = (10.0, 20.0)
GAZE_MAX_GAP_BINS = 5      # gaps up to 0.5 s (blinks) are bridged by interpolation; longer gaps stay missing
GAZE_MIN_OTHERS = 10       # viewers needed to define the audience-median gaze at a time point
SIGHTLAB_OK_SHARE = 0.40   # speeches whose mean SightLab on-speaker share exceeds this count as registered

# pupil
PUPIL_RANGE_MM = (1.5, 9.0)   # plausible diameters; values outside are treated as not detected
PUPIL_SPEED_MADS = 16         # samples changing faster than median + this many MADs (per trial) are removed
                              # (default of Kret & Sjak-Shie, 2019)
PUPIL_PAD_S = 0.15            # samples this close to a blink or dropout are removed (partly closed lid)
PUPIL_MAX_GAP_BINS = 10       # padded gaps up to 1.0 s (blinks) are interpolated; longer gaps stay missing
PUPIL_BASELINE_S = (-2.0, 0.0)  # pre-speech baseline for the change measure
BLINK_S = (0.1, 1.0)          # a dropout of this duration counts as a blink

# heart rate from the finger PPG
PPG_BAND_HZ = (0.5, 8.0)      # band-pass before peak detection (keeps the sharp systolic peak)
PPG_MIN_PROMINENCE = 0.4      # a pulse peak must stand out by this share of the local (3 s) signal range
PPG_UPSAMPLE = 4              # peak timing is refined on a 125 Hz grid
IBI_RANGE_S = (0.33, 1.5)     # 40-180 beats per minute
IBI_MAX_DEV = 0.25            # a beat interval may differ this much from the median of its 10 neighbours
PPG_EDGE_S = 1.0              # peaks this close to either end of the recording are not used (filter edge)
HR_MAX_GAP_S = 3.0            # heart rate is not interpolated across longer stretches without accepted beats
MIN_BEAT_COVERAGE = 0.80      # share of the speech covered by accepted beat intervals

# skin conductance
GSR_MIN_LEVELS = 5            # fewer distinct A/D levels during the speech: no usable signal
GSR_LOWPASS_HZ = 1.0
GSR_HIGHPASS_HZ = 0.05        # phasic component (as in Schmälzle, Cho, & Turner, 2026)
GSR_JUMP_MADS = 16            # sample-to-sample changes beyond this (viewer's session distribution) are artifacts
GSR_MAX_GAP_BINS = 10         # artifact gaps up to 1.0 s are interpolated
SCR_MIN_PROMINENCE = 1.0      # a response counts if its prominence exceeds this many viewer SDs of the phasic signal

# inter-subject correlation (H1)
N_PERM = 10000             # label permutations
ISC_MIN_OVERLAP = 0.5      # share of the analysis window that viewer trace and template must both cover
ISC_MIN_TEMPLATE = 5       # viewers needed at a time point for a template value


# Sensitivity analyses (03_sensitivity.py) rerun scripts with some of the settings above replaced.
# NSFPS_OVERRIDES is a JSON object, e.g. {"WINDOW_S": [0, 60], "PROCESSED": "/path"}; paths are given as strings.
import json as _json
import os as _os

for _k, _v in _json.loads(_os.environ.get("NSFPS_OVERRIDES", "{}")).items():
    assert _k in globals(), f"unknown setting {_k}"
    globals()[_k] = Path(_v) if isinstance(globals()[_k], Path) else tuple(_v) if isinstance(_v, list) else _v
