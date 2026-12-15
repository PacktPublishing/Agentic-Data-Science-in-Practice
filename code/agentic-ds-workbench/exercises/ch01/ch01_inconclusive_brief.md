# Chapter 1 Exercise 3 Fixture: Inconclusive Candidate Brief

- **evidential_mode:** `EVIDENCE_REPLAY`
- **fixture_status:** Hypothetical Task 3 triage fixture (not a live CLI benchmark)
- **evaluation_isolation:** `OPEN_DATA_PRACTICE`
- **input_reference:** `exercises/ch01/ch01_preview_slice.csv` (`[0, 5000)` subset of `[0, 24712)`)

## Captured Candidate Summary (For Reader Audit)

A teammate pasted the following summary from a quick interactive agent run and asked whether to promote `Candidate B` over `Baseline A` before the afternoon standup:

- **Agent turnaround:** unreported (described by teammate only as "fast single-turn draft; exited with code 0")
- **Data preprocessing:** "Standard cleaning applied to preview slice" (exact row count before and after filtering not reported)
- **Validation split:** "70/30 holdout split on preview slice" (no index bounds, no `shuffle` parameter, and no `source_row` ordering check reported)
- **Baseline A (`LogisticRegression`, numeric `age`):** Headline accuracy `0.9627` (`96.27%`)
- **Candidate B (`LogisticRegression`, `age` + binned age buckets + categorical encodings):** Headline accuracy `0.9633` (`96.33%`, `+0.0006` / `+0.06` percentage points)
- **Missing context:** No `DummyClassifier(strategy="prior")` majority-rate reference, no `positive_predictions_count`, no ranking metric (`roc_auc`), and no `git diff` attached.

## Your Task 3 Decision Prompt

1. Issue one verdict: **Promote**, **Discard**, or **Hold as Inconclusive**.
2. Write one concise paragraph justifying your verdict using the **Analytical Audit Gate** and the **Four-Way Automation Trade-Off** lens preview (explaining why fast agent turnaround never lowers evidentiary standards).
3. Name the exact **two** concrete evidence checks required before re-evaluating `Candidate B`.
