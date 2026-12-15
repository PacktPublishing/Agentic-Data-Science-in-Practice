"""Reproducible supplementary statistical checks for Chapter 1 (author-side verification).

Generates deterministic row-wise bootstrap 95% intervals for early_check ROC AUCs
and a 50-seed train_test_split(..., shuffle=True) sensitivity sweep on exercises/ch01/ch01_preview_slice.csv.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parents[2]
SLICE_CSV = ROOT / "exercises" / "ch01" / "ch01_preview_slice.csv"
CAT_COLS = ["job", "marital", "education", "default", "housing", "loan"]
N_BOOTSTRAP = 2000
BOOTSTRAP_SEED = 42
SWEEP_SEEDS = list(range(50))


def _make_age_pipe() -> Pipeline:
    return Pipeline(
        [
            ("prep", ColumnTransformer([("num", StandardScaler(), ["age"])])),
            ("clf", LogisticRegression(max_iter=1000, random_state=42)),
        ]
    )


def _make_demo_pipe() -> Pipeline:
    return Pipeline(
        [
            (
                "prep",
                ColumnTransformer(
                    [
                        ("num", StandardScaler(), ["age"]),
                        ("cat", OneHotEncoder(handle_unknown="ignore"), CAT_COLS),
                    ]
                ),
            ),
            ("clf", LogisticRegression(max_iter=1000, random_state=42)),
        ]
    )


def _bootstrap_auc_ci(y_true: np.ndarray, probs: np.ndarray, n_boot: int, seed: int) -> list[float]:
    rng = np.random.default_rng(seed)
    n = len(y_true)
    aucs: list[float] = []
    while len(aucs) < n_boot:
        idx = rng.integers(0, n, size=n)
        yb = y_true[idx]
        if yb.min() == yb.max():
            continue
        aucs.append(float(roc_auc_score(yb, probs[idx])))
    lo, hi = np.percentile(aucs, [2.5, 97.5])
    return [round(float(lo), 4), round(float(hi), 4)]


def run() -> dict:
    df = pd.read_csv(SLICE_CSV)
    assert len(df) == 5000
    assert (df["source_row"].to_numpy() == np.arange(5000)).all()
    y = (df["y"] == "yes").astype(int).to_numpy()

    early_train, early_check = df.iloc[:3500], df.iloc[3500:]
    y_train, y_check = y[:3500], y[3500:]

    with threadpool_limits(limits=1):
        age_model = _make_age_pipe().fit(early_train[["age"]], y_train)
        demo_model = _make_demo_pipe().fit(early_train, y_train)
        age_probs = age_model.predict_proba(early_check[["age"]])[:, 1]
        demo_probs = demo_model.predict_proba(early_check)[:, 1]

        age_ci = _bootstrap_auc_ci(y_check, age_probs, N_BOOTSTRAP, BOOTSTRAP_SEED)
        demo_ci = _bootstrap_auc_ci(y_check, demo_probs, N_BOOTSTRAP, BOOTSTRAP_SEED)

        sweep_acc: list[float] = []
        sweep_auc: list[float] = []
        seed42_detail: dict[str, float | int] = {}
        for seed in SWEEP_SEEDS:
            x_tr, x_ch, y_tr, y_ch = train_test_split(
                df, y, test_size=0.30, shuffle=True, random_state=seed
            )
            m = _make_demo_pipe().fit(x_tr, y_tr)
            pred = m.predict(x_ch)
            prob = m.predict_proba(x_ch)[:, 1]
            acc = float(accuracy_score(y_ch, pred))
            auc = float(roc_auc_score(y_ch, prob))
            sweep_acc.append(acc)
            sweep_auc.append(auc)
            if seed == 42:
                seed42_detail = {
                    "check_rows": int(len(y_ch)),
                    "check_positives": int(y_ch.sum()),
                    "check_positive_rate": round(float(y_ch.mean()), 6),
                    "accuracy": round(acc, 6),
                    "positive_predictions_count": int(pred.sum()),
                    "roc_auc": round(auc, 6),
                }

    return {
        "input_slice": "exercises/ch01/ch01_preview_slice.csv",
        "bootstrap_check_window": {
            "n_check_rows": int(len(y_check)),
            "n_check_positives": int(y_check.sum()),
            "n_boot": N_BOOTSTRAP,
            "seed": BOOTSTRAP_SEED,
            "refit_per_replicate": False,
            "age_only_auc_point": round(float(roc_auc_score(y_check, age_probs)), 6),
            "age_only_auc_95_ci": age_ci,
            "demographic_auc_point": round(float(roc_auc_score(y_check, demo_probs)), 6),
            "demographic_auc_95_ci": demo_ci,
            "method_note": (
                "Row-wise percentile bootstrap on fixed-model early_check predictions; assumes check rows "
                "are exchangeable despite measured order drift (2.51% -> 3.80%) and unverified repeat callers. "
                "Intervals spanning 0.50 motivate caution rather than proving zero signal."
            ),
        },
        "shuffle_50_seed_sweep": {
            "seeds_tested": [SWEEP_SEEDS[0], SWEEP_SEEDS[-1]],
            "n_seeds": len(SWEEP_SEEDS),
            "accuracy_range": [round(min(sweep_acc), 4), round(max(sweep_acc), 4)],
            "roc_auc_range": [round(min(sweep_auc), 4), round(max(sweep_auc), 4)],
            "roc_auc_median": round(float(np.median(sweep_auc)), 4),
            "seed_42": seed42_detail,
        },
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
