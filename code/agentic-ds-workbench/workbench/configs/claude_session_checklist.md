# Claude Code Session and Approval Checklist

Launch `claude --permission-mode default` from starter root (Tasks 2-3 absent until Task 1 finishes); keep logic in plain files.

| Session Step | Claude Code Action | Approval Gate & Hygiene Habit | Durable Artifact |
| :--- | :--- | :--- | :--- |
| **1. Launch in repo root** | Run `claude --permission-mode default` from clean starter root | Confirm clean `git status` and check `/permissions` mode before prompting | Clean repository baseline |
| **2. Plan & read scope** | Start in `plan` mode or ask for plan first; repo reads run unprompted | Review plan and scope (`exercises/ch01/ch01_preview_slice.csv`) before writes | Scoped plan referencing exact paths |
| **3. Inspect write diff** | Review proposed script in write prompt before accepting save | On disk, run `git status` + `git diff --no-index /dev/null <new>` | Inspected script before execution |
| **4. Separate run approval** | Approve bounded `.venv/bin/python` execution after inspecting file | Verify path, CPU limits, and exact stdout JSON separation | Verified terminal JSON stdout |
| **5. Hygiene & replay** | Run `/compact`, `/cost`, and `/export` at session close | Hand-redact paths/tokens; add YAML (`permission_mode`, `cwd_commit`, `cost_source`) | `evidence/my_ch01_session.md` |

## Mode Names, Exceptions, and Portability

Official modes (`default`, `acceptEdits`, `plan`, `bypassPermissions`, auto), persistent rule caveats, and CLI portability live in **Appendix A**.
