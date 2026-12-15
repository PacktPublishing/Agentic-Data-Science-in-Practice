"""Build the Chapter 1 starter workspace from ch01_starter_manifest.json.

Usage (run from inside your empty, git-initialized ch01-starter/ folder):

    python3 ../agentic-ds-workbench/workbench/configs/make_ch01_starter.py .
    python3 ../agentic-ds-workbench/workbench/configs/make_ch01_starter.py . --post-task1

The first call copies starter_scaffold_files, read_only_input_fixtures and
guided_walkthrough_fixtures (relative paths preserved) and renames the two
.template.md log skeletons. Add --post-task1 only after finishing Task 1: it
copies post_task1_exercise_fixtures for Tasks 2 and 3. Author reference
artifacts are never copied. Standard library only; Python 3.8 or newer.
If python3 is missing or older, use: uv run --no-project python <this file> ...
"""
import argparse
import json
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
MANIFEST = REPO / "workbench" / "configs" / "ch01_starter_manifest.json"
TASK1_GROUPS = ("starter_scaffold_files", "read_only_input_fixtures", "guided_walkthrough_fixtures")
POST_TASK1_GROUP = "post_task1_exercise_fixtures"
TEMPLATE_SUFFIX = ".template.md"


def copy_files(rel_paths, dest):
    copied = []
    for rel in rel_paths:
        src = REPO / rel
        target_rel = rel[: -len(TEMPLATE_SUFFIX)] + ".md" if rel.endswith(TEMPLATE_SUFFIX) else rel
        dst = dest / target_rel
        if dst.exists():
            sys.exit("Refusing to overwrite existing file: " + target_rel)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(str(src), str(dst))
        copied.append(target_rel)
    return copied


def main(argv=None):
    parser = argparse.ArgumentParser(description="Build the Chapter 1 starter workspace.")
    parser.add_argument("dest", help="target folder, usually . inside ch01-starter/")
    parser.add_argument("--post-task1", action="store_true", help="add the Task 2 and 3 fixtures (after Task 1)")
    args = parser.parse_args(argv)

    dest = Path(args.dest).resolve()
    if dest == REPO or REPO in dest.parents:
        sys.exit("Build the starter outside the companion repository, for example ../ch01-starter")
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    dest.mkdir(parents=True, exist_ok=True)

    if args.post_task1:
        copied = copy_files(manifest[POST_TASK1_GROUP], dest)
        print("Added Task 2 and 3 fixtures:")
        for rel in copied:
            print("  " + rel)
        return 0

    leftovers = [p.name for p in dest.iterdir() if p.name != ".git"]
    if leftovers:
        sys.exit("Target folder is not empty (found " + ", ".join(sorted(leftovers)) + "). Start from an empty folder.")
    rel_paths = [rel for group in TASK1_GROUPS for rel in manifest[group]]
    copied = copy_files(rel_paths, dest)
    print("Copied " + str(len(copied)) + " starter files into " + str(dest))
    print("Next: uv sync --frozen, check git status, then commit the clean baseline before launching Claude Code.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
