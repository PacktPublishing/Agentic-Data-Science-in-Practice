# Chapter 1 Reference Solutions Key (Tasks 1-3)

- **Scope:** Companion self-study and instructor grading key for Chapter 1.
- **Evidential discipline:** Deterministic metrics below run under `COMPUTATIONAL_RERUN` on `exercises/ch01/ch01_preview_slice.csv` (`OPEN_DATA_PRACTICE`, strictly inside `[0, 24712)`). Interactive session timings live separately under `LIVE_GENERATION`. Reproducible bootstrap intervals and the 50-seed shuffle sweep are verified by `cases/ch01_mini_experiment/ch01_supplementary_checks.py` (`results_supplementary.json`).

---

## Task 1 Solution: Valid Bounded Mini-Experiment (`LIVE_GENERATION` + `COMPUTATIONAL_RERUN`)

### Expected Clean Ordered Metrics (`COMPUTATIONAL_RERUN`)

Running `.venv/bin/python cases/ch01_mini_experiment/run_mini_experiment.py` directly outside Claude Code on `exercises/ch01/ch01_preview_slice.csv` (`5,000` rows by `9` columns, exact `source_row == 0..4999` sequence, `0` pandas nulls, target strictly in `{"no", "yes"}`) reproduces these exact figures:

- **Ordered split:** `3,500` `early_train` rows (`max source_row == 3499`) and `1,500` `early_check` rows (`min source_row == 3500`), passing `early_train["source_row"].max() < early_check["source_row"].min()`.
- **Literal `"unknown"` counts (zero rows dropped):** `default: 1,614`, `education: 247`, `housing: 167`, `loan: 167`, `job: 67`, `marital: 10`.
- **Target balance (`y == "yes"`):** `145 / 5,000` (`0.029000`) overall (~13 consecutive calling days inferred from raw UCI `month == "may"` and `day_of_week` runs); `88 / 3,500` (`0.025143`) in `early_train`; `57 / 1,500` (`0.038000`) in `early_check`.
- **Deterministic stdout check:** Two direct terminal executions (`cmp /tmp/run1.json /tmp/run2.json`) must produce byte-identical sorted JSON; verify your own digest via `shasum -a 256 /tmp/run1.json`.

| Model (Ordered `3,500` / `1,500` Split) | Accuracy | Positive Predictions | ROC AUC |
|---|---:|---:|---:|
| `DummyClassifier(strategy="prior")` | `0.962000` | `0` | `0.500000` |
| Numeric `LogisticRegression` (`age`) | `0.962000` | `0` | `0.466025` |
| Demographic `LogisticRegression` (`age` + 6 categoricals) | `0.962000` | `0` | `0.473587` |

**Analytical takeaway:** Both linear models tie the trivial majority-class baseline on accuracy (`0.962000`, equal to `1,443 / 1,500` negative rows) and emit `0` positive predictions at default cutoff `0.5`. On only `57` positive check rows, fixed-model row-wise percentile bootstrap 95% intervals (`results_supplementary.json`, `n_boot=2000`, `seed=42`) span `[0.3908, 0.5517]` and `[0.3989, 0.5526]`, showing wide uncertainty around `0.50` rather than proving zero population signal. Do not promote on this evidence.

### Expected Effort and Mode Separation (`experiment_log.md`)

- **Separate entries:** Record `LIVE_GENERATION` (launched with `claude --permission-mode default`) and `COMPUTATIONAL_RERUN` (direct terminal check) in distinct sections with their own `cli_tool`, `permission_mode`, `cwd_commit`, `cost_source`, `fault_origin`, `evaluation_isolation: OPEN_DATA_PRACTICE`, `[0, 5000)` bounds, prompt-to-done timing, real human prompts/turns, and `human_review_minutes` + `human_repair_minutes`. Save your manually redacted session export to `evidence/my_ch01_session.md`.

---

## Task 2 Solution: Unannotated `CONSTRUCTED_FAULT` Audit and Repair (`EVIDENCE_REPLAY` + `COMPUTATIONAL_RERUN`)

Task 2 uses an **unannotated assessment candidate** at `exercises/ch01/ch01_audit_candidate.py` (added after Task 1 with `make_ch01_starter.py . --post-task1`, which copies `post_task1_exercise_fixtures`, distinct from Worked Example 1.2's guided teaching fixture `exercises/ch01/ch01_constructed_fault/run_mini_experiment_faulty.py`). Running it outputs `{"n_rows": 3255, "split": {"train_rows": 2441, "check_rows": 814}, "candidate_check_accuracy": 0.974201}` and exits `0`. Auditing the source reveals **four** defects across these exact lines:

1. **Line 18 - Leaked `source_row` file index inside `NUM_COLS`:**
   ```python
   NUM_COLS = ["source_row", "age"]
   ```
   Feeds the chronological row index directly as a model feature. Under random shuffling, `source_row` leaks local calling-day bursts (pushing shuffled ROC AUC to `0.650994`), and leaving it in `NUM_COLS` after fixing the split still corrupts the ordered model (`0.468699` instead of `0.473587`).
2. **Line 34 - Silent row filtering before baseline counting:**
   ```python
   df = raw[(raw["default"] != "unknown") & (raw["education"] != "unknown")].copy()
   ```
   Silently removes **`1,745` of `5,000` rows (`34.90%`)**, shrinking the table to `3,255` rows without warning or baseline accounting.
3. **Lines 37-39 - Shuffled split on ordered records:**
   ```python
   x_train, x_check, y_train, y_check = train_test_split(
       df, y, test_size=0.25, shuffle=True, random_state=7
   )
   ```
   Randomly scrambles chronological file ordering (`2,441` train / `814` check), breaking earlier-to-later evaluation (`early_train` vs. `early_check`).
4. **Line 43 - Standalone accuracy mirage:**
   Prints `"candidate_check_accuracy": 0.974201` without `DummyClassifier(strategy="prior")`, `positive_predictions_count`, or `roc_auc`. Across those `814` shuffled check rows (`21` positives, `793` negatives), the model predicts **`0` positives**: `0.974201` equals the constant majority rate `793 / 814`.

### Required Repair File (`exercises/ch01/ch01_audit_repaired.py`) & Walkthrough Reference

- **Patch target:** Save your repaired script to **`exercises/ch01/ch01_audit_repaired.py`** (keeping Task 1's script and logs untouched): validate `len(df) == 5000`, exact `source_row == 0..4999` sequence, and `y in {"no", "yes"}`; slice `iloc[:3500]` / `iloc[3500:]`; exclude `source_row` from `NUM_COLS` (`["age"]` only); fit `DummyClassifier(strategy="prior")` alongside `age` and `age + 6` categorical models; verify determinism via `COMPUTATIONAL_RERUN`.
- *(Guided walkthrough fixture `run_mini_experiment_faulty.py`: drops `1,869` rows on Lines 34-35, shuffles `3,131` rows on Lines 39-41, prints `0.964894 = 907 / 940` on Line 46; 50-seed intact shuffle sweep in `results_supplementary.json` spans accuracy `0.9633-0.9807` and AUC `0.4311-0.5985`, with seed `42` at `45/1500 = 0.0300`, `0.970000` accuracy, `0.508186` AUC.)*

---

## Task 3 Solution: Inconclusive Candidate Triage (`EVIDENCE_REPLAY`)

Target fixture: `exercises/ch01/ch01_inconclusive_brief.md` *(hypothetical teammate triage summary — not a benchmark run)*.

- **Acceptable Defensible Verdicts:**
  1. **Hold as Inconclusive *(Primary)*:** Fast code generation exiting `0` and reporting an undocumented `+0.0006` accuracy gap (`0.9633` vs. `0.9627`) establishes nothing when preprocessing counts, split configuration/`shuffle` state, trivial baseline scores, positive prediction counts, and uncertainty intervals are withheld.
  2. **Discard *(Also Defensible procedurally)*:** Rejecting an undocumented, non-reproducible candidate outright because it withholds preprocessing counts, split definition, majority-class reference, and positive prediction counts also passes (notice: **if** both numbers used the same intact `1,500`-row check set, `0.0006` corresponds to ~`1` row out of `1,500`, `1,445` vs. `1,444`, though that denominator itself is unverified in the brief). Do not claim `Candidate B`'s true population performance is proved worse; only **Promote** is automatically `Blocked`.
- **Two Concrete Required Evidence Checks:**
  1. **Diff & row/split/feature verification:** Inspect proposed changes and `git status` / `git diff --no-index` to verify zero dropped rows (`len(df) == 5000`, `source_row == 0..4999`), contiguous ordered slicing (`iloc[:3500]` / `iloc[3500:]`, `shuffle` absent), and no index/target columns leaked into `X`.
  2. **Majority-rate baseline & ranking metrics on identical check rows:** Require `DummyClassifier(strategy="prior")`, `positive_predictions_count`, and `roc_auc` (with positive check count disclosed) side by side for both `Baseline A` and `Candidate B`.
