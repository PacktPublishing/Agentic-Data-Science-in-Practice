# Chapter 1 Mini-Experiment Log (Reader Template)

## Run CH01-LIVE (Interactive Claude Code Session)
- **evidential_mode:** `LIVE_GENERATION` | **cli_tool:** `claude-code` (`<model>`, `<version>`)
- **evaluation_isolation:** `OPEN_DATA_PRACTICE` | **fault_origin:** `<CLEAN_BASELINE | OBSERVED_LIVE>`
- **partition_range:** `[0, 5000)` subset of `[0, 24712)` (`exercises/ch01/ch01_preview_slice.csv`)
- **evidence:** `evidence/my_ch01_session.md`
- **effort:** `wall_clock_seconds: <elapsed_s>` | `agent_turns: <human_prompts>` | `human_review_minutes: <mins>` | `human_repair_minutes: <mins>`
- **result:** `<Summarize observed behavior, approvals, and metrics>`

## Run CH01-01 (Verified Direct Terminal Rerun)
- **evidential_mode:** `COMPUTATIONAL_RERUN` | **cli_tool:** `none (direct terminal rerun)`
- **evaluation_isolation:** `OPEN_DATA_PRACTICE` | **fault_origin:** `CLEAN_BASELINE`
- **command:** `.venv/bin/python cases/ch01_mini_experiment/run_mini_experiment.py`
- **rerun_verification:** `cmp /tmp/run1.json /tmp/run2.json` passed; `shasum -a 256`: `<digest>`
- **effort:** `wall_clock_seconds: <elapsed_s>` | `agent_turns: 0` | `human_review_minutes: n/a (logged in CH01-LIVE)`
