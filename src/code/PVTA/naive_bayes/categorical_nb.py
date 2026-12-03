from __future__ import annotations

import platform
import time
import warnings
from datetime import datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import sklearn
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    accuracy_score,
    classification_report,
    confusion_matrix,
    precision_recall_fscore_support,
)
from sklearn.model_selection import StratifiedKFold
from sklearn.naive_bayes import BernoulliNB, CategoricalNB, GaussianNB
from sklearn.preprocessing import KBinsDiscretizer

from compare_methods import (
    CLASS_LABELS,
    CLASS_NAMES,
    CV_RANDOM_STATE,
    DATASET_ROOT,
    PROJECT_ROOT,
    SPLIT_RANDOM_STATE,
    load_fixed_data,
    prepare_features,
    score_predictions,
    select_binary_columns,
)


N_SPLITS = 5
N_QUANTILE_BINS = 5
DISCRETIZER_WARNINGS: list[str] = []
RESULTS_ROOT = PROJECT_ROOT / "src" / "results" / "PVTA" / "categorical_nb"


def categoricalize(
    train_features: pd.DataFrame,
    valid_features: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    binary_columns = select_binary_columns(train_features)
    continuous_columns = [
        column for column in train_features.columns if column not in binary_columns
    ]

    train_binary = train_features[binary_columns].astype(np.int64)
    valid_binary = valid_features[binary_columns].astype(np.int64)
    bin_metadata = []

    if continuous_columns:
        discretizer = KBinsDiscretizer(
            n_bins=N_QUANTILE_BINS,
            encode="ordinal",
            strategy="quantile",
            subsample=None,
        )
        with warnings.catch_warnings(record=True) as captured_warnings:
            warnings.simplefilter("always", UserWarning)
            train_binned = discretizer.fit_transform(
                train_features[continuous_columns]
            )
            valid_binned = discretizer.transform(valid_features[continuous_columns])
        DISCRETIZER_WARNINGS.extend(
            str(captured.message) for captured in captured_warnings
        )
        train_binned = pd.DataFrame(
            train_binned.astype(np.int64), columns=continuous_columns
        )
        valid_binned = pd.DataFrame(
            valid_binned.astype(np.int64), columns=continuous_columns
        )
        actual_bins = discretizer.n_bins_.astype(int)
        bin_metadata = [
            {
                "feature": column,
                "kind": "quantile_bin",
                "requested_bins": N_QUANTILE_BINS,
                "actual_bins": int(actual_bins[index]),
            }
            for index, column in enumerate(continuous_columns)
        ]
    else:
        train_binned = pd.DataFrame(index=train_features.index)
        valid_binned = pd.DataFrame(index=valid_features.index)
        actual_bins = np.array([], dtype=int)

    train_categorical = pd.concat([train_binary, train_binned], axis=1)
    valid_categorical = pd.concat([valid_binary, valid_binned], axis=1)
    valid_categorical = valid_categorical.reindex(
        columns=train_categorical.columns
    )

    categories_per_feature = np.array(
        [2] * len(binary_columns) + actual_bins.tolist(), dtype=np.int64
    )
    if (train_categorical.to_numpy() < 0).any() or (
        valid_categorical.to_numpy() < 0
    ).any():
        raise ValueError("CategoricalNB không chấp nhận category âm")
    if categories_per_feature.size != train_categorical.shape[1]:
        raise ValueError("Số category metadata không khớp số đặc trưng")
    if train_categorical.shape[1] != valid_categorical.shape[1]:
        raise ValueError("Số đặc trưng train/validation không khớp")

    for column in binary_columns:
        bin_metadata.append(
            {
                "feature": column,
                "kind": "binary_category",
                "requested_bins": 2,
                "actual_bins": 2,
            }
        )

    metadata = pd.DataFrame(bin_metadata)
    return train_categorical, valid_categorical, pd.DataFrame(
        {
            "feature": train_categorical.columns,
            "min_categories": categories_per_feature,
        }
    )


def make_categorical_model(min_categories: np.ndarray) -> CategoricalNB:
    return CategoricalNB(alpha=1.0, min_categories=min_categories)


def metric_row(
    name: str,
    y_true: pd.Series,
    prediction: np.ndarray,
    fit_seconds: float,
    n_features: int,
    fold: int | str,
) -> dict:
    metrics = score_predictions(y_true, prediction)
    metrics.update(
        {
            "candidate": name,
            "fold": fold,
            "fit_seconds": fit_seconds,
            "n_features": n_features,
        }
    )
    return metrics


def run_cross_validation(
    raw_train: pd.DataFrame,
    y_train: pd.Series,
) -> pd.DataFrame:
    splitter = StratifiedKFold(
        n_splits=N_SPLITS,
        shuffle=True,
        random_state=CV_RANDOM_STATE,
    )
    results = []

    for fold, (train_indices, valid_indices) in enumerate(
        splitter.split(raw_train, y_train), start=1
    ):
        fold_raw_train = raw_train.iloc[train_indices].reset_index(drop=True)
        fold_raw_valid = raw_train.iloc[valid_indices].reset_index(drop=True)
        fold_y_train = y_train.iloc[train_indices].reset_index(drop=True)
        fold_y_valid = y_train.iloc[valid_indices].reset_index(drop=True)

        prepared_train, prepared_valid = prepare_features(
            fold_raw_train, fold_raw_valid, "current"
        )
        gaussian_model = GaussianNB()
        started = time.perf_counter()
        gaussian_model.fit(prepared_train, fold_y_train)
        gaussian_fit_seconds = time.perf_counter() - started
        results.append(
            metric_row(
                "GaussianNB_current_144",
                fold_y_valid,
                gaussian_model.predict(prepared_valid),
                gaussian_fit_seconds,
                prepared_train.shape[1],
                fold,
            )
        )

        binary_columns = select_binary_columns(prepared_train)
        bernoulli_train = prepared_train[binary_columns]
        bernoulli_valid = prepared_valid[binary_columns]
        bernoulli_model = BernoulliNB()
        started = time.perf_counter()
        bernoulli_model.fit(bernoulli_train, fold_y_train)
        bernoulli_fit_seconds = time.perf_counter() - started
        results.append(
            metric_row(
                "BernoulliNB_binary_128",
                fold_y_valid,
                bernoulli_model.predict(bernoulli_valid),
                bernoulli_fit_seconds,
                bernoulli_train.shape[1],
                fold,
            )
        )

        cat_train, cat_valid, category_table = categoricalize(
            prepared_train, prepared_valid
        )
        category_model = make_categorical_model(
            category_table["min_categories"].to_numpy(dtype=np.int64)
        )
        started = time.perf_counter()
        category_model.fit(cat_train, fold_y_train)
        category_fit_seconds = time.perf_counter() - started
        results.append(
            metric_row(
                "CategoricalNB_5_quantile_bins",
                fold_y_valid,
                category_model.predict(cat_valid),
                category_fit_seconds,
                cat_train.shape[1],
                fold,
            )
        )

    return pd.DataFrame(results)


def summarize_cv(fold_metrics: pd.DataFrame) -> pd.DataFrame:
    metric_columns = [
        "accuracy",
        "precision_macro",
        "recall_macro",
        "f1_macro",
        "f1_weighted",
        "fit_seconds",
    ]
    summary = (
        fold_metrics.groupby("candidate")[metric_columns]
        .agg(["mean", "std"])
        .reset_index()
    )
    summary.columns = [
        "_".join(str(part) for part in column if part).rstrip("_")
        if isinstance(column, tuple)
        else column
        for column in summary.columns
    ]
    return summary.sort_values(
        ["f1_macro_mean", "accuracy_mean"], ascending=False
    ).reset_index(drop=True)


def evaluate_holdout(
    raw_train: pd.DataFrame,
    raw_test: pd.DataFrame,
    y_train: pd.Series,
    y_test: pd.Series,
    candidate: str,
    results_dir: Path,
) -> tuple[dict, pd.DataFrame | None]:
    prepared_train, prepared_test = prepare_features(
        raw_train, raw_test, "current"
    )
    category_table = None

    if candidate == "GaussianNB_current_144":
        X_train, X_test = prepared_train, prepared_test
        model = GaussianNB()
    elif candidate == "BernoulliNB_binary_128":
        binary_columns = select_binary_columns(prepared_train)
        X_train = prepared_train[binary_columns]
        X_test = prepared_test[binary_columns]
        model = BernoulliNB()
    elif candidate == "CategoricalNB_5_quantile_bins":
        X_train, X_test, category_table = categoricalize(
            prepared_train, prepared_test
        )
        model = make_categorical_model(
            category_table["min_categories"].to_numpy(dtype=np.int64)
        )
    else:
        raise ValueError(f"Ứng viên không hỗ trợ: {candidate}")

    started = time.perf_counter()
    model.fit(X_train, y_train)
    fit_seconds = time.perf_counter() - started
    prediction = model.predict(X_test)
    metrics = metric_row(
        candidate,
        y_test,
        prediction,
        fit_seconds,
        X_train.shape[1],
        "holdout",
    )

    matrix = confusion_matrix(y_test, prediction, labels=CLASS_LABELS)
    suffix = candidate.lower()
    (results_dir / f"report_{suffix}.txt").write_text(
        classification_report(
            y_test,
            prediction,
            labels=CLASS_LABELS,
            target_names=CLASS_NAMES,
            digits=4,
            zero_division=0,
        ),
        encoding="utf-8",
    )
    pd.DataFrame(
        matrix,
        index=[f"Actual_{name}" for name in CLASS_NAMES],
        columns=[f"Predicted_{name}" for name in CLASS_NAMES],
    ).to_csv(results_dir / f"confusion_matrix_{suffix}.csv", index_label="actual")
    display = ConfusionMatrixDisplay(matrix, display_labels=CLASS_NAMES)
    display.plot(cmap="Blues", values_format="d", colorbar=False)
    display.figure_.tight_layout()
    display.figure_.savefig(results_dir / f"confusion_matrix_{suffix}.png", dpi=160)
    plt.close(display.figure_)
    return metrics, category_table


def main() -> None:
    raw_train, raw_test, y_train, y_test, _, _ = load_fixed_data()
    cv_metrics = run_cross_validation(raw_train, y_train)
    cv_summary = summarize_cv(cv_metrics)

    RESULTS_ROOT.mkdir(parents=True, exist_ok=True)
    run_dir = RESULTS_ROOT / datetime.now().strftime("categorical_nb_%Y%m%d_%H%M%S_%f")
    run_dir.mkdir()
    cv_metrics.to_csv(run_dir / "cv_fold_metrics.csv", index=False)
    cv_summary.to_csv(run_dir / "cv_summary.csv", index=False)

    candidates = [
        "GaussianNB_current_144",
        "BernoulliNB_binary_128",
        "CategoricalNB_5_quantile_bins",
    ]
    holdout_results = []
    category_table = None
    for candidate in candidates:
        metrics, fitted_category_table = evaluate_holdout(
            raw_train,
            raw_test,
            y_train,
            y_test,
            candidate,
            run_dir,
        )
        holdout_results.append(metrics)
        if fitted_category_table is not None:
            category_table = fitted_category_table

    pd.DataFrame(holdout_results).to_csv(run_dir / "holdout_summary.csv", index=False)
    if category_table is not None:
        category_table.to_csv(run_dir / "categorical_feature_schema.csv", index=False)

    (run_dir / "run_info.txt").write_text(
        "\n".join(
            [
                "Fixed target: Salary_Class from processed_data.csv; target and 70:30 membership are unchanged.",
                "Outer split: existing 70:30, verified against saved CSV; seed 42 and stratify=y reproduce membership.",
                f"Internal validation: {N_SPLITS}-fold stratified CV, shuffle=True, random_state={CV_RANDOM_STATE}.",
                "GaussianNB and BernoulliNB are reference candidates; CategoricalNB is discretized with KBinsDiscretizer(5 bins, quantile strategy, ordinal encoding, subsample=None).",
                "KBinsDiscretizer is fitted independently inside each CV training fold; holdout bin edges are fitted on outer training only.",
                "128 binary features are retained as categories {0,1}; the other 16 ordinal/count features are quantile-binned using train-only edges.",
                "CategoricalNB(alpha=1.0); min_categories is set per feature to 2 for binary features and the fitted number of bins for binned features.",
                f"KBinsDiscretizer reduced duplicate quantile bins in {len(DISCRETIZER_WARNINGS)} fold/feature warnings; actual bin counts are in categorical_feature_schema.csv.",
                "Unique discretizer warnings: " + " | ".join(sorted(set(DISCRETIZER_WARNINGS))),
                "All three predeclared models are evaluated on holdout after CV; model preference is based on CV macro F1, not holdout scores.",
                "Holdout reuse caveat: this 70:30 test set was already inspected in earlier PVTA GaussianNB/BernoulliNB comparisons; CategoricalNB holdout metrics are exploratory, not fresh independent confirmation.",
                "Inherited leakage remains: shared preprocessing already created Salary_Class and some vocabularies/thresholds before split.",
                f"Python: {platform.python_version()}",
                f"scikit-learn: {sklearn.__version__}",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    print("Cross-validation summary:")
    print(cv_summary.to_string(index=False, float_format=lambda value: f"{value:.6f}"))
    print("\nHoldout summary:")
    print(pd.DataFrame(holdout_results).to_string(index=False, float_format=lambda value: f"{value:.6f}"))
    print(f"\nOutputs: {run_dir.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
