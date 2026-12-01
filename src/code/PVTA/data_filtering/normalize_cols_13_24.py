"""Normalize PVTA's columns 13-24 without modifying the source CSV."""

from __future__ import annotations

import argparse
import difflib
import json
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import pandas as pd
from pandas.testing import assert_frame_equal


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
PVTA_COLUMNS = MULTI_SELECT_COLUMNS + SINGLE_SELECT_COLUMNS + [TARGET_COLUMN]

CATEGORICAL_COLUMNS = MULTI_SELECT_COLUMNS + SINGLE_SELECT_COLUMNS

SALARY_MIN = 3_000
SALARY_MAX = 1_000_000
PROJECT_ROOT = Path(__file__).resolve().parents[4]
DEFAULT_INPUT = PROJECT_ROOT / "src/datasets/filtered_data.csv"
DEFAULT_REFERENCE = PROJECT_ROOT / "src/datasets/results.csv"
DEFAULT_MAPPING = Path(__file__).with_name("value_mappings_13_24.json")
DEFAULT_OUTPUT = PROJECT_ROOT / "src/datasets/filtered_data_PVTA_cleaned.csv"
DEFAULT_LOG = PROJECT_ROOT / "src/datasets/PVTA_transform_log.csv"

LOG_COLUMNS = [
    "event_type",
    "column",
    "value_before",
    "value_after",
    "reason",
    "records_affected",
    "tokens_affected",
    "status",
]


def normalize_text(value: str) -> str:
    """Apply safe Unicode and whitespace normalization to one label."""
    value = unicodedata.normalize("NFKC", value).replace("\u200b", "")
    return re.sub(r"\s+", " ", value).strip()


def normalize_key(value: str) -> str:
    return normalize_text(value).casefold()


def load_value_mapping(path: Path) -> tuple[dict[str, dict[str, str]], dict[str, dict[str, str]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("version") != 1:
        raise ValueError(f"Unsupported mapping version in {path}")

    aliases: dict[str, dict[str, str]] = {}
    display_labels: dict[str, dict[str, str]] = {}
    for section_name, destination in (
        ("aliases", aliases),
        ("display_labels", display_labels),
    ):
        section = data.get(section_name, {})
        unknown_columns = set(section) - set(CATEGORICAL_COLUMNS)
        if unknown_columns:
            raise ValueError(f"Unknown columns in {section_name}: {sorted(unknown_columns)}")
        for column, mapping in section.items():
            if not isinstance(mapping, dict) or not all(
                isinstance(key, str) and isinstance(value, str)
                for key, value in mapping.items()
            ):
                raise ValueError(f"Mapping for {column} must contain string-to-string pairs")
            destination[column] = mapping

    for column in CATEGORICAL_COLUMNS:
        aliases.setdefault(column, {})
        display_labels.setdefault(column, {})
        normalized_aliases: dict[str, str] = {}
        for alias, canonical in aliases[column].items():
            key = normalize_key(alias)
            if key in normalized_aliases and normalized_aliases[key] != canonical:
                raise ValueError(f"Conflicting aliases normalize to the same key in {column}: {alias}")
            normalized_aliases[key] = canonical
        aliases[column] = normalized_aliases

        display_targets = list(display_labels[column].values())
        if len(display_targets) != len(set(display_targets)):
            raise ValueError(f"Display labels collide within {column}; refusing to merge categories")

    return aliases, display_labels


def build_catalog(
    reference: pd.DataFrame,
    columns: list[str],
    multi_select: bool,
) -> dict[str, dict[str, set[str]]]:
    catalog: dict[str, dict[str, set[str]]] = {}
    for column in columns:
        canonical_by_key: dict[str, set[str]] = defaultdict(set)
        for value in reference[column].dropna().astype(str):
            source_values = value.split(";") if multi_select else [value]
            for source_value in source_values:
                canonical = normalize_text(source_value)
                if canonical:
                    canonical_by_key[normalize_key(canonical)].add(canonical)
        catalog[column] = canonical_by_key

    for column in SINGLE_SELECT_COLUMNS:
        if column in catalog:
            catalog[column].setdefault("unknown", set()).add("Unknown")
    return catalog


def canonicalize_label(
    column: str,
    value: str,
    catalog: dict[str, set[str]],
    aliases: dict[str, str],
    display_labels: dict[str, str],
) -> tuple[str, str | None, list[str]]:
    cleaned = normalize_text(value)
    display_to_source = {display: source for source, display in display_labels.items()}
    if cleaned in display_to_source:
        return display_to_source[cleaned], None, []

    key = normalize_key(cleaned)
    if key in aliases:
        return aliases[key], "verified alias", []

    candidates = catalog.get(key, set())
    if len(candidates) == 1:
        canonical = next(iter(candidates))
        reason = "matched source label after Unicode, case, or whitespace normalization"
        return canonical, reason if canonical != value else None, []
    if len(candidates) > 1:
        return cleaned, "ambiguous source labels share the same normalized spelling", sorted(candidates)

    known_labels = sorted({label for labels in catalog.values() for label in labels})
    suggestions = difflib.get_close_matches(cleaned, known_labels, n=3, cutoff=0.88)
    return cleaned, "not found in the raw survey catalog; retained for review", suggestions


def validate_mapping_against_catalog(
    aliases: dict[str, dict[str, str]],
    display_labels: dict[str, dict[str, str]],
    catalog: dict[str, dict[str, set[str]]],
) -> None:
    for column in CATEGORICAL_COLUMNS:
        source_labels = {
            label for labels in catalog[column].values() for label in labels
        }
        if column in SINGLE_SELECT_COLUMNS:
            source_labels.add("Unknown")

        for canonical in aliases[column].values():
            if canonical not in source_labels:
                raise ValueError(f"Alias target {canonical!r} is not a source choice in {column}")
        for source_label in display_labels[column]:
            if source_label not in source_labels:
                raise ValueError(f"Display mapping source {source_label!r} is not in {column}")

        outputs: dict[str, str] = {}
        for source_label in source_labels:
            output_label = display_labels[column].get(source_label, source_label)
            if output_label in outputs and outputs[output_label] != source_label:
                raise ValueError(
                    f"Display mapping would merge {outputs[output_label]!r} and "
                    f"{source_label!r} in {column}"
                )
            outputs[output_label] = source_label


def record_change(
    changes: Counter[tuple[str, str, str, str]],
    column: str,
    before: str,
    after: str,
    reason: str,
    count: int = 1,
) -> None:
    if before != after:
        changes[(column, before, after, reason)] += count


def documented_salary_filter(
    salary_values: pd.Series,
) -> tuple[pd.Series, pd.Series, pd.Series]:
    """Return keep, out-of-range, and nonnumeric masks using the project's bounds."""
    numeric = pd.to_numeric(salary_values, errors="coerce")
    nonempty_nonnumeric = salary_values.notna() & numeric.isna()
    outside_documented_bounds = numeric.notna() & ~numeric.between(SALARY_MIN, SALARY_MAX)
    keep = ~outside_documented_bounds
    return keep, outside_documented_bounds, nonempty_nonnumeric


def validate_normalized_output(
    source: pd.DataFrame,
    output: pd.DataFrame,
    keep_mask: pd.Series,
) -> None:
    if list(output.columns) != list(source.columns):
        raise AssertionError("Normalization must preserve the complete input column order")
    expected_index = source.index[keep_mask.to_numpy()]
    if not output.index.equals(expected_index):
        raise AssertionError("Normalization changed row order or retained-row identity")

    outside_scope = [column for column in source.columns if column not in PVTA_COLUMNS]
    assert_frame_equal(
        output[outside_scope],
        source.loc[keep_mask, outside_scope],
        check_dtype=True,
        check_exact=True,
    )


def transform_multiselect(
    value: Any,
    column: str,
    catalog: dict[str, set[str]],
    aliases: dict[str, str],
    display_labels: dict[str, str],
    row_number: int,
    changes: Counter[tuple[str, str, str, str]],
    unresolved_rows: dict[tuple[str, str, str, str], set[int]],
    affected_rows: dict[str, set[int]],
) -> Any:
    if pd.isna(value):
        return value

    original = str(value)
    delimiter_normalized = unicodedata.normalize("NFKC", original).replace("\u200b", "")
    delimiter_normalized = delimiter_normalized.replace("；", ";")
    tokens = delimiter_normalized.split(";")
    output_tokens: list[str] = []
    reasons: set[str] = set()
    seen: set[str] = set()
    removed_empty = 0
    removed_duplicate = 0
    for token in tokens:
        cleaned_token = normalize_text(token)
        if not cleaned_token:
            removed_empty += 1
            reasons.add("removed empty item caused by a redundant delimiter")
            continue
        if cleaned_token != token:
            reasons.add("normalized Unicode or surrounding/internal whitespace")

        canonical, reason, suggestions = canonicalize_label(
            column, cleaned_token, catalog, aliases, display_labels
        )
        if reason and ("not found" in reason or "ambiguous" in reason):
            key = (column, cleaned_token, canonical, "; ".join(suggestions))
            unresolved_rows[key].add(row_number)
        elif reason:
            reasons.add(reason)

        identity = canonical
        if identity in seen:
            removed_duplicate += 1
            reasons.add("removed duplicate choice within the same response")
            continue
        seen.add(identity)
        display_label = display_labels.get(canonical, canonical)
        if display_label != canonical:
            reasons.add("applied explicit one-to-one display-label mapping")
        output_tokens.append(display_label)

    transformed = ";".join(output_tokens)
    if removed_empty:
        reasons.add(f"removed {removed_empty} empty item(s)")
    if removed_duplicate:
        reasons.add(f"removed {removed_duplicate} duplicate item(s)")

    if transformed != original:
        reason_text = "; ".join(sorted(reasons)) or "standardized semicolon-delimited list"
        record_change(changes, column, original, transformed, reason_text)
        affected_rows[column].add(row_number)
    return transformed


def transform_single_select(
    value: Any,
    column: str,
    catalog: dict[str, set[str]],
    aliases: dict[str, str],
    display_labels: dict[str, str],
    row_number: int,
    changes: Counter[tuple[str, str, str, str]],
    unresolved_rows: dict[tuple[str, str, str, str], set[int]],
    affected_rows: dict[str, set[int]],
) -> Any:
    if pd.isna(value):
        return value

    original = str(value)
    canonical, reason, suggestions = canonicalize_label(
        column, original, catalog, aliases, display_labels
    )
    if reason and ("not found" in reason or "ambiguous" in reason):
        unresolved_rows[(column, original, canonical, "; ".join(suggestions))].add(row_number)
    display_label = display_labels.get(canonical, canonical)
    if display_label != original:
        change_reason = reason or "normalized Unicode or whitespace"
        if display_label != canonical:
            change_reason = "applied explicit one-to-one display-label mapping"
        if "not found" in change_reason or "ambiguous" in change_reason:
            change_reason = "normalized Unicode or whitespace; label retained for review"
        record_change(changes, column, original, display_label, change_reason)
        affected_rows[column].add(row_number)
    return display_label


def build_audit_log(
    changes: Counter[tuple[str, str, str, str]],
    unresolved_rows: dict[tuple[str, str, str, str], set[int]],
    affected_rows: dict[str, set[int]],
    row_counts: dict[str, int],
    salary_exclusions: Counter[str],
    salary_invalid_rows: Counter[str],
) -> pd.DataFrame:
    records: list[dict[str, Any]] = []

    for (column, before, after, reason), rows in sorted(changes.items()):
        records.append(
            {
                "event_type": "normalization",
                "column": column,
                "value_before": before,
                "value_after": after,
                "reason": reason,
                "records_affected": rows,
                "tokens_affected": "",
                "status": "changed",
            }
        )

    for (column, before, after, suggestions), rows in sorted(unresolved_rows.items()):
        records.append(
            {
                "event_type": "catalog_review",
                "column": column,
                "value_before": before,
                "value_after": after,
                "reason": "No unique canonical match; value retained. Suggestions: "
                + (suggestions or "none"),
                "records_affected": len(rows),
                "tokens_affected": "",
                "status": "manual review",
            }
        )

    for salary, count in sorted(salary_exclusions.items()):
        records.append(
            {
                "event_type": "salary_filter",
                "column": TARGET_COLUMN,
                "value_before": salary,
                "value_after": "row excluded",
                "reason": f"Outside documented inclusive range [{SALARY_MIN}, {SALARY_MAX}] USD/year",
                "records_affected": count,
                "tokens_affected": "",
                "status": "excluded by project rule",
            }
        )

    for salary, count in sorted(salary_invalid_rows.items()):
        records.append(
            {
                "event_type": "salary_review",
                "column": TARGET_COLUMN,
                "value_before": salary,
                "value_after": salary,
                "reason": "Non-empty salary value is not numeric; retained unchanged",
                "records_affected": count,
                "tokens_affected": "",
                "status": "manual review",
            }
        )

    for column, count in row_counts.items():
        records.append(
            {
                "event_type": "summary",
                "column": column,
                "value_before": "",
                "value_after": "",
                "reason": "Number of response rows changed by normalization",
                "records_affected": len(affected_rows[column]),
                "tokens_affected": "",
                "status": "completed",
            }
        )

    return pd.DataFrame.from_records(records, columns=LOG_COLUMNS)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--reference", type=Path, default=DEFAULT_REFERENCE)
    parser.add_argument("--mapping", type=Path, default=DEFAULT_MAPPING)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--log", type=Path, default=DEFAULT_LOG)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    input_path = args.input.resolve()
    reference_path = args.reference.resolve()
    mapping_path = args.mapping.resolve()
    output_path = args.output.resolve()
    log_path = args.log.resolve()

    protected_paths = {input_path, reference_path, mapping_path}
    if output_path in protected_paths:
        raise ValueError("Output must be separate from input, reference, and mapping files.")
    if log_path in protected_paths | {output_path}:
        raise ValueError("Log path must be separate from input, reference, mapping, and output files.")

    source = pd.read_csv(input_path, low_memory=False)
    missing_columns = [column for column in PVTA_COLUMNS if column not in source.columns]
    if missing_columns:
        raise ValueError(f"Input is missing required columns: {missing_columns}")

    reference = pd.read_csv(
        reference_path,
        usecols=MULTI_SELECT_COLUMNS + SINGLE_SELECT_COLUMNS,
        low_memory=False,
    )
    catalog = build_catalog(reference, MULTI_SELECT_COLUMNS, multi_select=True)
    catalog.update(build_catalog(reference, SINGLE_SELECT_COLUMNS, multi_select=False))
    aliases, display_labels = load_value_mapping(mapping_path)
    validate_mapping_against_catalog(aliases, display_labels, catalog)

    changes: Counter[tuple[str, str, str, str]] = Counter()
    unresolved_rows: dict[tuple[str, str, str, str], set[int]] = defaultdict(set)
    affected_rows: dict[str, set[int]] = defaultdict(set)
    transformed = source.copy()

    for column in MULTI_SELECT_COLUMNS:
        transformed[column] = [
            transform_multiselect(
                value,
                column,
                catalog[column],
                aliases[column],
                display_labels[column],
                row_number,
                changes,
                unresolved_rows,
                affected_rows,
            )
            for row_number, value in enumerate(source[column].tolist())
        ]

    for column in SINGLE_SELECT_COLUMNS:
        transformed[column] = [
            transform_single_select(
                value,
                column,
                catalog[column],
                aliases[column],
                display_labels[column],
                row_number,
                changes,
                unresolved_rows,
                affected_rows,
            )
            for row_number, value in enumerate(source[column].tolist())
        ]

    salary = pd.to_numeric(transformed[TARGET_COLUMN], errors="coerce")
    keep_salary, outside_documented_bounds, nonempty_non_numeric = documented_salary_filter(
        transformed[TARGET_COLUMN]
    )
    salary_invalid_rows = Counter(
        transformed.loc[nonempty_non_numeric, TARGET_COLUMN].astype(str).value_counts().to_dict()
    )
    salary_exclusions = Counter(
        salary.loc[outside_documented_bounds].map(lambda value: format(value, ".15g"))
    )
    row_counts = {column: len(affected_rows[column]) for column in PVTA_COLUMNS}

    output = transformed.loc[keep_salary].copy()
    validate_normalized_output(source, output, keep_salary)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    audit = build_audit_log(
        changes,
        unresolved_rows,
        affected_rows,
        row_counts,
        salary_exclusions,
        salary_invalid_rows,
    )
    output.to_csv(output_path, index=False)
    audit.to_csv(log_path, index=False)

    print(f"Input rows: {len(source)}")
    print(f"Output rows: {len(output)}")
    print(f"Salary rows excluded by documented bounds: {int(outside_documented_bounds.sum())}")
    print(f"Rows with non-empty, non-numeric salary values retained for review: {int(nonempty_non_numeric.sum())}")
    print(f"Column-row normalization events: {sum(row_counts.values())}")
    print(f"Unmatched/ambiguous labels for review: {sum(len(rows) for rows in unresolved_rows.values())}")
    print(f"Output: {output_path}")
    print(f"Audit log: {log_path}")


if __name__ == "__main__":
    main()