# Chapter 1 Delegation-versus-Judgment Audit Note (Reader Template)

- **task_1_live_record:** `evidential_mode: LIVE_GENERATION` | `fault_origin: <CLEAN_BASELINE | OBSERVED_LIVE>` | `evidence/my_ch01_session.md`
- **task_1_rerun_record:** `evidential_mode: COMPUTATIONAL_RERUN` | `fault_origin: CLEAN_BASELINE`
- **task_2_audit_record:** `evidential_mode: EVIDENCE_REPLAY` (diagnosis) + `COMPUTATIONAL_RERUN` (repaired verification) | `fault_origin: CONSTRUCTED_FAULT`
- **evaluation_isolation:** `OPEN_DATA_PRACTICE`

## 1. Delegated (Agent Boilerplate Drafted)
- `<List loading, EDA summaries, and Pipeline code drafted by the agent>`

## 2. Verified (Human Checks Run)
- `<Document Plan Mode / edit approval / git diff --no-index inspection / shell approval / cmp + shasum rerun>`

## 3. Rejected / Repaired (Silent Flaws Caught in Task 2)
- **Row conservation (`exercises/ch01/ch01_audit_candidate.py`):** `<Document silent filtering counts and repair>`
- **Split ordering (`exercises/ch01/ch01_audit_candidate.py`):** `<Document shuffle=True defect and ordered repair>`
- **Metric validity (`exercises/ch01/ch01_audit_candidate.py`):** `<Document accuracy mirage vs. DummyClassifier + positive count + ROC AUC>`

## 4. Effort & Decision Verdict
- **Effort:** `<Record LIVE_GENERATION seconds, turns, review minutes, repair minutes, and rerun runtime>`
- **Verdict:** **Do not promote** demographic candidate on `[0, 5000)` (`<tie accuracy, positive predictions, noisy AUC caveat>`).
- **Non-Claims:** Zero claims about `[24712, 32950)`, `[32950, 41188)`, or prospective business impact.
