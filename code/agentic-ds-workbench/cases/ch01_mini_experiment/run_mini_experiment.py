"""Chapter 1 bounded mini-experiment on exercises/ch01/ch01_preview_slice.csv.

Ordered split (no shuffling, no row drops), three simple models, deterministic JSON on stdout.
EDA goes to stderr so stdout stays pure, byte-comparable JSON.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from threadpoolctl import threadpool_limits

RANDOM_STATE = 42
ROOT = Path(__file__).resolve().parents[2]
SLICE_CSV = ROOT / "exercises" / "ch01" / "ch01_preview_slice.csv"
N_EXPECTED = 5000
SOURCE_UPPER = 24712
N_TRAIN = 3500
NUM_COLS = ["age"]
CAT_COLS = ["job", "marital", "education", "default", "housing", "loan"]


def eda(msg: str = "") -> None:
    print(msg, file=sys.stderr)


def load_and_validate() -> pd.DataFrame:
    raw = pd.read_csv(SLICE_CSV)
    df = raw.copy()
    assert len(df) == N_EXPECTED, f"expected {N_EXPECTED} rows, got {len(df)}"
    sr = df["source_row"]
    assert (sr.to_numpy() == np.arange(N_EXPECTED)).all(), "source_row must equal exact sequence 0..4999"
    assert sr.max() < SOURCE_UPPER, "source_row outside [0, 24712)"
    assert set(df["y"].unique()) <= {"no", "yes"}, f"unexpected y values: {set(df['y'].unique())}"
    return df


def split_ordered(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    early_train = df.iloc[:N_TRAIN]
    early_check = df.iloc[N_TRAIN:]
    assert early_train["source_row"].max() < early_check["source_row"].min(), "temporal overlap"
    assert set(early_check["y"].unique()) == {"no", "yes"}, "early_check missing a class"
    return early_train, early_check


def print_eda(df: pd.DataFrame, early_train: pd.DataFrame, early_check: pd.DataFrame) -> None:
    eda(f"shape: {df.shape}")
    eda("dtypes:")
    eda(df.dtypes.to_string())
    eda("null counts:")
    eda(df.isna().sum().to_string())
    eda('literal "unknown" counts:')
    for col in CAT_COLS:
        eda(f"  {col}: {int((df[col] == 'unknown').sum())}")
    for name, part in [("overall", df), ("early_train", early_train), ("early_check", early_check)]:
        eda(f'y == "yes" rate {name}: {(part["y"] == "yes").mean():.6f} (n={len(part)})')
    eda()


def make_models() -> dict[str, Pipeline | DummyClassifier]:
    return {
        "dummy_prior": DummyClassifier(strategy="prior"),
        "logreg_age": Pipeline(
            [
                ("prep", ColumnTransformer([("num", StandardScaler(), NUM_COLS)])),
                ("clf", LogisticRegression(max_iter=1000, random_state=RANDOM_STATE)),
            ]
        ),
        "logreg_age_onehot": Pipeline(
            [
                (
                    "prep",
                    ColumnTransformer(
                        [
                            ("num", StandardScaler(), NUM_COLS),
                            ("cat", OneHotEncoder(handle_unknown="ignore"), CAT_COLS),
                        ]
                    ),
                ),
                ("clf", LogisticRegression(max_iter=1000, random_state=RANDOM_STATE)),
            ]
        ),
    }


def evaluate(model, x_train, y_train, x_check, y_check) -> dict:
    model.fit(x_train, y_train)
    pred = model.predict(x_check)
    proba = model.predict_proba(x_check)[:, 1]
    return {
        "accuracy": round(float(accuracy_score(y_check, pred)), 6),
        "positive_predictions_count": int(pred.sum()),
        "roc_auc": round(float(roc_auc_score(y_check, proba)), 6),
    }


def run() -> dict:
    df = load_and_validate()
    early_train, early_check = split_ordered(df)
    print_eda(df, early_train, early_check)

    feats = NUM_COLS + CAT_COLS
    x_train, x_check = early_train[feats], early_check[feats]
    y_train = (early_train["y"] == "yes").astype(int).to_numpy()
    y_check = (early_check["y"] == "yes").astype(int).to_numpy()

    with threadpool_limits(limits=1):
        models = {name: evaluate(m, x_train, y_train, x_check, y_check) for name, m in make_models().items()}

    return {
        "n_dropped": 0,
        "n_rows": int(len(df)),
        "split": {
            "check_rows": int(len(early_check)),
            "check_source_row_min": int(early_check["source_row"].min()),
            "check_yes_rate": round(float(y_check.mean()), 6),
            "train_rows": int(len(early_train)),
            "train_source_row_max": int(early_train["source_row"].max()),
            "train_yes_rate": round(float(y_train.mean()), 6),
        },
        "models": models,
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
