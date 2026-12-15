# Chapter 1 Bounded Mini-Experiment Prompt (Claude Code)

Paste the exact block below into **Claude Code** launched in manual `default` mode (`claude --permission-mode default`) from your clean `ch01-starter/` root.

```text
Work strictly inside this repository. Do not read parent or external directories.
Input: exercises/ch01/ch01_preview_slice.csv (5,000 ordered rows inside [0, 24712)).
Write cases/ch01_mini_experiment/run_mini_experiment.py (random_state=42, threadpool_limits(limits=1)):
1. Assert len(df)==5000, source_row == 0..4999 exact sequence, y in {"no","yes"}, 0 drops.
2. Print rapid EDA to stderr: shape, dtypes, null counts, literal "unknown" counts per categorical
   column, and y == "yes" rates overall and per split.
3. Split strictly in file order (early_train = df.iloc[:3500], early_check = df.iloc[3500:])
   and assert early_train["source_row"].max() < early_check["source_row"].min() and both classes in check.
4. Evaluate accuracy, positive_predictions_count, and roc_auc on early_check for:
   - DummyClassifier(strategy="prior")
   - StandardScaler + LogisticRegression(max_iter=1000, random_state=42) on ["age"]
   - One candidate adding OneHotEncoder(handle_unknown="ignore") on
     ["job", "marital", "education", "default", "housing", "loan"]
5. Print deterministic sorted JSON to stdout (no timestamps or policy labels).
No tree ensembles or sweeps. Show plan and proposed diff, pause for write approval, then wait before running.
```

## Local Live-Capture Checklist (`LIVE_GENERATION`)

1. Launch `claude --permission-mode default` from a clean `git status` starter (Task 2/3 fixtures still absent; see Appendix A).
2. Inspect the proposed script in Claude Code's write approval prompt before saving `cases/ch01_mini_experiment/run_mini_experiment.py`.
3. After saving, inspect the untracked file on disk (`git status` + `git diff --no-index /dev/null cases/ch01_mini_experiment/run_mini_experiment.py`) before approving shell execution.
4. Run `/cost` (note Pro token-equivalent estimate), run `/export`, hand-redact tokens/usernames/paths, add YAML frontmatter (`permission_mode`, `cwd_commit`, `cost_source`), and save to `evidence/my_ch01_session.md`.
5. Run `.venv/bin/python cases/ch01_mini_experiment/run_mini_experiment.py` twice directly outside Claude Code (`cmp /tmp/run1.json /tmp/run2.json && shasum -a 256 /tmp/run1.json`) as a separate `COMPUTATIONAL_RERUN` entry, then add `post_task1_exercise_fixtures` for Tasks 2 and 3 with `make_ch01_starter.py . --post-task1`.
