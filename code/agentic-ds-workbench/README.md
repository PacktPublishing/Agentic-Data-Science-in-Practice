# Companion code: *Agentic Data Science in Practice*

This folder holds the companion code for the book. Every example in Chapters 1 to 10 runs on a laptop CPU with Python 3.12 and [Claude Code](https://docs.claude.com/en/docs/claude-code).

## What is in this folder

```text
code/
  agentic-ds-workbench/   the companion repository (the reader's working folder)
  raw_archives/           the three UCI downloads go here (setup step 3)
  reserved_eval/          held-out evaluation data and score_frozen_candidate.py (setup step 4)
  solutions/ch01 … ch10/  answer keys, kept outside the repository on purpose
```

Keep the three folders side by side. The agent works only inside `agentic-ds-workbench/` and never reads `raw_archives/` or `reserved_eval/`.

## Requirements

- macOS or Linux (on Windows, use WSL)
- `git`
- [`uv`](https://docs.astral.sh/uv/), which also installs Python 3.12
- Claude Code, for the agent sessions. Appendix A of the book covers its setup, the permission modes and how to use other agents.

## Setup

Run every command from inside `agentic-ds-workbench/`.

1. **Make it a git repository** (skip this if you cloned it). Several checks use git worktrees and a clean git state. If this `code/` folder sits inside another git repository, first copy `code/` somewhere outside it.

   ```sh
   git init && git add -A && git commit -m "companion code"
   ```

2. **Install the environment**, with the exact versions pinned in `uv.lock`:

   ```sh
   uv sync --frozen
   ```

3. **Download the data** from the UCI Machine Learning Repository (CC BY 4.0). The script checks each file's SHA-256.
   - Bank Marketing: Chapters 1 to 6
   - Online Retail II: Chapters 7 and 8
   - Iranian Churn: Chapter 10

   ```sh
   .venv/bin/python workbench/data_prep/fetch_uci_archives.py
   ```

4. **Build the development data.** This takes 1 to 2 minutes.

   ```sh
   .venv/bin/python workbench/data_prep/init_local_duckdb.py --isolation-mode PERMISSION_GUARDED_LOCAL
   .venv/bin/python cases/ch02_workbench_smoke/init_ch02_dev_db.py
   ```

   - The first command builds `data/dev/` and the reserved splits in `../reserved_eval/`. It also installs the held-out scorer there, but only if the scorer is missing.
   - The second command builds the Chapter 2 database. To check it against the committed description, run it again with `--verify`.
   - Afterwards, `git status` shows `data/dev/prep_provenance.json` and `data/dev/README.md` as changed, because they record your build. This is expected. Commit them if you want clean manifests later.

5. **Run the tests.** This takes about 6 minutes.

   ```sh
   HOME=/tmp .venv/bin/pytest -q
   ```

   `HOME=/tmp` keeps your personal Claude Code settings out of the tests.

Chapter 1 needs only step 2. Steps 3 and 4 are needed from Chapter 2 on.

## Where each chapter lives

| Chapter | Code and fixtures | Exercises |
| --- | --- | --- |
| 1. First end-to-end experiment | `cases/ch01_mini_experiment/`, `workbench/README.md`, `workbench/configs/` | `exercises/ch01/` |
| 2. Notebooks, SQL and context | `cases/ch02_workbench_smoke/`, `workbench/notebooks/`, `workbench/mcp/`, `workbench/configs/ch02/` | `exercises/ch02/` |
| 3. Domain research, EDA, data contracts | `cases/banking/` (`ch03_*`, `contracts/`, `docs/`, `src/data_contract.py`), `workbench/configs/ch03/` | `exercises/ch03/` |
| 4. Baselines and tracking | `cases/banking/` (`ch04_*`, `src/baselines.py`, `runs/ch04_proxy_logistic/`), `workbench/tracking/`, `workbench/configs/ch04/` | `exercises/ch04/` |
| 5. Parallel experiments and critics | `cases/banking/` (`ch05_*`, `experiments/`, `runs/ch05_parallel/`, `scripts/reproduce_ch05_table.py`), `.claude/agents/`, `workbench/configs/ch05/` | `exercises/ch05/` |
| 6. Reusable skills | `.claude/skills/`, `workbench/configs/ch06/` | `exercises/ch06/` |
| 7. Retail forecasting: temporal EDA | `cases/retail/` (`ch07_*`, `sql/`, `contracts/`, `runs/ch07_v2_seasonal_naive_baseline/`) | `exercises/ch07/` |
| 8. Forecast experiments and recovery | `cases/retail/` (`ch08_*`, `src/lagged_regressor.py`, `runs/ch08_*`), `workbench/configs/ch08/` | `exercises/ch08/` |
| 9. Hardening and the reusable template | `workbench-template/`, `runs/ch09_*`, `workbench/configs/ch09/` | `exercises/ch09/` |
| 10. Capstone: adapting to customer churn | `cases/churn/` (`CLAUDE.md`, `contracts/`, `src/ch10_parallel_candidates.py`, `notebooks/`, `runs/`, `reports/`) | `exercises/ch10/` |

## Working through the chapters

The files at the repository root (`CLAUDE.md`, `.claude/settings.json`, `.mcp.json`, `.claude/skills/`) are the **end-of-book versions**. For Chapters 2 to 7, a small helper (`workbench/configs/chNN/use_chNN_config.py`) swaps in that chapter's versions, and `--undo` swaps them back. Undo the helpers in reverse order: the later chapter first.

Each chapter below lists what to do when you start it, and how to check that your results match the book. A check that "exits 0" means it reran the numbers and they match.

### Chapter 1

Chapter 1 runs in a separate folder, `ch01-starter/`, next to the repository, so the agent cannot see the reference answers. It needs no data download.

1. Create an empty folder called `ch01-starter/` and run `git init` in it.
2. From inside it, run `python3 ../agentic-ds-workbench/workbench/configs/make_ch01_starter.py .`
3. After Task 1, add the Task 2 and 3 files with the same command plus `--post-task1`.

**Check:** `HOME=/tmp .venv/bin/pytest -q cases/ch01_mini_experiment` (in the repository)

### Chapter 2

From here on, work in the repository on a branch of your own.

- **Start:** `.venv/bin/python workbench/configs/ch02/use_ch02_config.py`
- **Check:** `HOME=/tmp .venv/bin/pytest -q cases/ch02_workbench_smoke`
- **Note:** `tests/test_claude_workbench.py` checks the end-of-book setup, so it fails on purpose while the Chapter 2 config is in place.

### Chapter 3

- **Start:** run `.venv/bin/python cases/banking/scripts/check_ch03_contract.py` (it prints PASS), then `.venv/bin/python workbench/configs/ch03/use_ch03_config.py`. The helper swaps in the Chapter 3 root files and `cases/banking/CLAUDE.md`.
- **Check:** `HOME=/tmp .venv/bin/pytest -q cases/banking/tests/test_ch03_data_contract.py cases/banking/tests/test_ch03_config_and_hook.py`

### Chapter 4

- **Start:** `.venv/bin/python workbench/configs/ch04/use_ch04_config.py`
- **Check:** `HOME=/tmp .venv/bin/pytest -q cases/banking/tests`

### Chapter 5

- **Start:** `.venv/bin/python workbench/configs/ch05/use_ch05_config.py`. This allows subagents, adds the `audit_runner` MCP server and sets `worktree.baseRef: "head"`.
- **Before dispatching runners:** commit your branch, because their worktrees start from your last commit. Each worktree runs `uv sync --frozen` itself.
- **Check:** `.venv/bin/python cases/banking/scripts/reproduce_ch05_table.py` reruns every row of Table 5.1, including H1 to H3 from their branch patches, and exits 0.

### Chapter 6

- **Start:** undo the earlier helpers (`use_ch05_config.py --undo`, then the Chapter 4, 3 and 2 helpers with `--undo`), then run `.venv/bin/python workbench/configs/ch06/use_ch06_config.py`. That gives the end-of-book settings without the Chapter 9 rule `Bash(*duckdb*)`, which would block the skill helpers.
- **Check:** `HOME=/tmp .venv/bin/pytest -q tests/test_claude_workbench.py tests/test_ch06_config_and_route.py` and `.venv/bin/python workbench/configs/ch06/reproduce_ch06_numbers.py` (exits 0).

### Chapter 7

- **Start:** keep the Chapter 6 settings and run `.venv/bin/python workbench/configs/ch07/use_ch07_config.py`. This swaps in the Chapter 7 `cases/retail/CLAUDE.md` (Listing 7.2).
- **Check:** `HOME=/tmp .venv/bin/pytest -q cases/retail/tests/test_temporal_integrity.py tests/test_claude_workbench.py tests/test_jupytext_and_rerun.py tests/test_ch07_config_and_route.py` and `.venv/bin/python workbench/configs/ch07/reproduce_ch07_numbers.py` (exits 0).
- **Note:** give `run_retail_audit_bundle.py` your own `--run-id`. Reusing `ch07_v2_seasonal_naive_baseline` overwrites the reference reports.

### Chapter 8

- **Start:** keep the Chapter 6 settings and run `use_ch07_config.py --undo`. This puts back the shipped Chapter 8 `cases/retail/CLAUDE.md`. Chapter 8 has no helper of its own.
- **Check:** `HOME=/tmp .venv/bin/pytest -q cases/retail/tests/test_temporal_integrity.py cases/retail/tests/test_ch08_experiments_and_diagnostics.py tests/test_claude_workbench.py tests/test_ch08_route.py` and `.venv/bin/python workbench/configs/ch08/reproduce_ch08_numbers.py` (exits 0).
- **Notes:**
  - Give `lagged_regressor.py` your own `--run-id`. The default, `ch08_ridge_alpha10`, is a reference run.
  - On a Ridge run, `run_retail_audit_bundle.py --run-id <your id>` keeps the manifest written by `lagged_regressor.py --write-manifest`. On a folder that has a checkpoint but no Ridge manifest, it stops with exit 2 and overwrites nothing.

### Chapter 9

- **Start:** run `use_ch06_config.py --undo`. This restores the end-of-book settings, including the deny rule `Bash(*duckdb*)`. Restart Claude Code and approve the `duckdb_guarded` and `audit_runner` MCP servers. Claude now reaches DuckDB only through them.
- **Check:** `HOME=/tmp .venv/bin/pytest -q tests/test_ch09_template_and_guards.py tests/test_claude_workbench.py tests/test_ch09_route.py` and `.venv/bin/python workbench/configs/ch09/reproduce_ch09_numbers.py` (exits 0).
- **Notes:**
  - Commit before any `verify_clean_rerun.py --require-clean-git` run.
  - Run commands that contain `duckdb` (the guard test, for example) in your own terminal, because the deny rule blocks them for Claude.
  - A live `duckdb_guarded` session appends to `runs/mcp_audit.jsonl`. Commit that file, or restore it with `git checkout`, before a clean-git rerun.

### Chapter 10

- **Start:** keep the Chapter 9 state. Chapter 10 has no helper of its own.
- **Check:** `HOME=/tmp .venv/bin/pytest -q cases/churn/tests/test_churn_gates.py tests/test_claude_workbench.py tests/test_ch10_route.py` and `.venv/bin/python workbench/configs/ch10/reproduce_ch10_numbers.py` (exits 0).
- **Notes:**
  - Write your own runs to `outputs/ch10/`, which Git ignores, so the reference files in `cases/churn/runs/` stay untouched.
  - Run Listing 10.4 in your own terminal, because its commands name `data/dev/dev.duckdb`:

    ```bash
    O=outputs/ch10
    .venv/bin/python cases/churn/src/ch10_parallel_candidates.py --branch cand_c_hgb --manifest-only --out $O/cand_c_hgb/manifest.json
    # fit scope and Skills #1-#3 with --out $O/..., then:
    HOME=/tmp .venv/bin/pytest -q cases/churn/tests/test_churn_gates.py
    # ask validation_critic to audit $O/cand_c_hgb/manifest.json and save its report as $O/critic_report.md
    .venv/bin/python cases/churn/src/ch10_parallel_candidates.py --finalize-manifest $O/cand_c_hgb/manifest.json \
      --pytest-rc 0 --passed-count 8 --failed-count 0 --critic-verdict PASS --critic-report $O/critic_report.md
    ```

  - Always pass `--critic-report`, because the default is the author's report. Skill #4 hashes the report again, so an edited or missing report blocks the handoff.
  - The answers to Exercise 10.2 are in `cases/churn/runs/fault_ex02_*.json` and `cases/churn/reports/critic_audit_report.md`. Open them only after your own audit.

## Reference results

Files under `cases/*/runs/`, `cases/*/reports/` and `runs/` are the results quoted in the book. Compare yours with `git diff`, and restore an original with `git checkout -- <file>`.

New runs get their own folders, but these commands rewrite reference files in place:

| Command | What it rewrites |
| --- | --- |
| Data prep (setup step 4) | `data/dev/prep_provenance.json`. After this, manifests record `git_dirty: true` until you commit it. |
| `run_ch04_baselines.py` | `cases/banking/runs/ch04_proxy_logistic/latest.json` |
| `run_ch05_parallel.py` | The top-level manifests in `cases/banking/runs/ch05_parallel/`. Its summary goes to an untracked `rerun_summary.csv`, never over the book's `reports/ch05_parallel_summary.csv`. |
| Chapter 8 interrupt drill | Adds to `cases/retail/runs/recovery_log.md` |
| The author's Chapter 10 gate chain | The reports in `cases/churn/runs/`. The book's Listing 10.4 writes to `outputs/ch10/` instead. |
| Running a notebook | Its `.ipynb` file |

## What will differ from the author's results

- **Database hashes.** DuckDB files are not byte-identical across builds. So `validate_manifest_and_hashes.py --db data/dev/dev.duckdb` reports a mismatch against the shipped manifests until you create them again locally.
- **Commit IDs.** Reference manifests record the author's commits (for example `2753a5e`). That history was squashed, so those commits are not in this repository. Your own manifests record your commits.
- **Paths.** Absolute paths in reference manifests were replaced with `/path/to/companion-code`.

## Answer keys

The answer keys are in `solutions/chNN/`, next to the repository rather than inside it, so the agent cannot read them. Open one only after you have written your own answers.
