# agentic-ds-workbench

Companion code for *Agentic Data Science in Practice*. The examples run on a laptop CPU with Python 3.12 and [Claude Code](https://docs.claude.com/en/docs/claude-code).

This version of the repository contains **Chapter 1** only. The material for later chapters will be added later.

## What you need

- macOS or Linux (on Windows, use WSL)
- `git`
- [`uv`](https://docs.astral.sh/uv/), which also installs Python 3.12
- Claude Code, to run the agent sessions. Setup, permission modes and portability to other agents are covered in Appendix A.

## Setup

Install the environment. It uses the exact versions pinned in `uv.lock`:

```sh
uv sync --frozen
```

Chapter 1 needs no data download.

## Chapter 1: first end-to-end experiment

### What is where

| Path | What it is |
| --- | --- |
| `cases/ch01_mini_experiment/` | The task prompt, blank log templates, the author's reference script, results and filled logs, and the tests |
| `exercises/ch01/` | The 5,000-row preview slice, the guided faulty script (Worked Example 1.2), the Task 2 audit candidate and the Task 3 brief |
| `workbench/README.md` | Workspace conventions for the Chapter 1 starter |
| `workbench/configs/claude_session_checklist.md` | The checklist for each Claude Code session |
| `workbench/configs/ch01_starter_manifest.json` | Which files go into the starter, and when |
| `workbench/configs/make_ch01_starter.py` | The helper that builds the starter from that manifest |

### Work in a separate starter folder

You do Chapter 1 in a small folder called `ch01-starter/`, next to this repository. That way the agent cannot see the reference answers.

1. Create the folder and make it a git repository:

   ```sh
   mkdir ch01-starter && cd ch01-starter && git init
   ```

2. Copy in the starter files:

   ```sh
   python3 ../agentic-ds-workbench/workbench/configs/make_ch01_starter.py .
   ```

3. Install the environment, commit the clean starting point, and then start Claude Code:

   ```sh
   uv sync --frozen
   git add -A && git commit -m "ch01 starter"
   claude --permission-mode default
   ```

4. After you finish Task 1, add the files for Tasks 2 and 3:

   ```sh
   python3 ../agentic-ds-workbench/workbench/configs/make_ch01_starter.py . --post-task1
   ```

The helper refuses to write into a folder that isn't empty, and it never copies the author's reference files.

### Check the reference results

From this repository, not from the starter:

```sh
HOME=/tmp .venv/bin/pytest -q cases/ch01_mini_experiment
```

All 8 tests should pass. `HOME=/tmp` keeps your personal Claude Code settings out of the test run.

## Good to know

- **Reference results.** `cases/ch01_mini_experiment/results.json`, `results_supplementary.json`, `experiment_log.md` and `delegation_audit.md` are the author's results quoted in the book. Keep your own work in `ch01-starter/`, where the logs start from the blank templates.
- **Answer keys** for the exercises are distributed separately from this repository.
