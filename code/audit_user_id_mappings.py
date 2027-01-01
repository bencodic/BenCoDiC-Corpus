#!/usr/bin/env python3
"""Audit BenCoDiC channel-ID/author-lookup consistency (aggregate output only).

Run with PRIVATE ORIGINAL, non-pseudonymized extraction files. In particular,
provide the complete Stage-2 lookup output BEFORE duplicate removal if available.

Required: --raw, integrated pre-cleaning file with userId, handler, contentType.
Optional: --stage2 (original Stage-2 output), --stage1 (original Stage-1
comments/replies), --cleaned (final pseudonymized corpus).

Examples:
    python code/audit_user_id_mappings.py --raw original_merged.xlsx \
        --stage2 original_stage2.xlsx --stage1 original_stage1.xlsx \
        --cleaned bencodic-corpus-v1.csv --out private_mapping_audit.json

The script counts internal consistency, NOT proof of original comment authorship.
Never commit original author channel IDs, channel handles, or lookup tables.
"""

import argparse
import json
from pathlib import Path

import pandas as pd

# Treat common *exported missing-value markers* as blank. If the original data
# contain a legitimate author display name exactly equal to one of these words,
# review its handling separately before reporting the audit.
MISSING_MARKERS = {"", "nan", "none", "null", "<na>", "n/a"}


def read_table(path, required, combine_matching_sheets=False):
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"Input file does not exist: {path}")
    suffix = path.suffix.casefold()
    if suffix == ".csv":
        df = pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    elif suffix == ".xlsx":
        sheets = pd.read_excel(
            path, sheet_name=None, dtype=str, keep_default_na=False,
            engine="openpyxl",
        )
        eligible_sheets = [
            frame for frame in sheets.values()
            if set(required).issubset(frame.columns)
        ]
        if not eligible_sheets:
            raise ValueError(f"{path}: no sheet contains required columns {required}")
        if len(eligible_sheets) > 1 and not combine_matching_sheets:
            raise ValueError(
                f"{path}: {len(eligible_sheets)} sheets match the required columns. "
                "Consolidate the intended records into one worksheet or a CSV "
                "before auditing, to avoid accidental partial or duplicate counts."
            )
        if combine_matching_sheets:
            print(
                f"Stage-2 workbook: combining {len(eligible_sheets)} "
                "worksheet(s) with the required columns. Ensure they are "
                "all genuine Stage-2 lookup outputs, not summary sheets."
            )
        df = pd.concat(eligible_sheets, ignore_index=True) if combine_matching_sheets else eligible_sheets[0]
    else:
        raise ValueError(f"Unsupported file: {path}. Use .csv or .xlsx.")
    missing = set(required) - set(df.columns)
    if missing:
        raise ValueError(f"{path}: missing column(s) {sorted(missing)}")
    return df


def normalize(series, lookup=False):
    out = series.astype("string").fillna("").str.strip()
    out = out.mask(out.str.casefold().isin(MISSING_MARKERS), "")
    # The original merger normalizes *lookup values*, not channel IDs.
    return out.str.lower() if lookup else out


def mapping_stats(df, label):
    ids = normalize(df["userId"])
    lookups = normalize(df["handler"], lookup=True)
    pairs = pd.DataFrame({"userId": ids, "handler": lookups})
    valid = pairs[(pairs["userId"] != "") & (pairs["handler"] != "")]
    per_lookup = valid.groupby("handler")["userId"].nunique()
    per_id = valid.groupby("userId")["handler"].nunique()
    return {
        "scope": label,
        "records": int(len(df)),
        "distinct_nonempty_channel_ids": int(ids[ids != ""].nunique()),
        "distinct_nonempty_lookup_values": int(lookups[lookups != ""].nunique()),
        "records_missing_channel_id": int((ids == "").sum()),
        "records_missing_lookup_value": int((lookups == "").sum()),
        "records_with_both_fields_present": int(len(valid)),
        "lookup_values_with_multiple_distinct_channel_ids": int((per_lookup > 1).sum()),
        "channel_ids_with_multiple_distinct_lookup_values": int((per_id > 1).sum()),
        "extra_rows_repeating_identical_lookup_id_pairs": int(
            valid.duplicated(subset=["handler", "userId"]).sum()
        ),
    }


def stage2_attempt_stats(stage2):
    """Count failures among Stage-2 ATTEMPTS, not just surviving merge rows."""
    ids = normalize(stage2["userId"])
    lookups = normalize(stage2["handler"], lookup=True)
    lookup_nonempty = lookups != ""
    success = lookup_nonempty & (ids != "")
    failure = lookup_nonempty & (ids == "")
    resolved_lookup_keys = set(lookups[success])
    failed_lookup_keys = set(lookups[failure])
    all_lookup_keys = set(lookups[lookup_nonempty])
    return {
        "stage2_attempt_rows": int(len(stage2)),
        "attempts_with_missing_lookup": int((~lookup_nonempty).sum()),
        "attempts_with_nonempty_lookup_but_missing_channel_id": int(failure.sum()),
        "attempts_with_nonempty_lookup_and_channel_id": int(success.sum()),
        "distinct_lookup_values_attempted": len(all_lookup_keys),
        "distinct_lookup_values_with_at_least_one_resolved_id": len(resolved_lookup_keys),
        "distinct_lookup_values_with_only_failed_attempts": len(
            failed_lookup_keys - resolved_lookup_keys
        ),
        "distinct_lookup_values_with_both_successful_and_failed_attempts": len(
            failed_lookup_keys & resolved_lookup_keys
        ),
    }


def stage1_coverage(stage1, stage2):
    """Explain whether each original comment/reply lookup was resolvable."""
    content_type = normalize(stage1["contentType"], lookup=True)
    eligible = content_type.isin(["comment", "reply"])
    keys = normalize(stage1.loc[eligible, "handler"], lookup=True)

    st2keys = normalize(stage2["handler"], lookup=True)
    st2ids = normalize(stage2["userId"])
    usable = pd.DataFrame({"lookup": st2keys, "id": st2ids})
    usable = usable[(usable["lookup"] != "") & (usable["id"] != "")]
    per_lookup = usable.groupby("lookup")["id"].nunique()
    all_stage2_keys = set(st2keys[st2keys != ""])
    known_resolved = set(per_lookup[per_lookup == 1].index)
    ambiguous = set(per_lookup[per_lookup > 1].index)

    nonempty = keys != ""
    missing = ~nonempty
    absent = nonempty & ~keys.isin(all_stage2_keys)
    only_failed = nonempty & keys.isin(all_stage2_keys) & ~keys.isin(per_lookup.index)
    ambiguous_rows = nonempty & keys.isin(ambiguous)
    one_id = nonempty & keys.isin(known_resolved)
    counts = [missing.sum(), absent.sum(), only_failed.sum(), ambiguous_rows.sum(), one_id.sum()]
    if sum(counts) != len(keys):
        raise RuntimeError("Stage-1 coverage partition does not add up")
    return {
        "comment_reply_records_in_stage1": int(len(keys)),
        "records_with_missing_stage1_lookup": int(missing.sum()),
        "records_with_lookup_absent_from_stage2": int(absent.sum()),
        "records_with_only_unresolved_stage2_attempts": int(only_failed.sum()),
        "records_with_ambiguous_stage2_mapping": int(ambiguous_rows.sum()),
        "records_with_exactly_one_resolved_stage2_channel_id": int(one_id.sum()),
        "distinct_stage1_lookups_without_one_unambiguous_channel_id": int(
            keys[nonempty & ~(keys.isin(known_resolved))].nunique()
        ),
    }


def audit(raw, stage2=None, stage1=None, cleaned=None):
    """Pure aggregation: return no original lookup strings or channel IDs."""
    out = {
        "caveats": [
            "Retained pre-cleaning mappings cannot reveal Stage-2 conflicts discarded by the original merger.",
            "One-to-one mapping checks do not independently verify the original comment author.",
            "Missing means blank or a configured exported missing-value marker.",
        ],
        "integrated_precleaning_all_content_types": mapping_stats(raw, "integrated, before cleaning"),
    }
    ct = normalize(raw["contentType"], lookup=True)
    out["integrated_precleaning_comment_reply_only"] = mapping_stats(
        raw.loc[ct.isin(["comment", "reply"])], "integrated, comments and replies"
    )
    out["integrated_precleaning_content_types"] = {
        str(k): int(v) for k, v in ct.value_counts().items()
    }

    if stage2 is not None:
        out["original_stage2_before_duplicate_removal"] = mapping_stats(
            stage2, "Stage-2 channel-lookup attempts before duplicate removal"
        )
        out["original_stage2_attempt_outcomes"] = stage2_attempt_stats(stage2)
    else:
        out["original_stage2_before_duplicate_removal"] = {
            "status": "NOT_CHECKED", "reason": "--stage2 not supplied"
        }
    if stage1 is not None:
        if stage2 is None:
            raise ValueError("Stage-1 coverage requires the complete Stage-2 output")
        out["stage1_comment_reply_coverage"] = stage1_coverage(stage1, stage2)
    if cleaned is not None:
        clean_ids = normalize(cleaned["userId"])
        out["cleaned_dataset"] = {
            "records": int(len(cleaned)),
            "distinct_nonempty_user_ids": int(clean_ids[clean_ids != ""].nunique()),
            "records_missing_user_id": int((clean_ids == "").sum()),
            "note": "Final user IDs may be pseudonymized; only counts are compared.",
        }
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", required=True, help="Original integrated pre-cleaning CSV/XLSX")
    parser.add_argument("--stage2", help="COMPLETE original Stage-2 lookup output, before deduplication")
    parser.add_argument("--stage1", help="Original Stage-1 text/metadata CSV/XLSX")
    parser.add_argument("--cleaned", help="Optional cleaned public corpus CSV/XLSX")
    parser.add_argument("--out", default="private_mapping_audit_summary.json")
    args = parser.parse_args()
    if args.stage1 and not args.stage2:
        parser.error("--stage1 requires --stage2")

    raw = read_table(args.raw, ["userId", "handler", "contentType"])
    st2 = read_table(args.stage2, ["userId", "handler"], combine_matching_sheets=True) if args.stage2 else None
    st1 = read_table(args.stage1, ["handler", "contentType"]) if args.stage1 else None
    clean = read_table(args.cleaned, ["userId"]) if args.cleaned else None
    report = audit(raw, st2, st1, clean)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    print(f"Saved aggregate report to: {out_path}")
    print("Do not publish your private original extraction records.")


if __name__ == "__main__":
    main()
