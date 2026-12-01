from __future__ import annotations

import sys
import unittest
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from encode_cols_13_24 import (  # noqa: E402
    ENCODED_COLUMNS,
    MULTI_SELECT_COLUMNS,
    SINGLE_SELECT_COLUMNS,
    TARGET_COLUMN,
    UnknownCategoryError,
    build_source_catalog,
    normalize_alias_mapping,
    transform_frame,
    validate_encoded_output,
    validate_mapping,
)
from normalize_cols_13_24 import (  # noqa: E402
    documented_salary_filter,
    transform_multiselect,
    validate_normalized_output,
)
from numeric_scaler import TrainingOnlyNumericScaler  # noqa: E402


def minimal_mapping() -> dict[str, Any]:
    return {
        "version": 1,
        "aliases": {
            column: {} for column in MULTI_SELECT_COLUMNS + SINGLE_SELECT_COLUMNS
        },
        "display_labels": {
            column: {} for column in MULTI_SELECT_COLUMNS + SINGLE_SELECT_COLUMNS
        },
    }


def reference_frame() -> pd.DataFrame:
    values = {}
    for column in MULTI_SELECT_COLUMNS:
        values[column] = ["Common;Rare"]
    for column in SINGLE_SELECT_COLUMNS:
        values[column] = ["Yes"]
    return pd.DataFrame(values)


def input_frame() -> pd.DataFrame:
    values: dict[str, list[object]] = {}
    for column in MULTI_SELECT_COLUMNS:
        values[column] = ["Common;Rare", "", np.nan]
    for column in SINGLE_SELECT_COLUMNS:
        values[column] = ["Yes", "Unknown", np.nan]
    values[TARGET_COLUMN] = [30_000.0, 60_000.0, 90_000.0]
    values["Age"] = ["untouched-1", "untouched-2", "untouched-3"]
    return pd.DataFrame(values, index=[10, 4, 25])


class EncodingTests(unittest.TestCase):
    def setUp(self) -> None:
        self.mapping = minimal_mapping()
        self.reference = reference_frame()
        self.catalog = build_source_catalog(self.reference, self.mapping["aliases"])
        self.categories = validate_mapping(self.catalog, self.mapping)
        self.schema = {
            "categories": {
                column: self.categories[column]["categories"]
                for column in MULTI_SELECT_COLUMNS + SINGLE_SELECT_COLUMNS
            },
            "feature_names_by_column": {
                column: self.categories[column]["feature_names"]
                for column in MULTI_SELECT_COLUMNS + SINGLE_SELECT_COLUMNS
            },
            "feature_names": [
                name
                for column in MULTI_SELECT_COLUMNS + SINGLE_SELECT_COLUMNS
                for name in self.categories[column]["feature_names"]
            ],
        }

    def test_scope_row_order_and_numeric_output(self) -> None:
        source = input_frame()
        encoded = transform_frame(source, self.schema, self.catalog, self.mapping)
        validate_encoded_output(source, encoded, self.schema)

        self.assertEqual(len(encoded), len(source))
        self.assertListEqual(encoded.index.tolist(), source.index.tolist())
        self.assertNotIn("Age", encoded.columns)
        self.assertListEqual(
            encoded.columns.tolist(), self.schema["feature_names"] + [TARGET_COLUMN]
        )
        self.assertTrue(all(pd.api.types.is_numeric_dtype(dtype) for dtype in encoded.dtypes))
        self.assertTrue(pd.api.types.is_numeric_dtype(encoded[TARGET_COLUMN].dtype))

    def test_empty_list_is_zero_but_missing_remains_nan(self) -> None:
        source = input_frame()
        encoded = transform_frame(source, self.schema, self.catalog, self.mapping)
        column = MULTI_SELECT_COLUMNS[0]
        names = self.schema["feature_names_by_column"][column]

        self.assertTrue((encoded.loc[4, names] == 0).all())
        self.assertTrue(encoded.loc[25, names].isna().all())

    def test_rare_category_is_preserved_as_its_own_feature(self) -> None:
        source = input_frame()
        encoded = transform_frame(source, self.schema, self.catalog, self.mapping)
        column = MULTI_SELECT_COLUMNS[0]
        categories = self.schema["categories"][column]
        rare_feature = self.schema["feature_names_by_column"][column][categories.index("Rare")]

        self.assertEqual(encoded.loc[10, rare_feature], 1.0)
        self.assertEqual(encoded.loc[4, rare_feature], 0.0)

    def test_unknown_category_fails_without_silent_loss(self) -> None:
        source = input_frame()
        source.loc[10, MULTI_SELECT_COLUMNS[0]] = "Common;Unseen Tool"

        with self.assertRaisesRegex(UnknownCategoryError, "Unseen Tool"):
            transform_frame(source, self.schema, self.catalog, self.mapping)

    def test_alias_keys_are_normalized_consistently(self) -> None:
        mapping = minimal_mapping()
        mapping["aliases"][MULTI_SELECT_COLUMNS[0]] = {"  Common Alias  ": "Common"}
        normalized = normalize_alias_mapping(mapping)
        self.assertEqual(
            normalized["aliases"][MULTI_SELECT_COLUMNS[0]]["common alias"], "Common"
        )

    def test_single_choice_unknown_is_explicit_category(self) -> None:
        source = input_frame()
        encoded = transform_frame(source, self.schema, self.catalog, self.mapping)
        column = SINGLE_SELECT_COLUMNS[0]
        categories = self.schema["categories"][column]
        unknown_feature = self.schema["feature_names_by_column"][column][categories.index("Unknown")]

        self.assertEqual(encoded.loc[4, unknown_feature], 1.0)
        self.assertTrue(encoded.loc[25, self.schema["feature_names_by_column"][column]].isna().all())


class NormalizationTests(unittest.TestCase):
    def test_normalization_preserves_non_pvta_columns_and_retained_row_order(self) -> None:
        source = pd.DataFrame(
            {
                "Age": ["A", "B", "C"],
                TARGET_COLUMN: [3_000.0, 1_000_001.0, 10_000.0],
                MULTI_SELECT_COLUMNS[0]: ["Common", "Common", "Rare"],
            },
            index=[8, 2, 15],
        )
        keep, _, _ = documented_salary_filter(source[TARGET_COLUMN])
        output = source.loc[keep].copy()
        validate_normalized_output(source, output, keep)
        self.assertListEqual(output.index.tolist(), [8, 15])

        changed_out_of_scope = output.copy()
        changed_out_of_scope.loc[8, "Age"] = "changed"
        with self.assertRaises(AssertionError):
            validate_normalized_output(source, changed_out_of_scope, keep)

    def test_whitespace_and_full_width_delimiter_are_normalized_idempotently(self) -> None:
        catalog = {"common": {"Common"}, "rare": {"Rare"}}
        changes: Counter[tuple[str, str, str, str]] = Counter()
        unresolved: dict[tuple[str, str, str, str], set[int]] = defaultdict(set)
        affected: dict[str, set[int]] = defaultdict(set)
        first = transform_multiselect(
            " Common ； Rare ",
            MULTI_SELECT_COLUMNS[0],
            catalog,
            {},
            {},
            0,
            changes,
            unresolved,
            affected,
        )
        second = transform_multiselect(
            first,
            MULTI_SELECT_COLUMNS[0],
            catalog,
            {},
            {},
            0,
            Counter(),
            defaultdict(set),
            defaultdict(set),
        )

        self.assertEqual(first, "Common;Rare")
        self.assertEqual(second, first)

    def test_duplicate_selection_is_removed_once(self) -> None:
        changes: Counter[tuple[str, str, str, str]] = Counter()
        affected: dict[str, set[int]] = defaultdict(set)
        result = transform_multiselect(
            "Common;Common",
            MULTI_SELECT_COLUMNS[0],
            {"common": {"Common"}},
            {},
            {},
            1,
            changes,
            defaultdict(set),
            affected,
        )

        self.assertEqual(result, "Common")
        self.assertEqual(affected[MULTI_SELECT_COLUMNS[0]], {1})

    def test_documented_salary_bounds_and_abnormal_values(self) -> None:
        salary = pd.Series([3_000, 1_000_000, 2_999, 1_000_001, 0, -1, "bad", np.nan])
        keep, outside, nonnumeric = documented_salary_filter(salary)

        self.assertEqual(keep.tolist(), [True, True, False, False, False, False, True, True])
        self.assertEqual(outside.tolist(), [False, False, True, True, True, True, False, False])
        self.assertEqual(nonnumeric.tolist(), [False, False, False, False, False, False, True, False])


class ScalerTests(unittest.TestCase):
    def test_fit_uses_training_values_and_transform_reuses_parameters(self) -> None:
        training = pd.DataFrame({"count_feature": [0.0, 2.0]})
        validation = pd.DataFrame({"count_feature": [1000.0]})
        scaler = TrainingOnlyNumericScaler(method="standard").fit(
            training, ["count_feature"]
        )
        transformed = scaler.transform(validation)

        self.assertEqual(scaler.parameters["count_feature"], (1.0, 1.0))
        self.assertEqual(transformed.loc[0, "count_feature"], 999.0)
        self.assertEqual(training["count_feature"].tolist(), [0.0, 2.0])

    def test_target_column_is_rejected(self) -> None:
        data = pd.DataFrame({TARGET_COLUMN: [10_000.0, 20_000.0]})
        with self.assertRaisesRegex(ValueError, "target source"):
            TrainingOnlyNumericScaler().fit(data, [TARGET_COLUMN])

    def test_training_nan_is_not_imputed_by_scaler(self) -> None:
        data = pd.DataFrame({"feature": [1.0, np.nan]})
        with self.assertRaisesRegex(ValueError, "contains NaN"):
            TrainingOnlyNumericScaler().fit(data, ["feature"])

    def test_log1p_rejects_out_of_domain_training_values(self) -> None:
        data = pd.DataFrame({"feature": [-1.0, 2.0]})
        scaler = TrainingOnlyNumericScaler(log1p_columns=("feature",))
        with self.assertRaisesRegex(ValueError, "greater than -1"):
            scaler.fit(data, ["feature"])

    def test_minmax_and_robust_scalers_use_training_statistics(self) -> None:
        training = pd.DataFrame({"feature": [0.0, 2.0, 100.0]})
        validation = pd.DataFrame({"feature": [200.0]})

        minmax = TrainingOnlyNumericScaler(method="minmax").fit(training, ["feature"])
        robust = TrainingOnlyNumericScaler(method="robust").fit(training, ["feature"])

        self.assertEqual(minmax.parameters["feature"], (0.0, 100.0))
        self.assertEqual(robust.parameters["feature"], (2.0, 50.0))
        self.assertEqual(minmax.transform(validation).iloc[0, 0], 2.0)
        self.assertEqual(robust.transform(validation).iloc[0, 0], 3.96)

    def test_constant_column_and_transform_nan_are_supported(self) -> None:
        training = pd.DataFrame({"constant": [5.0, 5.0]})
        validation = pd.DataFrame({"constant": [5.0, np.nan]})
        scaler = TrainingOnlyNumericScaler(method="robust").fit(training, ["constant"])
        transformed = scaler.transform(validation)

        self.assertEqual(transformed.iloc[0, 0], 0.0)
        self.assertTrue(np.isnan(transformed.iloc[1, 0]))


if __name__ == "__main__":
    unittest.main()