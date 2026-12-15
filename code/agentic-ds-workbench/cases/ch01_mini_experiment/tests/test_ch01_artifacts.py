"""Verification suite for Chapter 1 companion-repo artifacts."""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CLEAN_SCRIPT = ROOT / "cases" / "ch01_mini_experiment" / "run_mini_experiment.py"
RESULTS_JSON = ROOT / "cases" / "ch01_mini_experiment" / "results.json"
SUPP_SCRIPT = ROOT / "cases" / "ch01_mini_experiment" / "ch01_supplementary_checks.py"
SUPP_JSON = ROOT / "cases" / "ch01_mini_experiment" / "results_supplementary.json"
FAULTY_SCRIPT = ROOT / "exercises" / "ch01" / "ch01_constructed_fault" / "run_mini_experiment_faulty.py"
AUDIT_CANDIDATE_SCRIPT = ROOT / "exercises" / "ch01" / "ch01_audit_candidate.py"
SLICE_CSV = ROOT / "exercises" / "ch01" / "ch01_preview_slice.csv"
MANIFEST_PATH = ROOT / "workbench" / "configs" / "ch01_starter_manifest.json"
STARTER_HELPER = ROOT / "workbench" / "configs" / "make_ch01_starter.py"
EVIDENCE_BOUNDED = ROOT / "evidence" / "ch01_claude_session.md"
EVIDENCE_OPEN = ROOT / "evidence" / "ch01_open_ended_session.md"
EVIDENCE_V2136 = ROOT / "evidence" / "ch01_claude_session_v2136.md"

CH01_READER_FILES = [
    ROOT / "workbench" / "README.md",
    ROOT / "workbench" / "configs" / "claude_session_checklist.md",
    ROOT / "cases" / "ch01_mini_experiment" / "ch01_prompt.md",
    ROOT / "cases" / "ch01_mini_experiment" / "experiment_log.template.md",
    ROOT / "cases" / "ch01_mini_experiment" / "delegation_audit.template.md",
    CLEAN_SCRIPT,
    FAULTY_SCRIPT,
    AUDIT_CANDIDATE_SCRIPT,
    ROOT / "cases" / "ch01_mini_experiment" / "experiment_log.md",
    ROOT / "cases" / "ch01_mini_experiment" / "delegation_audit.md",
    ROOT / "exercises" / "ch01" / "ch01_inconclusive_brief.md",
    STARTER_HELPER,
]

FORBIDDEN_FORWARD_TOKENS = [
    "duration",
    "pdays",
    "log loss",
    "log_loss",
    "marimo",
    "mlflow",
    "pytest",
]


def _run_clean_on_csv(csv_path: Path) -> subprocess.CompletedProcess[str]:
    code = (
        "import importlib.util, json, pathlib; "
        f"spec = importlib.util.spec_from_file_location('ch01_mod', {str(CLEAN_SCRIPT)!r}); "
        "mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); "
        f"mod.SLICE_CSV = pathlib.Path({str(csv_path)!r}); "
        "print(json.dumps(mod.run(), indent=2, sort_keys=True))"
    )
    return subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)


def test_clean_mini_experiment_metrics_and_provenance() -> None:
    proc = subprocess.run(
        [sys.executable, str(CLEAN_SCRIPT)],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        check=True,
    )
    out = json.loads(proc.stdout)
    assert "evidential_mode" not in out
    assert "fault_origin" not in out
    assert out["n_dropped"] == 0
    assert out["n_rows"] == 5000

    archived_text = RESULTS_JSON.read_text(encoding="utf-8")
    assert proc.stdout == archived_text
    digest = hashlib.sha256(proc.stdout.encode("utf-8")).hexdigest()
    # Live-session transcripts are an author archive and are not shipped to readers.
    if EVIDENCE_BOUNDED.exists():
        assert f"stdout_sha256: {digest}" in EVIDENCE_BOUNDED.read_text(encoding="utf-8")

    assert "default: 1614" in proc.stderr
    assert "education: 247" in proc.stderr
    assert "housing: 167" in proc.stderr
    assert "loan: 167" in proc.stderr
    assert "job: 67" in proc.stderr
    assert "marital: 10" in proc.stderr

    split = out["split"]
    assert split["train_rows"] == 3500
    assert split["check_rows"] == 1500
    assert split["train_source_row_max"] == 3499
    assert split["check_source_row_min"] == 3500
    assert split["train_yes_rate"] == 0.025143
    assert split["check_yes_rate"] == 0.038

    models = out["models"]
    assert models["dummy_prior"] == {
        "accuracy": 0.962,
        "positive_predictions_count": 0,
        "roc_auc": 0.5,
    }
    assert models["logreg_age"] == {
        "accuracy": 0.962,
        "positive_predictions_count": 0,
        "roc_auc": 0.466025,
    }
    assert models["logreg_age_onehot"] == {
        "accuracy": 0.962,
        "positive_predictions_count": 0,
        "roc_auc": 0.473587,
    }


def test_clean_script_rejects_negative_duplicate_shifted_and_invalid_target_inputs(tmp_path: Path) -> None:
    raw_lines = SLICE_CSV.read_text(encoding="utf-8").splitlines()
    header, body = raw_lines[0], raw_lines[1:]

    # 1. Negative source_row
    neg_rows = body.copy()
    neg_rows[0] = "-1," + neg_rows[0].split(",", 1)[1]
    neg_csv = tmp_path / "neg.csv"
    neg_csv.write_text("\n".join([header] + neg_rows) + "\n", encoding="utf-8")
    assert _run_clean_on_csv(neg_csv).returncode != 0

    # 2. Duplicate/replaced source_row preserving length == 5000
    dup_rows = body.copy()
    dup_rows[10] = dup_rows[9]
    dup_csv = tmp_path / "dup.csv"
    dup_csv.write_text("\n".join([header] + dup_rows) + "\n", encoding="utf-8")
    assert _run_clean_on_csv(dup_csv).returncode != 0

    # 3. Shifted 10000..14999 sequence inside [0, 24712) must still fail exact 0..4999 identity lock
    shift_rows = [f"{10000 + i}," + line.split(",", 1)[1] for i, line in enumerate(body)]
    shift_csv = tmp_path / "shift.csv"
    shift_csv.write_text("\n".join([header] + shift_rows) + "\n", encoding="utf-8")
    assert _run_clean_on_csv(shift_csv).returncode != 0

    # 4. Unexpected target label outside {"no", "yes"}
    bad_y_rows = body.copy()
    parts = bad_y_rows[0].rsplit(",", 1)
    bad_y_rows[0] = parts[0] + ",maybe"
    bad_y_csv = tmp_path / "bad_y.csv"
    bad_y_csv.write_text("\n".join([header] + bad_y_rows) + "\n", encoding="utf-8")
    assert _run_clean_on_csv(bad_y_csv).returncode != 0


def test_supplementary_statistical_checks_reproduce_archived_json() -> None:
    proc = subprocess.run(
        [sys.executable, str(SUPP_SCRIPT)],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        check=True,
    )
    assert proc.stdout == SUPP_JSON.read_text(encoding="utf-8")
    data = json.loads(proc.stdout)
    boot = data["bootstrap_check_window"]
    assert boot["age_only_auc_95_ci"] == [0.3908, 0.5517]
    assert boot["demographic_auc_95_ci"] == [0.3989, 0.5526]
    sweep = data["shuffle_50_seed_sweep"]
    assert sweep["accuracy_range"] == [0.9633, 0.9807]
    assert sweep["roc_auc_range"] == [0.4311, 0.5985]
    assert sweep["seed_42"]["check_positives"] == 45
    assert sweep["seed_42"]["accuracy"] == 0.97


def test_constructed_fault_and_novel_unspoiled_audit_candidate_behavior() -> None:
    src = FAULTY_SCRIPT.read_text(encoding="utf-8")
    lines = src.splitlines()
    assert "CONSTRUCTED_FAULT" in src
    assert "dropna()" in lines[33]
    assert '"unknown"' in lines[34]
    assert "train_test_split" in lines[38]
    assert "shuffle=True" in lines[39]
    assert "accuracy_score" in lines[45]

    proc = subprocess.run(
        [sys.executable, str(FAULTY_SCRIPT)],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        check=True,
    )
    out = json.loads(proc.stdout)
    assert out["fault_origin"] == "CONSTRUCTED_FAULT"
    assert out["n_rows"] == 3131
    assert out["demographic_logistic_headline_accuracy"] == 0.964894

    # Novel unspoiled Task 2 diagnostic fixture leaks source_row in NUM_COLS with zero spoiler comments
    cand_src = AUDIT_CANDIDATE_SCRIPT.read_text(encoding="utf-8")
    assert "CONSTRUCTED_FAULT" not in cand_src
    assert "Defect" not in cand_src
    assert 'NUM_COLS = ["source_row", "age"]' in cand_src
    cand_proc = subprocess.run(
        [sys.executable, str(AUDIT_CANDIDATE_SCRIPT)],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        check=True,
    )
    cand_out = json.loads(cand_proc.stdout)
    assert cand_out["n_rows"] == 3255
    assert cand_out["split"] == {"train_rows": 2441, "check_rows": 814}
    assert cand_out["candidate_check_accuracy"] == 0.974201


def test_direct_terminal_deterministic_repeat_two() -> None:
    p1 = subprocess.run([sys.executable, str(CLEAN_SCRIPT)], cwd=str(ROOT), capture_output=True, text=True, check=True)
    p2 = subprocess.run([sys.executable, str(CLEAN_SCRIPT)], cwd=str(ROOT), capture_output=True, text=True, check=True)
    assert p1.stdout and p1.stdout == p2.stdout


def test_starter_manifest_isolates_task2_and_runs_guided_walkthrough(tmp_path: Path) -> None:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    scaffold = manifest["starter_scaffold_files"]
    inputs = manifest["read_only_input_fixtures"]
    guided = manifest["guided_walkthrough_fixtures"]
    post_task1 = manifest["post_task1_exercise_fixtures"]
    refs = manifest["author_reference_artifacts"]

    assert "uv.lock" in scaffold
    assert "evidence/.gitkeep" in scaffold
    assert "cases/ch01_mini_experiment/run_mini_experiment.py" not in scaffold
    assert "exercises/ch01/ch01_constructed_fault/run_mini_experiment_faulty.py" in guided
    assert "exercises/ch01/ch01_audit_candidate.py" in post_task1
    assert "exercises/ch01/ch01_inconclusive_brief.md" in post_task1

    for rel in scaffold + inputs + guided + post_task1 + refs:
        assert (ROOT / rel).exists(), f"Missing manifest artifact: {rel}"

    # Task 1 starter built by the reader helper omits Task 2/3 exercises yet runs Worked Example 1.2 guided fixture cleanly
    starter_dir = tmp_path / "ch01-starter"
    starter_dir.mkdir()
    (starter_dir / ".git").mkdir()  # helper accepts a freshly git-initialized folder
    subprocess.run([sys.executable, str(STARTER_HELPER), str(starter_dir)], capture_output=True, text=True, check=True)

    for rel in scaffold + inputs + guided:
        expected = rel[: -len(".template.md")] + ".md" if rel.endswith(".template.md") else rel
        assert (starter_dir / expected).exists(), f"Helper did not copy {expected}"
    assert not list(starter_dir.rglob("*.template.md"))
    for rel in refs:
        if rel.endswith(".template.md") or rel in scaffold:
            continue
        if rel in ("cases/ch01_mini_experiment/experiment_log.md", "cases/ch01_mini_experiment/delegation_audit.md"):
            # Same paths as the renamed blank templates: must hold the template, not the author's filled log
            assert (starter_dir / rel).read_text(encoding="utf-8") != (ROOT / rel).read_text(encoding="utf-8")
            continue
        assert not (starter_dir / rel).exists(), f"Author reference artifact leaked into starter: {rel}"
    assert not (starter_dir / "exercises" / "ch01" / "ch01_audit_candidate.py").exists()
    assert not (starter_dir / "exercises" / "ch01" / "ch01_inconclusive_brief.md").exists()

    # Helper refuses to build into a non-empty folder
    assert subprocess.run([sys.executable, str(STARTER_HELPER), str(starter_dir)], capture_output=True, text=True).returncode != 0

    guided_proc = subprocess.run(
        [sys.executable, str(starter_dir / "exercises" / "ch01" / "ch01_constructed_fault" / "run_mini_experiment_faulty.py")],
        cwd=str(starter_dir),
        capture_output=True,
        text=True,
        check=True,
    )
    assert json.loads(guided_proc.stdout)["n_rows"] == 3131

    # The helper's --post-task1 step afterward makes Task 2 runnable
    subprocess.run([sys.executable, str(STARTER_HELPER), str(starter_dir), "--post-task1"], capture_output=True, text=True, check=True)
    for rel in post_task1:
        assert (starter_dir / rel).exists()

    cand_proc = subprocess.run(
        [sys.executable, str(starter_dir / "exercises" / "ch01" / "ch01_audit_candidate.py")],
        cwd=str(starter_dir),
        capture_output=True,
        text=True,
        check=True,
    )
    assert json.loads(cand_proc.stdout)["n_rows"] == 3255


def test_zero_forward_scope_leakage_and_style_hygiene() -> None:
    for path in CH01_READER_FILES:
        text = path.read_text(encoding="utf-8")
        lower = text.lower()
        for token in FORBIDDEN_FORWARD_TOKENS:
            assert token not in lower, f"Forbidden forward-scope token '{token}' in {path.name}"
        assert "codex" not in lower, f"Stale Codex reference found in {path.name}"
        assert "agents.md" not in lower, f"Stale AGENTS.md reference found in {path.name}"
        assert "\u2014" not in text, f"Em-dash found in {path.name}"
        stripped = text.replace("!=", "")
        assert "!" not in stripped, f"Exclamation mark found in {path.name}"


def test_ch01_excerpt_line_budgets_and_evidence_present() -> None:
    checklist_lines = (ROOT / "workbench" / "configs" / "claude_session_checklist.md").read_text(encoding="utf-8").splitlines()
    assert len(checklist_lines) <= 18

    prompt_text = (ROOT / "cases" / "ch01_mini_experiment" / "ch01_prompt.md").read_text(encoding="utf-8")
    match = re.search(r"```text\n(.*?)\n```", prompt_text, flags=re.DOTALL)
    assert match is not None
    assert len(match.group(1).splitlines()) <= 18

    exp_lines = (ROOT / "cases" / "ch01_mini_experiment" / "experiment_log.md").read_text(encoding="utf-8").splitlines()
    assert len(exp_lines) <= 24

    audit_text = (ROOT / "cases" / "ch01_mini_experiment" / "delegation_audit.md").read_text(encoding="utf-8")
    assert len(audit_text.splitlines()) <= 25
    assert "Lines 34-35" in audit_text
    assert "Lines 39-41" in audit_text
    assert "Line 46" in audit_text
