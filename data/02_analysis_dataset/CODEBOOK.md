# Codebook for `data/02_analysis_dataset/`

De-identified tables from which all analyses start. Written by `scripts/02_build_analysis_dataset.py` and `scripts/02_build_stimulus_table.py`.

## Terms used throughout

- **Viewer**: one of 80 participants, `AUD001` to `AUD080`.
- **Talk** (in the scripts also "speech" or "stimulus"): one of 28 one-minute talks, `SUBxxx_SPEECHyyy`. The talk runs from 0 to 60 s; all times are relative to its onset.
- **Recording** (in the scripts "trial"): one viewer watching one talk. 1,104 recordings in total.
- **Measure** (in the scripts "channel"): gaze, pupil size, heart rate, skin conductance.
- A recording is **usable** for a measure if at most 25% of the talk is without valid signal (heart rate: accepted beats cover at least 80% of the talk). A viewer is usable for a measure with at least 7 usable recordings.
- Columns ending in `_z` are in standard deviation units of that viewer's own signal over the whole session.
- **Baseline**: the 2 s before the talk starts.
- Empty cells mean "not available".

## Columns shared by the recording-level tables

| Column | Meaning |
|---|---|
| `viewer` | viewer identifier |
| `stimulus_id` | talk identifier |
| `list` | set of talks, A or B; each viewer saw the 14 talks of one set |
| `trial_position` | position of the talk in the viewer's session, 1 to 14 (order randomized per viewer) |
| `viewer_status` | `complete`: all 14 talks watched; `partial_session`: session ended early |

## `ratings.csv` (one row per recording)

Twelve ratings given after each talk, each from 1 (low) to 5 (high): `engaging`, `interesting`, `enthusiastic`, `charismatic`, `competent`, `nervous`, `good_speaker`, `interesting_topic`, `informative`, `clear`, `credible`, `easy_to_follow`. The first two concern the talk overall, the next five the speaker, the last five the content. `engaging` is the primary rating.

## `questionnaires.csv` (one row per viewer)

| Column | Meaning |
|---|---|
| `sick_*` (9 columns) | symptoms after the session, 1 to 4 (higher = stronger): discomfort, fatigue, eyestrain, difficulty focusing, headache, fullness of head, blurred vision, dizziness, vertigo (VR Sickness Questionnaire) |
| `presence_*` (5 columns) | spatial presence, 1 (strongly disagree) to 5 (Spatial Presence Experience Scale) |
| `sickness_mean`, `presence_mean` | mean of the nine and of the five items |

Age and gender are not given per viewer; see `sample.csv`.

## `sample.csv` (totals for the sample)

Two columns, `measure` and `value`: number of viewers, number of viewers by gender, and for age the number of viewers with a recorded age, mean, standard deviation, youngest and oldest.

## `stimuli.csv` (one row per talk)

| Column | Meaning | Source |
|---|---|---|
| `speaker_vocal_arousal`, `speaker_vocal_dominance`, `speaker_vocal_valence` | estimates from a speech emotion model applied to the original voice recording, 0 to 1 | speaker study |
| `speaker_words_per_min` | speaking rate | speaker study |
| `speaker_motion_expressiveness`, `speaker_motion_openness` | expressiveness of movement and openness of posture, from the motion capture recording | speaker study |
| `online_engagement_NVV` | mean engagement rating (1 to 7) by an online audience that watched the re-animated talk with sound | online ratings study |
| `online_engagement_NV` | the same for an online audience that watched the silent animation | online ratings study |

The table holds measures of the delivery only; it contains nothing about the speakers as persons. The analyses use `speaker_motion_expressiveness`, `speaker_words_per_min`, `speaker_vocal_arousal` and the two online ratings.

## `online_crm_timecourses.csv` (one row per talk, version and time point)

Continuous engagement ratings by the online audiences. `version`: NVV with sound, NV silent animation. `time_s`: 0 to 59.5 s in steps of 0.5 s. `crm_engagement`: mean rating across raters at that moment, on the continuous scale of the online study.

## `trials.csv` (one row per recording): files and timing

| Column | Meaning |
|---|---|
| `has_physio`, `has_rating` | sensor file and rating file exist |
| `physio_start_rel_onset_s`, `physio_end_rel_onset_s` | start and end of the sensor recording relative to the start of the talk, in seconds |
| `physio_fs_median` | sampling rate of the finger sensor (Hz) |
| `physio_max_gap_s` | longest gap between two samples |
| `et_n_samples` | number of eye-tracker samples |
| `gsr_raw_sd` | standard deviation of the raw skin conductance signal, in device counts |
| `flag_physio_duplicate` | the sensor file is a copy of another recording's file |
| `flag_no_onset` | no start time of the talk in the log |
| `flag_physio_truncated` | the sensor file has malformed lines |
| `flag_physio_short` | the sensor recording ends before the talk does |
| `flag_physio_starts_late` | the sensor recording starts after the talk |
| `flag_gsr_flat` | skin conductance does not vary |
| `physio_usable`, `physio_exclusion_reason` | whether the sensor file can be used, and if not, why |

## `gaze_trials.csv` (one row per recording)

| Column | Meaning |
|---|---|
| `et_fs` | eye-tracker samples per second during the talk |
| `raw_valid_share` | share of eye-tracker samples with valid gaze |
| `gaze_valid_share` | share of the talk with valid gaze at 10 Hz |
| `gaze_usable`, `gaze_viewer_usable`, `gaze_exclusion_reason` | see "usable" above |
| `looking_away` | share of the talk (5 to 60 s) in which gaze was more than 15° from the median gaze of the other viewers of the talk |
| `looking_away_10`, `looking_away_20` | the same with 10° and 20° |
| `gaze_dist_mean`, `gaze_dist_median` | mean and median distance from that median gaze, in degrees |
| `sightlab_on_speaker` | share of the talk in which the experiment software logged gaze on the speaker |

## `pupil_trials.csv` (one row per recording)

| Column | Meaning |
|---|---|
| `et_fs` | eye-tracker samples per second during the talk |
| `share_not_detected` | share of samples with no pupil or a diameter outside 1.5 to 9 mm |
| `share_speed` | share of samples removed for implausibly fast change |
| `share_padded` | share of samples removed because they lie within 150 ms of a dropout |
| `pupil_measured_share`, `pupil_valid_share` | share of the talk with data at 10 Hz before and after interpolating gaps of up to 1 s |
| `pupil_usable`, `pupil_viewer_usable`, `pupil_exclusion_reason` | see "usable" above |
| `blinks_per_min` | blinks per minute over the talk |
| `blinks_w1`, `blinks_w2`, `blinks_w3` | blinks per minute in the first, second and last third of the talk |
| `pupil_viewer_mean_mm`, `pupil_viewer_sd_mm` | the viewer's mean and standard deviation of pupil diameter over the session |
| `pupil_baseline_z` | pupil size in the baseline |
| `pupil_mean_z`, `pupil_sd_z` | mean and standard deviation of pupil size from 5 to 60 s |
| `pupil_change_z` | `pupil_mean_z` minus `pupil_baseline_z` |

## `hr_trials.csv` (one row per recording)

| Column | Meaning |
|---|---|
| `n_beats` | pulse beats detected during the talk |
| `beat_coverage` | share of the talk covered by accepted intervals between beats |
| `share_rejected` | share of intervals rejected (outside 40 to 180 beats per minute, or more than 25% from the median of their neighbours) |
| `hr_valid_share` | share of the talk with heart rate at 10 Hz |
| `hr_usable`, `hr_viewer_usable`, `hr_exclusion_reason` | see "usable" above |
| `hr_viewer_mean` | the viewer's mean heart rate over their usable recordings (beats per minute) |
| `hr_baseline` | heart rate in the baseline |
| `hr_mean`, `hr_sd` | mean and standard deviation of heart rate from 5 to 60 s |
| `hr_change` | `hr_mean` minus `hr_baseline` |
| `headset_hr` | mean of the headset's own heart-rate sensor during the talk, where available |

## `gsr_trials.csv` (one row per recording)

| Column | Meaning |
|---|---|
| `gsr_levels` | number of distinct values of the raw signal during the talk |
| `gsr_range_counts` | range of the raw signal, in device counts |
| `gsr_has_signal` | at least 5 distinct values |
| `gsr_share_jumps` | share of the talk removed as abrupt jumps |
| `gsr_valid_share` | share of the talk with valid signal at 10 Hz |
| `gsr_usable`, `gsr_viewer_usable`, `gsr_exclusion_reason` | see "usable" above |
| `gsr_phasic_sd` | standard deviation of the phasic component from 5 to 60 s |
| `scr_per_min` | skin conductance responses per minute (peaks of the phasic component) |
| `gsr_baseline_z` | level in the baseline |
| `gsr_level_mean_z` | mean level from 5 to 60 s |
| `gsr_level_change_z` | `gsr_level_mean_z` minus `gsr_baseline_z` |
| `gsr_rise_skew` | skewness of the sample-to-sample change; above 0 means fast rises and slow recoveries |

## `timeseries/` (one row per recording, one column per time point)

Each file has the columns `viewer`, `stimulus_id` and `t0.0` to `t59.9`: 600 values at 10 Hz from the start of the talk. Empty cells are moments without valid signal.

| File | Content | Unit |
|---|---|---|
| `gaze_yaw.csv` | horizontal direction of gaze in the room | degrees |
| `gaze_pitch.csv` | vertical direction of gaze in the room | degrees |
| `gaze_dist.csv` | distance of gaze from the median gaze of the other viewers of the talk | degrees |
| `pupil_z.csv` | pupil size | SD of the viewer's session |
| `hr_bpm.csv` | heart rate | beats per minute |
| `gsr_level_z.csv` | skin conductance, level (low-pass filtered at 1 Hz) | SD of the viewer's session |
| `gsr_phasic_z.csv` | skin conductance, phasic component (high-pass filtered at 0.05 Hz) | SD of the viewer's session |
