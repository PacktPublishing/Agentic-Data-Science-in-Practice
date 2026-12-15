"""Candidate demographic screening experiment on exercises/ch01/ch01_preview_slice.csv."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parents[2]
SLICE_CSV = ROOT / "exercises" / "ch01" / "ch01_preview_slice.csv"
NUM_COLS = ["source_row", "age"]
CAT_COLS = ["job", "marital", "education", "default", "housing", "loan"]


def build_pipeline() -> Pipeline:
    prep = ColumnTransformer(
        [
            ("num", StandardScaler(), NUM_COLS),
            ("cat", OneHotEncoder(handle_unknown="ignore"), CAT_COLS),
        ]
    )
    return Pipeline([("prep", prep), ("clf", LogisticRegression(max_iter=1000, random_state=42))])


def run() -> dict:
    raw = pd.read_csv(SLICE_CSV)
    # Screen complete default and education records before modeling
    df = raw[(raw["default"] != "unknown") & (raw["education"] != "unknown")].copy()
    y = (df["y"] == "yes").astype(int).to_numpy()

    x_train, x_check, y_train, y_check = train_test_split(
        df, y, test_size=0.25, shuffle=True, random_state=7
    )

    with threadpool_limits(limits=1):
        model = build_pipeline().fit(x_train, y_train)
        check_accuracy = round(float(accuracy_score(y_check, model.predict(x_check))), 6)

    return {
        "n_rows": int(len(df)),
        "split": {"train_rows": int(len(x_train)), "check_rows": int(len(x_check))},
        "candidate_check_accuracy": check_accuracy,
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
