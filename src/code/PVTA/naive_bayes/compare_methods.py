from __future__ import annotations

import platform
import time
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
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.naive_bayes import (
    BernoulliNB,
    ComplementNB,
    GaussianNB,
    MultinomialNB,
)


PROJECT_ROOT = Path(__file__).resolve().parents[4]
DATASET_ROOT = PROJECT_ROOT / "src" / "datasets"
RESULTS_ROOT = PROJECT_ROOT / "src" / "results" / "PVTA" / "method_comparison"
CLASS_LABELS = [0, 1, 2]
CLASS_NAMES = ["Thấp", "Trung bình", "Cao"]
SPLIT_RANDOM_STATE = 42
CV_RANDOM_STATE = 42
N_SPLITS = 5
ORDINAL_COLUMNS = ["Age", "EdLevel", "OrgSize", "PurchaseInfluence", "AISelect"]
MODE_COLUMNS = ["ICorPM", "PurchaseInfluence"]
COUNT_COLUMNS = [
    "Lang_count",
    "DB_count",
    "Plat_count",
    "Web_count",
    "IDE_count",
    "OS_count",
    "Office_count",
    "AI_count",
]


PREPROCESSING_VARIANTS = [
    "current",
    "mean_counts",
    "remote_missing_category",
    "ordinal_mode",
    "ordinal_onehot_mode",
    "missing_indicators",
    "drop_count_features",
]


MODEL_VARIANTS = [
    ("GaussianNB_current", "current", "gaussian"),
    ("GaussianNB_binary_only", "current", "gaussian_binary"),
    ("BernoulliNB_binary_only", "current", "bernoulli_binary"),
    ("MultinomialNB_current_nonnegative", "current", "multinomial"),
    ("ComplementNB_current_nonnegative", "current", "complement"),
    ("GaussianNB_mean_counts", "mean_counts", "gaussian"),
    ("GaussianNB_remote_missing_category", "remote_missing_category", "gaussian"),
    ("GaussianNB_ordinal_mode", "ordinal_mode", "gaussian"),
    ("GaussianNB_ordinal_onehot_mode", "ordinal_onehot_mode", "gaussian"),
    ("GaussianNB_missing_indicators", "missing_indicators", "gaussian"),
    ("GaussianNB_without_count_features", "drop_count_features", "gaussian"),
]


def load_fixed_data():
    processed = pd.read_csv(DATASET_ROOT / "processed_data.csv")
    if "Salary_Class" not in processed.columns:
        raise ValueError("processed_data.csv thiếu cột Salary_Class")

    X = processed.drop(columns=["Salary_Class"])
    y = processed["Salary_Class"]
    train_indices, test_indices = train_test_split(
        np.arange(len(y)),
        test_size=0.3,
        random_state=SPLIT_RANDOM_STATE,
        stratify=y,
    )

    y_train = y.iloc[train_indices].reset_index(drop=True)
    y_test = y.iloc[test_indices].reset_index(drop=True)
    saved_y_train = pd.read_csv(DATASET_ROOT / "7030" / "y_train70.csv")[
        "Salary_Class"
    ]
    saved_y_test = pd.read_csv(DATASET_ROOT / "7030" / "y_test30.csv")[
        "Salary_Class"
    ]
    if not y_train.equals(saved_y_train) or not y_test.equals(saved_y_test):
        raise ValueError("Split tái tạo không khớp target của bộ 7030 hiện có")

    raw_X_train = X.iloc[train_indices].reset_index(drop=True)
    raw_X_test = X.iloc[test_indices].reset_index(drop=True)
    X_train = pd.read_csv(DATASET_ROOT / "7030" / "X_train70.csv")
    X_test = pd.read_csv(DATASET_ROOT / "7030" / "X_test30.csv")

    baseline_train, baseline_test = prepare_features(
        raw_X_train, raw_X_test, variant="current"
    )
    if not baseline_train.columns.equals(X_train.columns):
        raise ValueError("Tên/thứ tự cột tái tạo không khớp X_train70 hiện có")
    if not baseline_test.columns.equals(X_test.columns):
        raise ValueError("Tên/thứ tự cột tái tạo không khớp X_test30 hiện có")
    if not np.array_equal(baseline_train.to_numpy(), X_train.to_numpy()):
        raise ValueError("Giá trị tái tạo không khớp X_train70 hiện có")
    if not np.array_equal(baseline_test.to_numpy(), X_test.to_numpy()):
        raise ValueError("Giá trị tái tạo không khớp X_test30 hiện có")

    return raw_X_train, raw_X_test, y_train, y_test, X_train, X_test


def _fill_numeric(train: pd.DataFrame, valid: pd.DataFrame, strategy: str) -> None:
    if strategy == "mean_counts":
        grouped = train.groupby("Age")["YearsCode"].mean()
        global_value = train["YearsCode"].mean()
        tool_value = train["ToolCountWork"].mean()
    else:
        grouped = train.groupby("Age")["YearsCode"].median()
        global_value = train["YearsCode"].median()
        tool_value = train["ToolCountWork"].median()

    for frame in (train, valid):
        frame["YearsCode"] = (
            frame["YearsCode"].fillna(frame["Age"].map(grouped)).fillna(global_value)
        )
        frame["ToolCountWork"] = frame["ToolCountWork"].fillna(tool_value)

    ordinal_strategy = "most_frequent" if strategy == "ordinal_mode" else "median"
    for column in ["EdLevel", "OrgSize", "AISelect"]:
        fill_value = (
            train[column].mode().iloc[0]
            if ordinal_strategy == "most_frequent"
            else train[column].median()
        )
        train[column] = train[column].fillna(fill_value)
        valid[column] = valid[column].fillna(fill_value)

    for column in MODE_COLUMNS:
        fill_value = train[column].mode().iloc[0]
        train[column] = train[column].fillna(fill_value)
        valid[column] = valid[column].fillna(fill_value)


def _encode_remote_work(
    train: pd.DataFrame, valid: pd.DataFrame, keep_missing: bool
) -> tuple[pd.DataFrame, pd.DataFrame]:
    if keep_missing:
        train["RemoteWork"] = train["RemoteWork"].fillna("__MISSING__")
        valid["RemoteWork"] = valid["RemoteWork"].fillna("__MISSING__")
    else:
        fill_value = train["RemoteWork"].mode().iloc[0]
        train["RemoteWork"] = train["RemoteWork"].fillna(fill_value)
        valid["RemoteWork"] = valid["RemoteWork"].fillna(fill_value)

    train_dummies = pd.get_dummies(
        train["RemoteWork"], prefix="Remote", dtype=int
    )
    valid_dummies = pd.get_dummies(
        valid["RemoteWork"], prefix="Remote", dtype=int
    ).reindex(columns=train_dummies.columns, fill_value=0)
    train = pd.concat([train.drop(columns=["RemoteWork"]), train_dummies], axis=1)
    valid = pd.concat([valid.drop(columns=["RemoteWork"]), valid_dummies], axis=1)
    return train, valid


def _one_hot_ordinal(
    train: pd.DataFrame, valid: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame]:
    for column in ORDINAL_COLUMNS:
        train_dummies = pd.get_dummies(
            train[column], prefix=column, dtype=int
        )
        valid_dummies = pd.get_dummies(
            valid[column], prefix=column, dtype=int
        ).reindex(columns=train_dummies.columns, fill_value=0)
        train = pd.concat([train.drop(columns=[column]), train_dummies], axis=1)
        valid = pd.concat([valid.drop(columns=[column]), valid_dummies], axis=1)
    return train, valid


def prepare_features(
    raw_train: pd.DataFrame,
    raw_valid: pd.DataFrame,
    variant: str,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    train = raw_train.copy().reset_index(drop=True)
    valid = raw_valid.copy().reset_index(drop=True)

    if variant == "missing_indicators":
        for column in MODE_COLUMNS:
            train[f"{column}_was_missing"] = train[column].isna().astype(int)
            valid[f"{column}_was_missing"] = valid[column].isna().astype(int)

    numeric_strategy = "mean_counts" if variant == "mean_counts" else "current"
    if variant in {"ordinal_mode", "ordinal_onehot_mode"}:
        numeric_strategy = "ordinal_mode"
    _fill_numeric(train, valid, numeric_strategy)

    keep_remote_missing = variant == "remote_missing_category"
    train, valid = _encode_remote_work(train, valid, keep_remote_missing)

    if variant == "ordinal_onehot_mode":
        train, valid = _one_hot_ordinal(train, valid)

    if variant == "drop_count_features":
        existing_counts = [column for column in COUNT_COLUMNS if column in train.columns]
        train = train.drop(columns=existing_counts)
        valid = valid.drop(columns=existing_counts)

    valid = valid.reindex(columns=train.columns, fill_value=0)
    if train.isna().any().any() or valid.isna().any().any():
        raise ValueError(f"Còn NaN sau chuẩn bị đặc trưng: {variant}")
    if not all(pd.api.types.is_numeric_dtype(dtype) for dtype in train.dtypes):
        raise TypeError(f"Có cột không phải số sau chuẩn bị: {variant}")
    if not np.isfinite(train.to_numpy(dtype=float)).all():
        raise ValueError(f"Có giá trị vô hạn trong train: {variant}")
    if not np.isfinite(valid.to_numpy(dtype=float)).all():
        raise ValueError(f"Có giá trị vô hạn trong validation/test: {variant}")
    return train, valid


def make_model(model_kind: str):
    if model_kind in {"gaussian", "gaussian_binary"}:
        return GaussianNB()
    if model_kind == "bernoulli_binary":
        return BernoulliNB()
    if model_kind == "multinomial":
        return MultinomialNB()
    if model_kind == "complement":
        return ComplementNB()
    raise ValueError(f"Biến thể NB không hỗ trợ: {model_kind}")


def select_binary_columns(X: pd.DataFrame) -> list[str]:
    return [
        column
        for column in X.columns
        if set(X[column].unique()).issubset({0, 1})
    ]


def score_predictions(y_true, y_pred) -> dict:
    precision_macro, recall_macro, f1_macro, _ = precision_recall_fscore_support(
        y_true, y_pred, labels=CLASS_LABELS, average="macro", zero_division=0
    )
    _, _, f1_weighted, _ = precision_recall_fscore_support(
        y_true, y_pred, labels=CLASS_LABELS, average="weighted", zero_division=0
    )
    return {
        "accuracy": accuracy_score(y_true, y_pred),
        "precision_macro": precision_macro,
        "recall_macro": recall_macro,
        "f1_macro": f1_macro,
        "f1_weighted": f1_weighted,
    }


def run_cross_validation(
    raw_train: pd.DataFrame,
    y_train: pd.Series,
) -> tuple[pd.DataFrame, dict[str, list[dict]]]:
    splitter = StratifiedKFold(
        n_splits=N_SPLITS, shuffle=True, random_state=CV_RANDOM_STATE
    )
    fold_indices = list(splitter.split(raw_train, y_train))
    fold_results: dict[str, list[dict]] = {
        name: [] for name, _, _ in MODEL_VARIANTS
    }

    for fold_number, (train_indices, valid_indices) in enumerate(fold_indices, start=1):
        fold_raw_train = raw_train.iloc[train_indices].reset_index(drop=True)
        fold_raw_valid = raw_train.iloc[valid_indices].reset_index(drop=True)
        fold_y_train = y_train.iloc[train_indices].reset_index(drop=True)
        fold_y_valid = y_train.iloc[valid_indices].reset_index(drop=True)
        prepared: dict[str, tuple[pd.DataFrame, pd.DataFrame]] = {}

        for variant in PREPROCESSING_VARIANTS:
            prepared[variant] = prepare_features(
                fold_raw_train, fold_raw_valid, variant
            )

        for candidate_name, preprocessing, model_kind in MODEL_VARIANTS:
            X_fold_train, X_fold_valid = prepared[preprocessing]
            if model_kind in {"gaussian_binary", "bernoulli_binary"}:
                binary_columns = select_binary_columns(X_fold_train)
                X_model_train = X_fold_train[binary_columns]
                X_model_valid = X_fold_valid[binary_columns]
            else:
                X_model_train = X_fold_train
                X_model_valid = X_fold_valid

            if model_kind in {"multinomial", "complement"}:
                if (X_model_train.to_numpy() < 0).any() or (X_model_valid.to_numpy() < 0).any():
                    raise ValueError(f"{candidate_name} yêu cầu đặc trưng không âm")

            model = make_model(model_kind)
            start = time.perf_counter()
            model.fit(X_model_train, fold_y_train)
            fit_seconds = time.perf_counter() - start
            predictions = model.predict(X_model_valid)
            metrics = score_predictions(fold_y_valid, predictions)
            metrics.update(
                {
                    "candidate": candidate_name,
                    "fold": fold_number,
                    "train_rows": len(train_indices),
                    "validation_rows": len(valid_indices),
                    "n_features": X_model_train.shape[1],
                    "fit_seconds": fit_seconds,
                }
            )
            fold_results[candidate_name].append(metrics)

    fold_frame = pd.DataFrame(
        [result for fold_list in fold_results.values() for result in fold_list]
    )
    metric_columns = [
        "accuracy",
        "precision_macro",
        "recall_macro",
        "f1_macro",
        "f1_weighted",
        "fit_seconds",
    ]
    summary = (
        fold_frame.groupby("candidate")[metric_columns]
        .agg(["mean", "std"])
        .reset_index()
    )
    summary.columns = [
        "_".join(str(part) for part in column if part).rstrip("_")
        if isinstance(column, tuple)
        else column
        for column in summary.columns
    ]
    summary = summary.sort_values(
        ["f1_macro_mean", "accuracy_mean"], ascending=False
    ).reset_index(drop=True)
    return fold_frame, {"summary": summary, "fold_results": fold_results}


def evaluate_holdout(
    candidate_name: str,
    preprocessing: str,
    model_kind: str,
    raw_train: pd.DataFrame,
    raw_test: pd.DataFrame,
    y_train: pd.Series,
    y_test: pd.Series,
    results_dir: Path,
) -> dict:
    X_train, X_test = prepare_features(raw_train, raw_test, preprocessing)
    if model_kind in {"gaussian_binary", "bernoulli_binary"}:
        binary_columns = select_binary_columns(X_train)
        X_train = X_train[binary_columns]
        X_test = X_test[binary_columns]
    if model_kind in {"multinomial", "complement"}:
        if (X_train.to_numpy() < 0).any() or (X_test.to_numpy() < 0).any():
            raise ValueError(f"{candidate_name} yêu cầu đặc trưng không âm")

    model = make_model(model_kind)
    start = time.perf_counter()
    model.fit(X_train, y_train)
    fit_seconds = time.perf_counter() - start
    predictions = model.predict(X_test)
    metrics = score_predictions(y_test, predictions)
    matrix = confusion_matrix(y_test, predictions, labels=CLASS_LABELS)
    suffix = candidate_name.lower()
    report = classification_report(
        y_test,
        predictions,
        labels=CLASS_LABELS,
        target_names=CLASS_NAMES,
        digits=4,
        zero_division=0,
    )
    (results_dir / f"final_report_{suffix}.txt").write_text(
        f"Candidate: {candidate_name}\n"
        f"Fit seconds: {fit_seconds:.6f}\n"
        f"Feature count: {X_train.shape[1]}\n\n{report}",
        encoding="utf-8",
    )
    pd.DataFrame(
        matrix,
        index=[f"Actual_{name}" for name in CLASS_NAMES],
        columns=[f"Predicted_{name}" for name in CLASS_NAMES],
    ).to_csv(results_dir / f"final_confusion_matrix_{suffix}.csv", index_label="actual")
    display = ConfusionMatrixDisplay(matrix, display_labels=CLASS_NAMES)
    display.plot(cmap="Blues", values_format="d", colorbar=False)
    display.figure_.tight_layout()
    display.figure_.savefig(
        results_dir / f"final_confusion_matrix_{suffix}.png", dpi=160
    )
    plt.close(display.figure_)
    metrics.update(
        {
            "candidate": candidate_name,
            "train_rows": len(X_train),
            "test_rows": len(X_test),
            "n_features": X_train.shape[1],
            "fit_seconds": fit_seconds,
        }
    )
    return metrics


def main() -> None:
    processed = pd.read_csv(DATASET_ROOT / "processed_data.csv")
    y_all = processed["Salary_Class"]
    X_all = processed.drop(columns=["Salary_Class"])
    train_indices, test_indices = train_test_split(
        np.arange(len(y_all)),
        test_size=0.3,
        random_state=SPLIT_RANDOM_STATE,
        stratify=y_all,
    )
    raw_train = X_all.iloc[train_indices].reset_index(drop=True)
    raw_test = X_all.iloc[test_indices].reset_index(drop=True)
    y_train = y_all.iloc[train_indices].reset_index(drop=True)
    y_test = y_all.iloc[test_indices].reset_index(drop=True)

    saved_y_train = pd.read_csv(DATASET_ROOT / "7030" / "y_train70.csv")["Salary_Class"]
    saved_y_test = pd.read_csv(DATASET_ROOT / "7030" / "y_test30.csv")["Salary_Class"]
    if not y_train.equals(saved_y_train) or not y_test.equals(saved_y_test):
        raise ValueError("Recreated split does not match the existing 70:30 target files")

    saved_X_train = pd.read_csv(DATASET_ROOT / "7030" / "X_train70.csv")
    saved_X_test = pd.read_csv(DATASET_ROOT / "7030" / "X_test30.csv")
    check_train, check_test = prepare_features(raw_train, raw_test, "current")
    if not check_train.columns.equals(saved_X_train.columns) or not np.array_equal(
        check_train.to_numpy(), saved_X_train.to_numpy()
    ):
        raise ValueError("Recreated train features do not match the existing 70:30 files")
    if not check_test.columns.equals(saved_X_test.columns) or not np.array_equal(
        check_test.to_numpy(), saved_X_test.to_numpy()
    ):
        raise ValueError("Recreated test features do not match the existing 70:30 files")

    fold_metrics, cv_data = run_cross_validation(raw_train, y_train)
    cv_summary = cv_data["summary"]
    selected_name = str(cv_summary.iloc[0]["candidate"])
    selected_spec = next(
        spec for spec in MODEL_VARIANTS if spec[0] == selected_name
    )
    baseline_spec = MODEL_VARIANTS[0]

    RESULTS_ROOT.mkdir(parents=True, exist_ok=True)
    run_dir = RESULTS_ROOT / datetime.now().strftime("comparison_%Y%m%d_%H%M%S_%f")
    run_dir.mkdir()
    fold_metrics.to_csv(run_dir / "cv_fold_metrics.csv", index=False)
    cv_summary.to_csv(run_dir / "cv_summary.csv", index=False)

    final_specs = [baseline_spec]
    matched_feature_controls = [
        next(spec for spec in MODEL_VARIANTS if spec[0] == "GaussianNB_binary_only"),
        next(spec for spec in MODEL_VARIANTS if spec[0] == "BernoulliNB_binary_only"),
    ]
    for spec in [*matched_feature_controls, selected_spec]:
        if spec[0] not in {existing[0] for existing in final_specs}:
            final_specs.append(spec)
    final_results = [
        evaluate_holdout(
            candidate_name=name,
            preprocessing=preprocessing,
            model_kind=model_kind,
            raw_train=raw_train,
            raw_test=raw_test,
            y_train=y_train,
            y_test=y_test,
            results_dir=run_dir,
        )
        for name, preprocessing, model_kind in final_specs
    ]
    pd.DataFrame(final_results).to_csv(run_dir / "final_test_summary.csv", index=False)

    (run_dir / "run_info.txt").write_text(
        "\n".join(
            [
                "Fixed dataset target: Salary_Class from processed_data.csv; no target recomputation in this experiment.",
                "Outer split: the pre-existing 70:30 membership, verified by train_test_split(test_size=0.3, random_state=42, stratify=y).",
                f"Internal validation: {N_SPLITS}-fold StratifiedKFold(shuffle=True, random_state={CV_RANDOM_STATE}); same fold membership for every candidate.",
                "Selection metric: mean cross-validated macro F1; accuracy used only as tie-breaker.",
                f"Selected candidate: {selected_name}.",
                "After CV selection, the holdout test was evaluated for the pre-registered current GaussianNB baseline, matched-feature GaussianNB/BernoulliNB controls, and the selected candidate (duplicates removed).",
                "The current processed_data already contains encodings and Salary_Class thresholds computed before the split in shared preprocessing; this inherited leakage cannot be removed while holding the existing target fixed.",
                "All new imputers and RemoteWork/ordinal encodings in this comparison were fit on each CV training fold or the full outer training split only.",
                "NB estimators use scikit-learn defaults; no classifier random_state is used because these estimators are deterministic.",
                f"Python: {platform.python_version()}",
                f"scikit-learn: {sklearn.__version__}",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    print("CV summary (sorted by macro F1):")
    print(cv_summary.to_string(index=False, float_format=lambda value: f"{value:.6f}"))
    print("\nFinal holdout results:")
    print(pd.DataFrame(final_results).to_string(index=False, float_format=lambda value: f"{value:.6f}"))
    print(f"\nExperiment outputs: {run_dir.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
