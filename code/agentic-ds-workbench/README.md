# agentic-ds-workbench

Companion code for *Agentic Data Science in Practice*. Every example in Chapters 1 to 10 runs from this repository on a laptop CPU with Python 3.12 and [Claude Code](https://docs.claude.com/en/docs/claude-code).

## Folder layout

Keep this repository next to two sibling folders. The agent works inside the repository and never reads the sibling folders.

```text
companion/
  agentic-ds-workbench/   this repository
  raw_archives/           the three UCI downloads (step 2 below)
  reserved_eval/          held-out evaluation data and score_frozen_candidate.py, both created by step 3
```

## Setup

1. Install the environment (Python 3.12, exact pins from `uv.lock`):

   ```sh
   uv sync --frozen
   ```

2. Download the data (Bank Marketing for Ch. 1 to 6, Online Retail II for Ch. 7 to 8, Iranian Churn for Ch. 10; UCI Machine Learning Repository, CC BY 4.0). The script checks each archive's SHA-256:

   ```sh
   .venv/bin/python workbench/data_prep/fetch_uci_archives.py
   ```

3. Build the development data in `data/dev/` and the reserved splits in `../reserved_eval/` (about 1 to 2 minutes, mostly reading the Online Retail spreadsheet):

   ```sh
   .venv/bin/python workbench/data_prep/init_local_duckdb.py --isolation-mode PERMISSION_GUARDED_LOCAL
   .venv/bin/python cases/ch02_workbench_smoke/init_ch02_dev_db.py
   ```

   The first command also copies the held-out scorer `score_frozen_candidate.py` from `workbench/data_prep/reserved_eval_template/` into `../reserved_eval/`. It only does this when the file is missing, so a copy you have already edited there is kept.

   Step 3 rewrites `data/dev/prep_provenance.json` and `data/dev/README.md` with your build time and file hashes, so `git status` shows them as changed. That is expected. The second command also writes `data/dev/ch02_dev_provenance.json`, which describes `ch02_dev.duckdb` by table contents and should come out identical to the committed copy; `.venv/bin/python cases/ch02_workbench_smoke/init_ch02_dev_db.py --verify` checks it.

4. Check everything works (about 6 minutes):

   ```sh
   HOME=/tmp .venv/bin/pytest -q
   ```

Claude Code setup, permission modes and portability to other agents are covered in Appendix A.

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

Chapter 1 runs in a separate minimal workspace, `ch01-starter/`, next to this clone, so the agent cannot see the reference answers. From inside an empty, git-initialized `ch01-starter/`, run `python3 ../agentic-ds-workbench/workbench/configs/make_ch01_starter.py .`, and add `--post-task1` after finishing Task 1. Chapter 1 needs no data download. From Chapter 2 on, work in this clone on a branch of your own. The files at the repository root (`CLAUDE.md`, `.claude/settings.json`, `.mcp.json`, `.claude/skills/`) are the end-of-book versions; at the start of Chapter 2, run `.venv/bin/python workbench/configs/ch02/use_ch02_config.py` on your branch to swap in the Chapter 2 versions (`--undo` swaps back). On that branch, run the Chapter 2 tests with `HOME=/tmp .venv/bin/pytest -q cases/ch02_workbench_smoke`; `tests/test_claude_workbench.py` checks the end-of-book setup and fails there by design. At the start of Chapter 3, on the same branch, run `.venv/bin/python cases/banking/scripts/check_ch03_contract.py` (it should print PASS) and then `.venv/bin/python workbench/configs/ch03/use_ch03_config.py`, which swaps in the Chapter 3 root files and `cases/banking/CLAUDE.md` (`--undo` swaps back; undo Chapter 3 before Chapter 2). Run the Chapter 3 tests with `HOME=/tmp .venv/bin/pytest -q cases/banking/tests/test_ch03_data_contract.py cases/banking/tests/test_ch03_config_and_hook.py`. At the start of Chapter 4, on the same branch, run `.venv/bin/python workbench/configs/ch04/use_ch04_config.py`, which swaps in the Chapter 4 `.claude/settings.json` and `cases/banking/CLAUDE.md` (`--undo` swaps back; undo Chapter 4 before Chapter 3), then `HOME=/tmp .venv/bin/pytest -q cases/banking/tests`. At the start of Chapter 5, run `.venv/bin/python workbench/configs/ch05/use_ch05_config.py`, which swaps in the Chapter 5 `.claude/settings.json` (subagents allowed, `worktree.baseRef: "head"`), `.mcp.json` (adds `audit_runner`) and `cases/banking/CLAUDE.md` (`--undo` swaps back; undo Chapter 5 before Chapter 4). Commit your branch before dispatching runners, because their worktrees start from your last commit; each worktree runs `uv sync --frozen` because it has no `.venv`. `.venv/bin/python cases/banking/scripts/reproduce_ch05_table.py` reruns every Table 5.1 row, including H1-H3 from their branch patches, and exits 0 when all match. At the start of Chapter 6, undo the Chapter 5, 4, 3 and 2 helpers in that order (`use_ch05_config.py --undo`, then `ch04`, `ch03`, `ch02`), which puts the end-of-book root files back and removes the Chapter 2 starter skill, then run `.venv/bin/python workbench/configs/ch06/use_ch06_config.py`. It swaps in the Chapter 6 `.claude/settings.json`: the end-of-book file without the Chapter 9 deny rule `Bash(*duckdb*)`, which would block every skill helper that opens a DuckDB file (`--undo` swaps back). `HOME=/tmp .venv/bin/pytest -q tests/test_claude_workbench.py tests/test_ch06_config_and_route.py` should pass, and `.venv/bin/python workbench/configs/ch06/reproduce_ch06_numbers.py` reruns the Chapter 6 helper checks and exits 0 when they match the book. At the start of Chapter 7, keep the Chapter 6 settings (the Chapter 7 helpers also open DuckDB files) and run `.venv/bin/python workbench/configs/ch07/use_ch07_config.py`, which swaps in the Chapter 7 `cases/retail/CLAUDE.md` printed as Listing 7.2 (the clone ships the Chapter 8 version; `--undo` swaps back, and undo Chapter 7 before Chapter 6). Then `HOME=/tmp .venv/bin/pytest -q cases/retail/tests/test_temporal_integrity.py tests/test_claude_workbench.py tests/test_jupytext_and_rerun.py tests/test_ch07_config_and_route.py` should pass, and `.venv/bin/python workbench/configs/ch07/reproduce_ch07_numbers.py` reruns the Chapter 7 numbers and exits 0 when they match the book. Give `run_retail_audit_bundle.py` your own `--run-id`: reusing `ch07_v2_seasonal_naive_baseline` overwrites the reference reports. At the start of Chapter 8, keep the Chapter 6 settings and run `.venv/bin/python workbench/configs/ch07/use_ch07_config.py --undo`, which puts back the shipped Chapter 8 `cases/retail/CLAUDE.md` (the clone already ships every other Chapter 8 file, so there is no Chapter 8 config helper). Then `HOME=/tmp .venv/bin/pytest -q cases/retail/tests/test_temporal_integrity.py cases/retail/tests/test_ch08_experiments_and_diagnostics.py tests/test_claude_workbench.py tests/test_ch08_route.py` should pass, and `.venv/bin/python workbench/configs/ch08/reproduce_ch08_numbers.py` reruns the Chapter 8 tables, the recovery drill and the Task 2 checks in a temporary folder and exits 0 when they match the book. Give `lagged_regressor.py` your own `--run-id` (the default, `ch08_ridge_alpha10`, is a reference run). On a Ridge run, `run_retail_audit_bundle.py --run-id <your id>` keeps the manifest written by `lagged_regressor.py --write-manifest` and binds the run's `fit_scope_report.json`; on a folder with a checkpoint but no Ridge manifest it stops with exit 2 and overwrites nothing. At the start of Chapter 9, run `.venv/bin/python workbench/configs/ch06/use_ch06_config.py --undo`, which puts back the end-of-book `.claude/settings.json` with the Chapter 9 deny `Bash(*duckdb*)`. There is no Chapter 9 config helper: in this chapter Claude reaches DuckDB only through the `duckdb_guarded` and `audit_runner` MCP servers that `.mcp.json` already registers, so restart Claude Code and approve them. Then `HOME=/tmp .venv/bin/pytest -q tests/test_ch09_template_and_guards.py tests/test_claude_workbench.py tests/test_ch09_route.py` should pass, and `.venv/bin/python workbench/configs/ch09/reproduce_ch09_numbers.py` reruns the guard probes, the Listing 9.4 parity rerun, the Worked Example 9.2 reruns, the Task 2 checks and a standalone copy of `workbench-template/` in temporary folders and exits 0 when they match the book. Commit before any `verify_clean_rerun.py --require-clean-git` run. Run commands whose text contains `duckdb` (the guard test, for example) in your own terminal, because the deny blocks them for Claude. A live `duckdb_guarded` session appends to `runs/mcp_audit.jsonl`; commit it (or `git checkout -- runs/mcp_audit.jsonl`) before a clean-git rerun. At the start of Chapter 10, keep the Chapter 9 state (end-of-book settings with the deny; there is no Chapter 10 config helper). `HOME=/tmp .venv/bin/pytest -q cases/churn/tests/test_churn_gates.py tests/test_claude_workbench.py tests/test_ch10_route.py` should pass, and `.venv/bin/python workbench/configs/ch10/reproduce_ch10_numbers.py` reruns the Chapter 10 counts, Listing 10.2, Table 10.3, the uncertainty audit, the Listing 10.4 receipt route in a throwaway copy of the repository, and the Exercise 10.2 checks, and exits 0 when they match the book. Claude reaches DuckDB in Chapter 10 through `duckdb_guarded` and the `audit_runner` gates `pytest_churn` and `validate_ch10_handoff`; run Listing 10.4, whose commands name `data/dev/dev.duckdb`, in your own terminal. Write your own runs to `outputs/ch10/` (Git-ignored) so the reference files in `cases/churn/runs/` stay untouched. Exercise 10.2's answers are in `cases/churn/runs/fault_ex02_*.json` and `cases/churn/reports/critic_audit_report.md`; open them only after your own audit.

Files under `cases/*/runs/`, `cases/*/reports/` and `runs/` are the reference results quoted in the book. New runs get their own folders, but a few commands rewrite reference files in place: the data-prep script rewrites `data/dev/prep_provenance.json` with your build's hashes and timestamps (so `git status` shows it as modified straight after setup, and manifests you emit afterwards record `git_dirty: true`; commit it on a local branch if you want clean manifests), `run_ch04_baselines.py` updates `cases/banking/runs/ch04_proxy_logistic/latest.json`, `run_ch05_parallel.py` rewrites the top-level manifests in `cases/banking/runs/ch05_parallel/` (its summary goes to the untracked `rerun_summary.csv` beside them, never over the book's `reports/ch05_parallel_summary.csv`), the Ch. 8 interrupt drill appends to `cases/retail/runs/recovery_log.md`, the author's Ch. 10 gate chain (with `cases/churn/runs/` paths) rewrites the reports there (the book's Listing 10.4 writes to `outputs/ch10/` instead), and executing a notebook updates its `.ipynb`. Use `git diff` to compare your numbers with the book's and `git checkout -- <file>` to restore the reference copy.

Reference manifests record the SHA-256 of the author's `data/dev/dev.duckdb`. DuckDB files are not byte-identical across builds, so `validate_manifest_and_hashes.py --db data/dev/dev.duckdb` reports an input DB mismatch against your own database until you re-emit the manifest locally. For the Ch. 10 handoff, build your own receipt-bound manifest in `outputs/ch10/` (Listing 10.4 in the book, run in your own terminal):

```bash
O=outputs/ch10
.venv/bin/python cases/churn/src/ch10_parallel_candidates.py --branch cand_c_hgb --manifest-only --out $O/cand_c_hgb/manifest.json
# fit scope and Skills #1-#3 with --out $O/..., then:
HOME=/tmp .venv/bin/pytest -q cases/churn/tests/test_churn_gates.py
# ask validation_critic to audit $O/cand_c_hgb/manifest.json and save its report as $O/critic_report.md
.venv/bin/python cases/churn/src/ch10_parallel_candidates.py --finalize-manifest $O/cand_c_hgb/manifest.json \
  --pytest-rc 0 --passed-count 8 --failed-count 0 --critic-verdict PASS --critic-report $O/critic_report.md
```

Always pass `--critic-report`: the default is the author's report. Skill #4 re-hashes the bound report, so an edited or missing receipt blocks the handoff.

Reference manifests also record the commit they were produced at (`git_commit_sha`, for example `2753a5e`). Those commits come from the author's working history, which was squashed into the single commit of this repository, so you will not find them in your clone. Manifests you emit record your own commit.

Absolute paths recorded in reference manifests (`execution_root` and similar) have been replaced with `/path/to/companion-code`.

Answer keys for the exercises are distributed separately from this repository.
