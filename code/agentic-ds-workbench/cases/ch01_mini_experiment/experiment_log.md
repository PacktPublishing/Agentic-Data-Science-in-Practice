# Chapter 1 Mini-Experiment Log

## Run CH01-LIVE (Bounded Claude Code Session)
- **evidential_mode:** `LIVE_GENERATION` | **cli_tool:** `claude-code` (`Claude Opus 5.5`, `v2.1.339`)
- **evaluation_isolation:** `OPEN_DATA_PRACTICE` | **fault_origin:** `CLEAN_BASELINE`
- **partition_range:** `[0, 5000)` subset of `[0, 24712)` (`exercises/ch01/ch01_preview_slice.csv`)
- **evidence:** `evidence/ch01_claude_session.md` (`cost: $0.4155`)
- **effort:** `api_seconds: 57` (`54s` spinner; `630s` session wall incl. pause) | `agent_turns: 2` | `human_review_minutes: 2` | `human_repair_minutes: 0`
- **result:** Agent paused on prompt diff before writing 137-line script (`run_mini_experiment.py`).

## Run CH01-01 (Verified Direct Terminal Rerun)
- **evidential_mode:** `COMPUTATIONAL_RERUN` | **cli_tool:** `none (direct terminal rerun)`
- **evaluation_isolation:** `OPEN_DATA_PRACTICE` | **fault_origin:** `CLEAN_BASELINE`
- **command:** `.venv/bin/python cases/ch01_mini_experiment/run_mini_experiment.py` (`results.json`)
- **rerun_verification:** Two runs matched via `cmp` (`0.739s` / `0.768s`); `shasum -a 256`: `0e3f1519...`
- **effort:** `wall_clock_seconds: 0.739` | `agent_turns: 0` | `human_review_minutes: n/a (logged in CH01-LIVE)`

| Model (Ordered 3,500 / 1,500 Split) | Accuracy | Positive Predictions | ROC AUC |
| :--- | ---: | ---: | ---: |
| `dummy_prior` (`DummyClassifier`) | `0.962000` | `0` | `0.500000` |
| `logreg_age` (`age`) | `0.962000` | `0` | `0.466025` |
| `logreg_age_onehot` (`age` + 6 categoricals) | `0.962000` | `0` | `0.473587` |
