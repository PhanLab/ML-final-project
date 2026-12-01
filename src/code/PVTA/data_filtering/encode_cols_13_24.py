"""Encode PVTA's columns 13-24 without modifying the input dataset."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import unicodedata
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from pandas.api.types import is_numeric_dtype


MULTI_SELECT_COLUMNS = [
    "LanguageHaveWorkedWith",
    "DatabaseHaveWorkedWith",
    "PlatformHaveWorkedWith",
    "WebframeHaveWorkedWith",
    "DevEnvsHaveWorkedWith",
    "OpSysPersonal use",
    "OpSysProfessional use",
    "OfficeStackAsyncHaveWorkedWith",
    "AIModelsHaveWorkedWith",
]
SINGLE_SELECT_COLUMNS = ["AISelect", "AIAgents"]
TARGET_COLUMN = "ConvertedCompYearly"
ENCODED_COLUMNS = MULTI_SELECT_COLUMNS + SINGLE_SELECT_COLUMNS + [TARGET_COLUMN]

PROJECT_ROOT = Path(__file__).resolve().parents[4]
DEFAULT_INPUT = PROJECT_ROOT / "src/datasets/filtered_data.csv"
DEFAULT_REFERENCE = PROJECT_ROOT / "src/datasets/results.csv"
DEFAULT_MAPPING = Path(__file__).with_name("value_mappings_13_24.json")
DEFAULT_OUTPUT = PROJECT_ROOT / "src/datasets/encoded_cols_13_24.csv"
DEFAULT_SCHEMA = PROJECT_ROOT / "src/datasets/encoding_schema_13_24.json"


class UnknownCategoryError(ValueError):
    """Raised when input contains categories outside the fixed schema."""


def normalize_text(value: str) -> str:
    value = unicodedata.normalize("NFKC", value).replace("\u200b", "")
    return re.sub(r"\s+", " ", value).strip()


def normalize_key(value: str) -> str:
    return normalize_text(value).casefold()


def normalize_alias_mapping(mapping: dict[str, Any]) -> dict[str, Any]:
    if mapping.get("version") != 1:
        raise ValueError("Unsupported or missing value-mapping version")
    normalized = dict(mapping)
    categorical_columns = set(MULTI_SELECT_COLUMNS + SINGLE_SELECT_COLUMNS)
    normalized_aliases: dict[str, dict[str, str]] = {}
    for section_name in ("aliases", "display_labels"):
        section = mapping.get(section_name)
        if not isinstance(section, dict):
            raise ValueError(f"Mapping section {section_name!r} must be an object")
        unknown_columns = set(section) - categorical_columns
        if unknown_columns:
            raise ValueError(f"Unknown columns in {section_name}: {sorted(unknown_columns)}")

    for column in MULTI_SELECT_COLUMNS + SINGLE_SELECT_COLUMNS:
        column_aliases = mapping.get("aliases", {}).get(column, {})
        if not isinstance(column_aliases, dict) or not all(
            isinstance(alias, str) and isinstance(target, str)
            for alias, target in column_aliases.items()
        ):
            raise ValueError(f"Aliases for {column} must be string-to-string mappings")
        normalized_column_aliases: dict[str, str] = {}
        for alias, target in column_aliases.items():
            key = normalize_key(alias)
            previous = normalized_column_aliases.get(key)
            if previous is not None and previous != target:
                raise ValueError(f"Conflicting aliases normalize to the same key in {column}")
            normalized_column_aliases[key] = target
        normalized_aliases[column] = normalized_column_aliases

        column_display = mapping.get("display_labels", {}).get(column, {})
        if not isinstance(column_display, dict) or not all(
            isinstance(source, str) and isinstance(display, str)
            for source, display in column_display.items()
        ):
            raise ValueError(f"Display labels for {column} must be string-to-string mappings")
    normalized["aliases"] = normalized_aliases
    return normalized


def display_label(
    column: str,
    value: str,
    aliases: dict[str, str],
    display_labels: dict[str, str],
    catalog: dict[str, set[str]],
) -> str | None:
    """Map a source label or its approved short label to the fixed display label."""
    cleaned = normalize_text(value)
    reverse_display = {short: source for source, short in display_labels.items()}
    if cleaned in reverse_display:
        return display_labels.get(reverse_display[cleaned], reverse_display[cleaned])

    key = normalize_key(cleaned)
    if column in SINGLE_SELECT_COLUMNS and key == "unknown":
        return "Unknown"
    if key in aliases:
        canonical = aliases[key]
        return display_labels.get(canonical, canonical)

    candidates = catalog.get(key, set())
    if len(candidates) != 1:
        return None
    canonical = next(iter(candidates))
    return display_labels.get(canonical, canonical)


def build_source_catalog(
    reference: pd.DataFrame,
    aliases: dict[str, dict[str, str]],
) -> dict[str, dict[str, set[str]]]:
    catalog: dict[str, dict[str, set[str]]] = {}
    for column in MULTI_SELECT_COLUMNS + SINGLE_SELECT_COLUMNS:
        values_by_key: dict[str, set[str]] = {}
        is_multi = column in MULTI_SELECT_COLUMNS
        for value in reference[column].dropna().astype(str):
            source_values = value.split(";") if is_multi else [value]
            for source_value in source_values:
                canonical = normalize_text(source_value)
                if not canonical:
                    continue
                canonical = aliases[column].get(normalize_key(canonical), canonical)
                values_by_key.setdefault(normalize_key(canonical), set()).add(canonical)
        catalog[column] = values_by_key
    return catalog


def slugify(value: str) -> str:
    special = {"C": "c_lang", "C#": "c_sharp", "C++": "cpp"}
    if value in special:
        return special[value]
    value = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", value)
    value = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", value)
    ascii_value = (
        unicodedata.normalize("NFKD", value)
        .encode("ascii", "ignore")
        .decode("ascii")
        .lower()
    )
    slug = re.sub(r"[^a-z0-9]+", "_", ascii_value).strip("_")
    return slug or "value"


def feature_names_for_categories(column: str, categories: list[str]) -> list[str]:
    prefix = slugify(column)
    slugs = [slugify(category) for category in categories]
    slug_counts = {slug: slugs.count(slug) for slug in set(slugs)}
    names = []
    for category, slug in zip(categories, slugs):
        if slug_counts[slug] > 1:
            suffix = hashlib.sha1(category.encode("utf-8")).hexdigest()[:8]
            slug = f"{slug}_{suffix}"
        names.append(f"{prefix}__{slug}")
    return names


def validate_mapping(
    catalog: dict[str, dict[str, set[str]]],
    mapping: dict[str, Any],
) -> dict[str, dict[str, list[str]]]:
    display_labels = mapping.get("display_labels", {})
    aliases = mapping.get("aliases", {})
    categories_by_column: dict[str, dict[str, list[str]]] = {}

    for column in MULTI_SELECT_COLUMNS + SINGLE_SELECT_COLUMNS:
        source_labels = {
            label for labels in catalog[column].values() for label in labels
        }
        if column in SINGLE_SELECT_COLUMNS:
            source_labels.add("Unknown")

        column_aliases = aliases.get(column, {})
        column_display = display_labels.get(column, {})
        for target in column_aliases.values():
            if target not in source_labels:
                raise ValueError(f"Alias target {target!r} is not in the source catalog for {column}")
        for source in column_display:
            if source not in source_labels:
                raise ValueError(f"Display mapping source {source!r} is not in {column}")

        output_to_source: dict[str, str] = {}
        for source in source_labels:
            output_label = column_display.get(source, source)
            previous = output_to_source.get(output_label)
            if previous is not None and previous != source:
                raise ValueError(
                    f"Mapping merges distinct values in {column}: "
                    f"{previous!r} and {source!r} -> {output_label!r}"
                )
            output_to_source[output_label] = source

        categories = sorted(output_to_source, key=lambda value: (value.casefold(), value))
        categories_by_column[column] = {
            "categories": categories,
            "feature_names": feature_names_for_categories(column, categories),
        }

    all_feature_names = [
        name
        for column in MULTI_SELECT_COLUMNS + SINGLE_SELECT_COLUMNS
        for name in categories_by_column[column]["feature_names"]
    ]
    if len(all_feature_names) != len(set(all_feature_names)):
        raise ValueError("Generated feature names are not unique")
    return categories_by_column


def load_or_build_schema(
    schema_path: Path,
    reference: pd.DataFrame,
    mapping: dict[str, Any],
    mapping_bytes: bytes,
    rebuild: bool,
) -> dict[str, Any]:
    mapping_sha256 = hashlib.sha256(mapping_bytes).hexdigest()
    if schema_path.exists() and not rebuild:
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        if schema.get("schema_version") != 1:
            raise ValueError("Unsupported encoding schema version")
        if schema.get("mapping_sha256") != mapping_sha256:
            raise ValueError(
                "The mapping file changed after this schema was created. "
                "Review the changes and rerun with --rebuild-schema intentionally."
            )
        feature_names = schema.get("feature_names", [])
        if len(feature_names) != len(set(feature_names)):
            raise ValueError("Stored schema contains duplicate feature names")
        return schema

    catalog = build_source_catalog(reference, mapping.get("aliases", {}))
    categories = validate_mapping(catalog, mapping)
    feature_names = [
        name
        for column in MULTI_SELECT_COLUMNS + SINGLE_SELECT_COLUMNS
        for name in categories[column]["feature_names"]
    ]
    return {
        "schema_version": 1,
        "mapping_version": mapping["version"],
        "mapping_sha256": mapping_sha256,
        "multi_select_columns": MULTI_SELECT_COLUMNS,
        "single_select_columns": SINGLE_SELECT_COLUMNS,
        "target_source_column": TARGET_COLUMN,
        "categories": {
            column: categories[column]["categories"]
            for column in MULTI_SELECT_COLUMNS + SINGLE_SELECT_COLUMNS
        },
        "feature_names_by_column": {
            column: categories[column]["feature_names"]
            for column in MULTI_SELECT_COLUMNS + SINGLE_SELECT_COLUMNS
        },
        "feature_names": feature_names,
        "empty_list_policy": "all_zero",
        "missing_policy": "preserve_nan",
        "unknown_category_policy": "error_and_review",
    }


def normalize_input_category(
    column: str,
    value: str,
    catalog: dict[str, dict[str, set[str]]],
    mapping: dict[str, Any],
) -> str | None:
    return display_label(
        column,
        value,
        mapping.get("aliases", {}).get(column, {}),
        mapping.get("display_labels", {}).get(column, {}),
        catalog[column],
    )


def transform_frame(
    data: pd.DataFrame,
    schema: dict[str, Any],
    catalog: dict[str, dict[str, set[str]]],
    mapping: dict[str, Any],
) -> pd.DataFrame:
    missing_columns = [column for column in ENCODED_COLUMNS if column not in data.columns]
    if missing_columns:
        raise ValueError(f"Input is missing required columns: {missing_columns}")

    row_count = len(data)
    encoded_values: dict[str, np.ndarray] = {}
    unknown_values: dict[str, set[str]] = {}

    for column in MULTI_SELECT_COLUMNS:
        categories = schema["categories"][column]
        names = schema["feature_names_by_column"][column]
        category_index = {category: index for index, category in enumerate(categories)}
        matrix = np.zeros((row_count, len(categories)), dtype=np.float32)
        missing_mask = data[column].isna().to_numpy()
        matrix[missing_mask, :] = np.nan

        for row_number, value in enumerate(data[column].tolist()):
            if missing_mask[row_number]:
                continue
            tokens = [normalize_text(token) for token in unicodedata.normalize("NFKC", str(value)).split(";")]
            for token in filter(None, tokens):
                category = normalize_input_category(column, token, catalog, mapping)
                if category not in category_index:
                    unknown_values.setdefault(column, set()).add(token)
                    continue
                matrix[row_number, category_index[category]] = 1.0

        for index, name in enumerate(names):
            encoded_values[name] = matrix[:, index]

    for column in SINGLE_SELECT_COLUMNS:
        categories = schema["categories"][column]
        names = schema["feature_names_by_column"][column]
        category_index = {category: index for index, category in enumerate(categories)}
        matrix = np.zeros((row_count, len(categories)), dtype=np.float32)
        missing_mask = data[column].isna().to_numpy()
        matrix[missing_mask, :] = np.nan

        for row_number, value in enumerate(data[column].tolist()):
            if missing_mask[row_number]:
                continue
            category = normalize_input_category(column, str(value), catalog, mapping)
            if category not in category_index:
                unknown_values.setdefault(column, set()).add(str(value))
                continue
            matrix[row_number, category_index[category]] = 1.0

        for index, name in enumerate(names):
            encoded_values[name] = matrix[:, index]

    if unknown_values:
        details = "; ".join(
            f"{column}: {sorted(values)}" for column, values in sorted(unknown_values.items())
        )
        raise UnknownCategoryError(
            "Unrecognized categories were not encoded or discarded. Review and add "
            f"an approved mapping first. {details}"
        )

    salary = pd.to_numeric(data[TARGET_COLUMN], errors="raise").to_numpy(dtype=np.float64)
    result = pd.DataFrame(encoded_values, index=data.index)
    result[TARGET_COLUMN] = salary
    return result


def validate_encoded_output(
    source: pd.DataFrame,
    encoded: pd.DataFrame,
    schema: dict[str, Any],
) -> None:
    if len(source) != len(encoded):
        raise AssertionError(f"Row count changed: {len(source)} -> {len(encoded)}")
    if not source.index.equals(encoded.index):
        raise AssertionError("Row order or index changed during encoding")
    if encoded.columns.duplicated().any():
        duplicates = encoded.columns[encoded.columns.duplicated()].tolist()
        raise AssertionError(f"Duplicate output feature names: {duplicates}")
    if list(encoded.columns) != schema["feature_names"] + [TARGET_COLUMN]:
        raise AssertionError("Output columns do not match the stored feature schema")
    if not all(is_numeric_dtype(dtype) for dtype in encoded.dtypes):
        raise AssertionError("Encoded output contains non-numeric data types")

    for column in MULTI_SELECT_COLUMNS + SINGLE_SELECT_COLUMNS:
        names = schema["feature_names_by_column"][column]
        values = encoded[names].to_numpy(dtype=np.float32)
        valid = (values == 0.0) | (values == 1.0) | np.isnan(values)
        if not valid.all():
            raise AssertionError(f"Non-binary value found in encoded group {column}")
        source_missing = source[column].isna().to_numpy()
        encoded_missing = np.isnan(values).all(axis=1)
        if not np.array_equal(source_missing, encoded_missing):
            raise AssertionError(f"Missing values were changed in encoded group {column}")

    if not is_numeric_dtype(encoded[TARGET_COLUMN].dtype):
        raise AssertionError(f"{TARGET_COLUMN} must remain numeric")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--reference", type=Path, default=DEFAULT_REFERENCE)
    parser.add_argument("--mapping", type=Path, default=DEFAULT_MAPPING)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--schema", type=Path, default=DEFAULT_SCHEMA)
    parser.add_argument(
        "--rebuild-schema",
        action="store_true",
        help="Rebuild the stored feature schema after explicitly reviewing mapping changes.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    input_path = args.input.resolve()
    reference_path = args.reference.resolve()
    mapping_path = args.mapping.resolve()
    output_path = args.output.resolve()
    schema_path = args.schema.resolve()
    protected_paths = {input_path, reference_path, mapping_path}
    if output_path in protected_paths or schema_path in protected_paths:
        raise ValueError("Output/schema paths must not overwrite input, reference, or mapping files.")
    if output_path == schema_path:
        raise ValueError("Encoded CSV and feature schema must use separate paths.")

    source = pd.read_csv(input_path, low_memory=False)
    mapping_bytes = mapping_path.read_bytes()
    mapping = normalize_alias_mapping(json.loads(mapping_bytes))
    encoding_policy = mapping.get("encoding", {})
    required_policy = {
        "multi_select": "multi_hot",
        "single_select": "one_hot",
        "ordinal_columns": [],
        "empty_list": "all_zero",
        "missing": "preserve_nan",
        "unknown_category": "error_and_review",
    }
    if encoding_policy != required_policy:
        raise ValueError(f"Unexpected or incomplete encoding policy: {encoding_policy}")

    reference = pd.read_csv(
        reference_path,
        usecols=MULTI_SELECT_COLUMNS + SINGLE_SELECT_COLUMNS,
        low_memory=False,
    )
    catalog = build_source_catalog(reference, mapping.get("aliases", {}))
    schema = load_or_build_schema(
        schema_path,
        reference,
        mapping,
        mapping_bytes,
        args.rebuild_schema,
    )
    encoded = transform_frame(source, schema, catalog, mapping)
    validate_encoded_output(source, encoded, schema)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    schema_path.parent.mkdir(parents=True, exist_ok=True)
    output = encoded.reset_index(drop=True)
    output.to_csv(output_path, index=False)
    if args.rebuild_schema or not schema_path.exists():
        schema_path.write_text(json.dumps(schema, indent=2) + "\n", encoding="utf-8")

    predictor_count = len(schema["feature_names"])
    print(f"Rows before/after: {len(source)} / {len(output)}")
    print(f"Encoded predictor features: {predictor_count}")
    print(f"Numeric salary source columns retained: 1 ({TARGET_COLUMN})")
    print(f"Output columns including salary source: {len(output.columns)}")
    print(f"Input NaNs preserved: {int(source[ENCODED_COLUMNS].isna().sum().sum())}")
    print(f"Encoded CSV: {output_path}")
    print(f"Feature schema: {schema_path}")


if __name__ == "__main__":
    main()