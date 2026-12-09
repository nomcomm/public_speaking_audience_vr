"""Rerun every analysis from the de-identified tables in data/02_analysis_dataset.

    python run_analysis.py            # all analyses (results/ is rewritten)
    python run_analysis.py --with-preprocessing   # also raw -> derived tables; needs the raw data (not shared; config.RAW)

The scripts run in a fixed order because some read tables written by earlier ones
(03_strength.py writes results/strength/speech_measures.csv and trial_isc.csv). Random numbers use a
fixed seed (config.RANDOM_SEED), so a rerun reproduces the stored results exactly. Tested with the
library versions in requirements.txt.
"""
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREPROCESSING = ["01_build_trial_manifest.py", "01_extract_ratings.py", "01_clean_questionnaires.py", "01_preprocess_gaze.py",
                 "01_preprocess_pupil.py", "01_preprocess_ppg.py", "01_preprocess_gsr.py", "02_build_stimulus_table.py",
                 "02_build_analysis_dataset.py"]
ANALYSES = ["03_ratings_and_immersion.py", "03_isc.py", "03_strength.py", "03_exploratory.py", "03_magnitude.py",
            "03_session_effects.py", "03_descriptives.py", "03_gaze_validation.py", "03_sensitivity.py", "03_figures_speeches.py",
            "03_figures_gaze.py",
            "04_key_results.py", "05_figure2.py", "05_figure3.py", "05_figure4.py", "06_supplement.py"]

todo = (PREPROCESSING if "--with-preprocessing" in sys.argv else []) + ANALYSES
start = time.time()
for script in todo:
    if not (HERE / script).exists():
        print(f"-- {script}: not present, skipped")
        continue
    t = time.time()
    r = subprocess.run([sys.executable, script], cwd=HERE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    if r.returncode:
        print(r.stderr[-3000:])
        raise SystemExit(f"FAILED: {script}")
    print(f"ok  {script:32s} {time.time() - t:6.0f} s")
print(f"all done in {(time.time() - start) / 60:.1f} min")
