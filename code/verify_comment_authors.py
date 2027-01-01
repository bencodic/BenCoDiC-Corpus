#!/usr/bin/env python3
"""Validate original BenCoDiC comment/reply author channel IDs through YouTube.

Input (private .csv or .xlsx): contentId, contentType, userId.
The userId MUST be the original non-pseudonymized YouTube channel ID.
This script does not sample records. The input list was manually selected,
so its findings are descriptive and not a random-sample accuracy estimate.

Example:
    export YOUTUBE_API_KEY='YOUR_PRIVATE_KEY'
    python code/verify_comment_authors.py \
        --input private_author_validation_sample.xlsx \
        --out private_author_validation_summary.json

The output contains aggregate counts only; raw IDs and keys are never saved.
"""

import argparse
import json
import os
from collections import Counter
from pathlib import Path

import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

API_URL = "https://www.googleapis.com/youtube/v3/comments"
OUTCOMES = ("MATCH", "MISMATCH", "NOT_FOUND", "AUTHOR_ID_MISSING", "API_ERROR")


def load_validation_file(path):
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"Input file does not exist: {path}")
    if path.suffix.casefold() == ".xlsx":
        df = pd.read_excel(path, dtype=str, keep_default_na=False, engine="openpyxl")
    elif path.suffix.casefold() == ".csv":
        df = pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    else:
        raise ValueError("Input must be .csv or .xlsx")
    required = ["contentId", "contentType", "userId"]
    missing = set(required) - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")
    if df.empty:
        raise ValueError("Input file has no records")
    for c in required:
        df[c] = df[c].astype("string").fillna("").str.strip()
    types = df["contentType"].str.casefold()
    bad_type = ~types.isin(["comment", "reply"])
    blank = (df["contentId"] == "") | (df["userId"] == "")
    if bad_type.any() or blank.any():
        raise ValueError(
            "Input contains invalid records: "
            f"{int(bad_type.sum())} non-comment/reply rows and "
            f"{int(blank.sum())} rows with a missing contentId or userId. "
            "Remove or correct them before running so the reported sample size remains exact."
        )
    if df["contentId"].duplicated().any():
        raise ValueError("Repeated contentId values in input; select each comment/reply once")
    df["contentType"] = types
    return df


def build_session():
    session = requests.Session()
    retry = Retry(
        total=3,
        backoff_factor=1.0,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
        respect_retry_after_header=True,
        raise_on_status=False,
    )
    session.mount("https://", HTTPAdapter(max_retries=retry))
    return session


def classify_response(response, content_id, expected_channel_id):
    """Return a category, never treating 403 or quota failures as NOT_FOUND."""
    if response.status_code == 404:
        # comments.list documents commentNotFound (404).
        return "NOT_FOUND"
    if response.status_code != 200:
        return "API_ERROR"
    try:
        payload = response.json()
        items = payload.get("items", [])
        if not isinstance(items, list):
            return "API_ERROR"
        if not items:
            return "NOT_FOUND"
        if len(items) != 1 or items[0].get("id") != content_id:
            return "API_ERROR"  # Unexpected API result; never classify as match.
        snippet = items[0].get("snippet", {})
        author_channel = snippet.get("authorChannelId") or {}
        author_id = author_channel.get("value", "") if isinstance(author_channel, dict) else ""
        if not author_id:
            return "AUTHOR_ID_MISSING"
        return "MATCH" if author_id == expected_channel_id else "MISMATCH"
    except (ValueError, AttributeError, TypeError):
        return "API_ERROR"


def verify_records(df, api_key, session):
    counts = Counter()
    http_error_statuses = Counter()
    for row in df.itertuples(index=False):
        try:
            response = session.get(
                API_URL,
                params={"part": "snippet", "id": row.contentId, "key": api_key},
                timeout=30,
            )
            outcome = classify_response(response, row.contentId, row.userId)
            if outcome == "API_ERROR":
                http_error_statuses[str(response.status_code)] += 1
        except requests.RequestException:
            outcome = "API_ERROR"
            http_error_statuses["transport_error"] += 1
        counts[outcome] += 1

    result_counts = {name: int(counts[name]) for name in OUTCOMES}
    if sum(result_counts.values()) != len(df):
        raise RuntimeError("Outcome counts do not add up to the input sample size")
    return {
        "selection_method": "manually selected, non-probability sample",
        "input_records": int(len(df)),
        "comment_records": int((df["contentType"] == "comment").sum()),
        "reply_records": int((df["contentType"] == "reply").sum()),
        "outcomes": result_counts,
        "retrievable_records_with_author_id": int(counts["MATCH"] + counts["MISMATCH"]),
        "agreement_among_comparable_records": (
            (counts["MATCH"] / (counts["MATCH"] + counts["MISMATCH"]))
            if counts["MATCH"] + counts["MISMATCH"] else None
        ),
        "api_error_status_counts": dict(http_error_statuses),
        "caveat": "Descriptive author-linkage audit, not a probability-based accuracy estimate.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="Private validation sample CSV/XLSX")
    parser.add_argument("--out", default="private_author_validation_summary.json")
    args = parser.parse_args()
    api_key = os.getenv("YOUTUBE_API_KEY", "").strip()
    if not api_key:
        parser.error("Set YOUTUBE_API_KEY privately before running this script")
    df = load_validation_file(args.input)
    with build_session() as session:
        report = verify_records(df, api_key, session)
    path = Path(args.out)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    print(f"Saved aggregate report to: {path}")
    print("Do not publish raw original channel IDs, comment IDs, or your API key.")


if __name__ == "__main__":
    main()
