"""Reproduce BenCoDiC's pre-correction auxiliary metadata audit using stdlib only."""

import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = ROOT / "results" / "bencodic_auxiliary_audit_records.csv"
VALID = {
    "targetName": {"male", "female", "individual", "people group", "organization", "general people"},
    "languageName": {"bengali", "romanized bengali", "code-mix", "english", "emoji-only"},
    "partyShortName": {"AL", "BNP", "JaPa", "Jamaat", "NCP", "Other"},
}
GROUPS = [
    ("random_sample", "targetName", 300),
    ("random_sample", "languageName", 300),
    ("caption_census", "targetName", 100),
    ("caption_census", "languageName", 100),
    ("caption_census", "partyShortName", 100),
]


def summarize(records):
    seen = set()
    grouped = defaultdict(list)
    for r in records:
        key = (r["sample"], r["attribute"], r["audit_id"])
        if key in seen:
            raise ValueError(f"Duplicate audit key: {key}")
        seen.add(key)
        v1, v2 = r["validator_1_label"], r["validator_2_label"]
        original = r["corpus_label_pre_correction"]
        expert = r["expert_label"]
        valid = VALID[r["attribute"]]
        if any(label not in valid for label in (v1, v2, original)):
            raise ValueError(f"Invalid category at {key}")
        reason = (
            "validator_disagreement" if v1 != v2
            else "consensus_differs_from_corpus" if v1 != original
            else "unflagged"
        )
        if r["review_status"] != reason:
            raise ValueError(f"Inconsistent flag at {key}")
        if reason == "unflagged":
            if expert:
                raise ValueError(f"Unexpected expert label at {key}")
            reference = v1
        else:
            if expert not in valid:
                raise ValueError(f"Missing/invalid expert label at {key}")
            reference = expert
        if r["reference_label"] != reference:
            raise ValueError(f"Inconsistent reference at {key}")
        grouped[key[:2]].append((v1, v2, original, expert, reference))
    if set(grouped) != {(s, a) for s, a, _ in GROUPS}:
        raise ValueError("Unexpected audit group(s)")
    summary = []
    for sample, attribute, expected_n in GROUPS:
        rows = grouped[sample, attribute]
        n = len(rows)
        if n != expected_n:
            raise ValueError(f"Unexpected denominator: {sample}/{attribute}: {n}")
        agreement = sum(v1 == v2 for v1, v2, *_ in rows)
        c1 = Counter(row[0] for row in rows)
        c2 = Counter(row[1] for row in rows)
        pe = sum(c1[k] * c2[k] for k in c1.keys() | c2.keys()) / n**2
        kappa = (agreement / n - pe) / (1 - pe) if pe != 1 else None
        n_match = sum(original == reference for _, _, original, _, reference in rows)
        summary.append({
            "sample": sample,
            "attribute": attribute,
            "n": n,
            "validator_agreement_count": agreement,
            "raw_agreement_percent": f"{100 * agreement / n:.2f}",
            "cohens_kappa": f"{kappa:.4f}" if kappa is not None else "",
            "adjudicated_count": sum(bool(row[3]) for row in rows),
            "corpus_reference_matches": n_match,
            "corpus_reference_mismatches": n - n_match,
            "audit_accuracy_percent": f"{100 * n_match / n:.2f}",
        })
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--records", type=Path, default=DEFAULT)
    parser.add_argument("--output", type=Path, help="Optional CSV output path")
    args = parser.parse_args()
    with args.records.open(encoding="utf-8", newline="") as f:
        result = summarize(list(csv.DictReader(f)))
    import sys
    target = args.output.open("w", encoding="utf-8", newline="") if args.output else sys.stdout
    try:
        writer = csv.DictWriter(target, fieldnames=list(result[0]))
        writer.writeheader()
        writer.writerows(result)
    finally:
        if args.output:
            target.close()


if __name__ == "__main__":
    main()
