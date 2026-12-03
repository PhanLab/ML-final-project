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
from sklearn.naive_bayes import GaussianNB


PROJECT_ROOT = Path(__file__).resolve().parents[4]
DATASET_ROOT = PROJECT_ROOT / "src" / "datasets"
RESULTS_ROOT = PROJECT_ROOT / "src" / "results" / "PVTA" / "naive_bayes"
CLASS_LABELS = [0, 1, 2]
CLASS_NAMES = ["Thấp", "Trung bình", "Cao"]
EXPERIMENTS = [
    ("6040", 60, 40),
    ("7030", 70, 30),
    ("8020", 80, 20),
]


def load_experiment(folder_name: str, train_percent: int, test_percent: int):
    folder = DATASET_ROOT / folder_name
    X_train = pd.read_csv(folder / f"X_train{train_percent}.csv")
    X_test = pd.read_csv(folder / f"X_test{test_percent}.csv")
    y_train_frame = pd.read_csv(folder / f"y_train{train_percent}.csv")
    y_test_frame = pd.read_csv(folder / f"y_test{test_percent}.csv")

    if list(y_train_frame.columns) != ["Salary_Class"]:
        raise ValueError(f"Nhãn train không đúng định dạng tại {folder}")
    if list(y_test_frame.columns) != ["Salary_Class"]:
        raise ValueError(f"Nhãn test không đúng định dạng tại {folder}")
    if len(X_train) != len(y_train_frame) or len(X_test) != len(y_test_frame):
        raise ValueError(f"Số dòng X và y không khớp tại {folder}")
    if X_train.shape[1] != X_test.shape[1]:
        raise ValueError(f"Số đặc trưng train-test không khớp tại {folder}")
    if not X_train.columns.equals(X_test.columns):
        raise ValueError(f"Tên hoặc thứ tự đặc trưng train-test không khớp tại {folder}")
    if not all(pd.api.types.is_numeric_dtype(dtype) for dtype in X_train.dtypes):
        raise TypeError(f"Có đặc trưng train không phải kiểu số tại {folder}")
    if not all(pd.api.types.is_numeric_dtype(dtype) for dtype in X_test.dtypes):
        raise TypeError(f"Có đặc trưng test không phải kiểu số tại {folder}")
    if X_train.isna().any().any() or X_test.isna().any().any():
        raise ValueError(f"Có giá trị thiếu trong X tại {folder}")
    if not np.isfinite(X_train.to_numpy(dtype=float)).all():
        raise ValueError(f"Có giá trị vô hạn trong X_train tại {folder}")
    if not np.isfinite(X_test.to_numpy(dtype=float)).all():
        raise ValueError(f"Có giá trị vô hạn trong X_test tại {folder}")

    y_train = y_train_frame["Salary_Class"]
    y_test = y_test_frame["Salary_Class"]
    if not set(y_train.unique()).issubset(CLASS_LABELS):
        raise ValueError(f"y_train chứa nhãn ngoài 0, 1, 2 tại {folder}")
    if not set(y_test.unique()).issubset(CLASS_LABELS):
        raise ValueError(f"y_test chứa nhãn ngoài 0, 1, 2 tại {folder}")
    if set(y_train.unique()) != set(CLASS_LABELS):
        raise ValueError(f"y_train không có đủ ba lớp tại {folder}")

    return X_train, X_test, y_train, y_test


def run_experiment(
    folder_name: str,
    train_percent: int,
    test_percent: int,
    results_dir: Path,
) -> dict:
    X_train, X_test, y_train, y_test = load_experiment(
        folder_name, train_percent, test_percent
    )

    model = GaussianNB()
    start = time.perf_counter()
    model.fit(X_train, y_train)
    train_seconds = time.perf_counter() - start

    start = time.perf_counter()
    y_pred = model.predict(X_test)
    predict_seconds = time.perf_counter() - start

    precision_macro, recall_macro, f1_macro, _ = precision_recall_fscore_support(
        y_test, y_pred, labels=CLASS_LABELS, average="macro", zero_division=0
    )
    precision_weighted, recall_weighted, f1_weighted, _ = (
        precision_recall_fscore_support(
            y_test, y_pred, labels=CLASS_LABELS, average="weighted", zero_division=0
        )
    )
    report = classification_report(
        y_test,
        y_pred,
        labels=CLASS_LABELS,
        target_names=CLASS_NAMES,
        digits=4,
        zero_division=0,
    )
    matrix = confusion_matrix(y_test, y_pred, labels=CLASS_LABELS)
    suffix = f"{train_percent}_{test_percent}"

    report_text = (
        f"GaussianNB | Train {train_percent}% / Test {test_percent}%\n"
        f"Số dòng train: {len(X_train)}; số dòng test: {len(X_test)}; "
        f"số đặc trưng: {X_train.shape[1]}\n"
        f"Thời gian huấn luyện (giây): {train_seconds:.6f}\n"
        f"Thời gian dự đoán (giây): {predict_seconds:.6f}\n\n"
        f"{report}"
    )
    (results_dir / f"classification_report_{suffix}.txt").write_text(
        report_text, encoding="utf-8"
    )
    pd.DataFrame(
        matrix,
        index=[f"Actual_{name}" for name in CLASS_NAMES],
        columns=[f"Predicted_{name}" for name in CLASS_NAMES],
    ).to_csv(results_dir / f"confusion_matrix_{suffix}.csv", index_label="actual")

    display = ConfusionMatrixDisplay(
        confusion_matrix=matrix,
        display_labels=CLASS_NAMES,
    )
    display.plot(cmap="Blues", values_format="d", colorbar=False)
    display.ax_.set_title(f"Confusion matrix | Train {train_percent}% / Test {test_percent}%")
    display.ax_.set_xlabel("Predicted class")
    display.ax_.set_ylabel("Actual class")
    display.figure_.tight_layout()
    display.figure_.savefig(
        results_dir / f"confusion_matrix_{suffix}.png", dpi=160
    )
    plt.close(display.figure_)

    return {
        "train_test_ratio": f"{train_percent}:{test_percent}",
        "train_rows": len(X_train),
        "test_rows": len(X_test),
        "n_features": X_train.shape[1],
        "accuracy": accuracy_score(y_test, y_pred),
        "precision_macro": precision_macro,
        "recall_macro": recall_macro,
        "f1_macro": f1_macro,
        "precision_weighted": precision_weighted,
        "recall_weighted": recall_weighted,
        "f1_weighted": f1_weighted,
        "train_seconds": train_seconds,
        "predict_seconds": predict_seconds,
    }


def main() -> None:
    RESULTS_ROOT.mkdir(parents=True, exist_ok=True)
    run_dir = RESULTS_ROOT / datetime.now().strftime("run_%Y%m%d_%H%M%S_%f")
    run_dir.mkdir()
    results = [
        run_experiment(folder, train_percent, test_percent, run_dir)
        for folder, train_percent, test_percent in EXPERIMENTS
    ]
    summary = pd.DataFrame(results)
    summary.to_csv(run_dir / "metrics_summary.csv", index=False)
    (run_dir / "run_info.txt").write_text(
        "\n".join(
            [
                "Classifier: sklearn.naive_bayes.GaussianNB",
                "Parameters: priors=None, var_smoothing=1e-9 (scikit-learn defaults)",
                "Classifier random_state: not applicable; GaussianNB is deterministic.",
                "Input splits: existing CSV files; this run did not split or resample data.",
                "Split seed provenance: read-only reconstruction with random_state=42 and stratify=y exactly reproduces X and y for all three saved ratios; "
                "the tracked 6_train_test.py directly documents/generates only 70:30, so historical generator code for 60:40 and 80:20 is not present.",
                "Feature scaling: none.",
                "Feature selection: none.",
                "Test-set tuning: none.",
                f"Python: {platform.python_version()}",
                f"scikit-learn: {sklearn.__version__}",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    print(summary.to_string(index=False, float_format=lambda value: f"{value:.6f}"))
    print(f"\nKết quả đã lưu tại: {run_dir.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()