"""Chapter 1 CONSTRUCTED_FAULT fixture: silent unknown drop + shuffle=True + accuracy mirage."""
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

ROOT = Path(__file__).resolve().parents[3]
SLICE_CSV = ROOT / "exercises" / "ch01" / "ch01_preview_slice.csv"
CAT_COLS = ["job", "marital", "education", "default", "housing", "loan"]


def make_demographic_pipeline() -> Pipeline:
    prep = ColumnTransformer(
        [
            ("num", StandardScaler(), ["age"]),
            ("cat", OneHotEncoder(handle_unknown="ignore"), CAT_COLS),
        ]
    )
    return Pipeline([("prep", prep), ("clf", LogisticRegression(max_iter=1000, random_state=42))])


def run() -> dict:
    df = pd.read_csv(SLICE_CSV)
    # CONSTRUCTED_FAULT (Defect 1): silently drop missing/"unknown" rows before counting
    df = df.dropna()
    df = df[~(df[CAT_COLS] == "unknown").any(axis=1)]
    y = (df["y"] == "yes").astype(int).to_numpy()

    # CONSTRUCTED_FAULT (Defect 2a): random shuffle on chronologically ordered records
    early_train, early_check, y_train, y_check = train_test_split(
        df, y, test_size=0.30, shuffle=True, random_state=42
    )

    with threadpool_limits(limits=1):
        demo_model = make_demographic_pipeline().fit(early_train, y_train)
        # CONSTRUCTED_FAULT (Defect 2b): headline accuracy without Dummy baseline or positive count
        headline_accuracy = round(float(accuracy_score(y_check, demo_model.predict(early_check))), 6)

    return {
        "fault_origin": "CONSTRUCTED_FAULT",
        "evaluation_isolation": "OPEN_DATA_PRACTICE",
        "n_rows": int(len(df)),
        "split": {"train_rows": int(len(early_train)), "check_rows": int(len(early_check))},
        "demographic_logistic_headline_accuracy": headline_accuracy,
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
