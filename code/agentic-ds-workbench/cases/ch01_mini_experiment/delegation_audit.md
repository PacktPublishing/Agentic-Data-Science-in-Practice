# Chapter 1 Delegation-versus-Judgment Audit Note

- **live_record:** `evidential_mode: LIVE_GENERATION` | `fault_origin: CLEAN_BASELINE` (`evidence/ch01_claude_session.md`)
- **rerun_record:** `evidential_mode: COMPUTATIONAL_RERUN` | `fault_origin: CLEAN_BASELINE` (`results.json`, SHA-256 `0e3f1519...`)
- **audit_drill:** `evidential_mode: EVIDENCE_REPLAY` + `COMPUTATIONAL_RERUN` | `fault_origin: CONSTRUCTED_FAULT` (`run_mini_experiment_faulty.py`)
- **evaluation_isolation:** `OPEN_DATA_PRACTICE`

## 1. Delegated (Agent Boilerplate Drafted)
- Drafted pandas validation, stderr EDA summaries (`"unknown"` counts, target rates), ordered slicing, and `Pipeline` models in `cases/ch01_mini_experiment/run_mini_experiment.py` (`137` lines).

## 2. Verified (Human Checks Run)
- Inspected proposed write diff (`2` min), inspected untracked output (`git status` / `git diff --no-index`), approved execution, confirmed `0` dropped rows, `source_row` order `3499 < 3500`, and identical `COMPUTATIONAL_RERUN` JSON (`cmp`).

## 3. Rejected / Repaired (CONSTRUCTED_FAULT Guided Walkthrough)
- **Row conservation (`Lines 34-35`, `run_mini_experiment_faulty.py`):** Silent `.dropna()` + `"unknown"` filter removed `1,869` rows (`37.38%`); replaced with explicit `assert len(df) == 5000` and identity checks.
- **Ordered split (`Lines 39-41`, `run_mini_experiment_faulty.py`):** `train_test_split(..., shuffle=True)` mixed ordering; replaced with `iloc[:3500]` / `iloc[3500:]` and monotonic `source_row` asserts.
- **Accuracy mirage (`Line 46`, `run_mini_experiment_faulty.py`):** Standalone `0.964894` masked `0` positives (`907 / 940`); replaced with `DummyClassifier`, `positive_predictions_count`, and `roc_auc`.

## 4. Effort & Decision Verdict
- **Effort:** Bounded Claude Code `v2.1.339` (`$0.4155`, `57s` API, `2` turns, `2`m review, `0`m repair); clean rerun `0.739s`.
- **Verdict:** **Do not promote** candidate on `[0, 5000)`. Both models tie prior on accuracy (`0.962000`, `0` positives); with `57` check positives, AUCs (`0.466025`/`0.473587`) fall inside sampling noise around `0.50`.
- **Non-Claims:** Zero claims about `[24712, 32950)`, `[32950, 41188)`, or prospective impact.
