"""Training-only numeric scaling utilities for the second-pass pipeline."""

from __future__ import annotations

from typing import Literal

import numpy as np
import pandas as pd
from pandas.api.types import is_numeric_dtype


ScalerMethod = Literal["standard", "minmax", "robust"]
TARGET_SOURCE_COLUMN = "ConvertedCompYearly"


class TrainingOnlyNumericScaler:
    """Fit scaling parameters on training features, then reuse them on other splits.

    `ConvertedCompYearly` is deliberately rejected: it is the source for TA's
    target labels, not a predictor. Missing values are not imputed by this class.
    """

    def __init__(
        self,
        method: ScalerMethod = "robust",
        log1p_columns: tuple[str, ...] = (),
    ) -> None:
        if method not in {"standard", "minmax", "robust"}:
            raise ValueError(f"Unsupported scaler method: {method}")
        self.method = method
        self.log1p_columns = tuple(log1p_columns)
        self.columns: tuple[str, ...] = ()
        self.parameters: dict[str, tuple[float, float]] = {}
        self._is_fitted = False

    def fit(
        self,
        training_features: pd.DataFrame,
        numeric_columns: list[str] | tuple[str, ...],
    ) -> TrainingOnlyNumericScaler:
        """Fit exclusively on X_train; do not pass validation/test data here."""
        columns = tuple(numeric_columns)
        if len(columns) != len(set(columns)):
            raise ValueError("numeric_columns contains duplicate names")
        if TARGET_SOURCE_COLUMN in columns:
            raise ValueError(
                f"{TARGET_SOURCE_COLUMN} is a target source and must not be scaled as a predictor"
            )
        if not set(self.log1p_columns).issubset(columns):
            raise ValueError("Every log1p column must also be selected for scaling")

        missing_columns = [column for column in columns if column not in training_features]
        if missing_columns:
            raise ValueError(f"Training data is missing columns: {missing_columns}")

        self.columns = columns
        self.parameters = {}
        for column in columns:
            series = training_features[column]
            if not is_numeric_dtype(series.dtype):
                raise TypeError(f"Training feature {column} is not numeric: {series.dtype}")
            if series.isna().any():
                raise ValueError(
                    f"{column} contains NaN. Imputation is owned by TA; fit the scaler "
                    "after that step using training rows only."
                )

            values = series.to_numpy(dtype=np.float64)
            if not np.isfinite(values).all():
                raise ValueError(f"{column} contains infinite values")
            if column in self.log1p_columns:
                if (values <= -1).any():
                    raise ValueError(f"log1p requires values greater than -1 in {column}")
                values = np.log1p(values)

            if self.method == "standard":
                center = float(values.mean())
                scale = float(values.std(ddof=0))
            elif self.method == "minmax":
                center = float(values.min())
                scale = float(values.max() - values.min())
            else:
                q1, median, q3 = np.quantile(values, [0.25, 0.5, 0.75])
                center = float(median)
                scale = float(q3 - q1)

            self.parameters[column] = (center, scale if scale != 0 else 1.0)

        self._is_fitted = True
        return self

    def transform(self, features: pd.DataFrame) -> pd.DataFrame:
        """Apply stored training parameters; preserve NaNs for TA's imputer."""
        if not self._is_fitted:
            raise RuntimeError("Call fit(training_features, ...) before transform().")

        missing_columns = [column for column in self.columns if column not in features]
        if missing_columns:
            raise ValueError(f"Input data is missing fitted columns: {missing_columns}")

        transformed = features.copy()
        for column in self.columns:
            series = transformed[column]
            if not is_numeric_dtype(series.dtype):
                raise TypeError(f"Feature {column} is not numeric: {series.dtype}")

            values = series.to_numpy(dtype=np.float64, na_value=np.nan)
            finite_or_missing = np.isfinite(values) | np.isnan(values)
            if not finite_or_missing.all():
                raise ValueError(f"{column} contains infinite values")
            if column in self.log1p_columns:
                observed = values[~np.isnan(values)]
                if (observed <= -1).any():
                    raise ValueError(f"log1p requires values greater than -1 in {column}")
                values = np.log1p(values)

            center, scale = self.parameters[column]
            transformed[column] = (values - center) / scale

        return transformed


def summarize_converted_comp_yearly(series: pd.Series) -> dict[str, float | int]:
    """Return descriptive statistics without scaling or changing the input."""
    values = pd.to_numeric(series, errors="raise")
    observed = values.dropna()
    if observed.empty:
        raise ValueError(f"{TARGET_SOURCE_COLUMN} has no observed numeric values")
    quantiles = observed.quantile([0.25, 0.5, 0.75, 0.9, 0.95, 0.99])
    return {
        "count": int(observed.size),
        "missing": int(values.isna().sum()),
        "min": float(observed.min()),
        "q1": float(quantiles.loc[0.25]),
        "median": float(quantiles.loc[0.5]),
        "mean": float(observed.mean()),
        "q3": float(quantiles.loc[0.75]),
        "p90": float(quantiles.loc[0.9]),
        "p95": float(quantiles.loc[0.95]),
        "p99": float(quantiles.loc[0.99]),
        "max": float(observed.max()),
        "negative_count": int((observed < 0).sum()),
        "zero_count": int((observed == 0).sum()),
        "above_documented_max_count": int((observed > 1_000_000).sum()),
    }