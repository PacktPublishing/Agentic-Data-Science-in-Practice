# Agentic Data Science Workbench

Laptop-CPU workspace for **Claude Code** workflows with human approval discipline.

## Chapter 1 Core Rules
- **Git Hygiene:** Run agents inside this versioned repo; review proposed writes before saving and `git status` / `git diff --no-index` before running.
- **Approval Modes:** Launch `claude --permission-mode default` (or `plan` first); note README prose is guidance, not an OS sandbox.
- **Evidential Modes:** Tag every activity `LIVE_GENERATION`, `COMPUTATIONAL_RERUN`, or `EVIDENCE_REPLAY`.
- **Fault Origin:** Tag staged teaching bugs `CONSTRUCTED_FAULT`; tag wild catches `OBSERVED_LIVE`.
- **Evaluation Isolation:** Chapter 1 runs declare `OPEN_DATA_PRACTICE` (`PERMISSION_GUARDED_LOCAL` and `EXTERNAL_RESERVED` arrive later).
- **Partition Lock:** Chapter 1 reads only `exercises/ch01/ch01_preview_slice.csv` (`source_row == 0..4999` inside `[0, 24712)`).

## Directory Hygiene (Chapter 1 Active Starter)

Build this starter with `workbench/configs/make_ch01_starter.py` from your companion clone, and add the Task 2-3 assessment fixtures (`--post-task1`) only after completing Task 1:

- `pyproject.toml` + `uv.lock` - version-bounded spec and exact frozen lockfile (`uv sync --frozen`).
- `workbench/README.md` - workspace conventions, evidential-mode taxonomy, and isolation disclosure.
- `workbench/configs/claude_session_checklist.md` - permission mode checks, new-file inspection, and session hygiene.
- `cases/ch01_mini_experiment/` - bounded brief and blank `.template.md` log skeletons (you generate `run_mini_experiment.py`).
- `evidence/` - empty placeholder (`evidence/.gitkeep`); store manually redacted `my_ch01_session.md` here.
- `exercises/` - read-only `ch01_preview_slice.csv` + guided `ch01_constructed_fault/` (`ch01_audit_candidate.py` and `ch01_inconclusive_brief.md` arrive post-Task 1).

## Three Evidential Modes

| Evidential Mode | What Executes | What It Proves | What It Does NOT Prove |
| :--- | :--- | :--- | :--- |
| `LIVE_GENERATION` | Interactive Claude Code session under `default` / `plan` approvals | Workflow feasibility; observed review and repair effort | Identical generated code on future prompts |
| `COMPUTATIONAL_RERUN` | Saved deterministic Python scripts on fixed data (pinned seed, single-threaded) | Exact numerical reproducibility from committed code | How the agent originally arrived at the design |
| `EVIDENCE_REPLAY` | Read-only inspection of archived transcripts, diffs, logs, and audits | Auditability, provenance, and honest effort accounting | Fresh-environment executability or current runtime |

## Environment and CLI Setup

Virtual environment setup (`uv sync --frozen`), `claude --permission-mode default` switches, `/cost` notes, and CLI portability live in **Appendix A** (`appendix_a_claude_setup_and_portability.md`).
