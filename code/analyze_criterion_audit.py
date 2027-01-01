#!/usr/bin/env python3
"""Reproduce aggregate results of the BenCoDiC retrospective criterion audit.

The completed expert workbook and author-only sample reference are private
inputs. No record-level judgments, text, or user identifiers are written.
Requires Python 3 and openpyxl.
"""
import argparse
import csv
import random
from collections import Counter
from pathlib import Path

from openpyxl import load_workbook

N = 300
SEED = 42
CATS = tuple(f"Cat{i}" for i in range(1, 8))
NAMES = (
    "Profanity or Slurs",
    "Direct Personal Attack",
    "Indirect Personal Attack",
    "Direct Group or Organizational Attack",
    "Indirect Group or Organizational Attack",
    "Support for Bullying Statements",
    "Insult through Negative Emojis",
)
CONTEXT_FIELDS = (
    "contentType",
    "caption_context",
    "parent_comment_context",
    "target_text",
)
ALLOWED = {"Yes", "No", "Uncertain"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def workbook_rows(path, sheet_name, required):
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        values = iter(workbook[sheet_name].values)
        header = next(values)
        require(set(required).issubset(header),
                f"Missing required columns in {sheet_name}: {set(required) - set(header)}")
        require(len(set(header)) == len(header), f"Duplicate headers in {sheet_name}")
        rows = {}
        for values_row in values:
            row = dict(zip(header, values_row))
            audit_id = row.get("audit_id")
            if audit_id in (None, ""):
                require(all(v in (None, "") for v in values_row),
                        f"Populated row without audit_id in {sheet_name}")
                continue
            require(audit_id not in rows, f"Duplicate audit_id: {audit_id}")
            rows[audit_id] = row
        return rows
    finally:
        workbook.close()


def serial(value):
    require(value is not None, "Missing corpus serial number")
    i = int(value)
    require(str(value) == str(i) or isinstance(value, (int, float)) and value == i,
            f"Invalid serial number: {value!r}")
    return i


def read_corpus(path):
    """Read only serials, binary labels and content types for draw validation."""
    fields = {"slno", "bullyLabel", "contentType"}
    if path.suffix.lower() == ".csv":
        with path.open(encoding="utf-8-sig", newline="") as f:
            rdr = csv.DictReader(f)
            require(fields.issubset(rdr.fieldnames or []), "Corpus columns missing")
            rows = [(r["slno"], r["bullyLabel"], r["contentType"]) for r in rdr]
    elif path.suffix.lower() == ".xlsx":
        w = load_workbook(path, read_only=True, data_only=True)
        try:
            it = iter(w.active.values)
            h = next(it)
            require(fields.issubset(h), "Corpus columns missing")
            idx = [h.index(k) for k in ("slno", "bullyLabel", "contentType")]
            rows = [tuple(r[i] for i in idx) for r in it if r[idx[0]] is not None]
        finally:
            w.close()
    else:
        raise ValueError("Corpus must be .csv or .xlsx")
    result = {}
    for s, label, content_type in rows:
        s = serial(s)
        require(s not in result, f"Duplicate corpus serial: {s}")
        require(label in {"bully", "not bully"}, f"Invalid binary label at {s}")
        result[s] = (label, content_type)
    require(len(result) == 50250, "Expected 50,250 unique corpus serial numbers")
    return result


def pct(n, d):
    return f"{100 * n / d:.2f}" if d else ""


def write_csv(path, rows, fields):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def analyze(expert_path, reference_path, corpus_path, outdir):
    expert = workbook_rows(expert_path, "criterion_assessment",
                           ("audit_id", *CONTEXT_FIELDS, *CATS))
    ref = workbook_rows(reference_path, "private_reference",
                        ("audit_id", "slno", *CONTEXT_FIELDS, "bullyLabel_original"))
    ids = [f"C{i:03d}" for i in range(1, N + 1)]
    require(set(expert) == set(ref) == set(ids), "Audit ID sets are not C001–C300")
    corpus = read_corpus(corpus_path)
    draw = random.Random(SEED).sample(sorted(corpus), N)
    require([serial(ref[i]["slno"]) for i in ids] == draw,
            "Reference IDs do not match the expected seed-42 draw in order")

    labels = Counter()
    types = Counter()
    decisions = {c: Counter() for c in CATS}
    yes_by_label = {c: Counter() for c in CATS}
    overlap = Counter()
    consistency = Counter()
    for i in ids:
        e, r = expert[i], ref[i]
        for field in CONTEXT_FIELDS:
            require((e[field] if e[field] is not None else "") ==
                    (r[field] if r[field] is not None else ""),
                    f"Sample content mismatch: {i}, {field}")
        original, typ = corpus[serial(r["slno"])]
        require(r["bullyLabel_original"] == original and r["contentType"] == typ,
                f"Reference label or type differs from corpus: {i}")
        if "auxiliary_audit_id" in r:
            require(r["auxiliary_audit_id"] == "T" + i[1:], f"Auxiliary ID mismatch: {i}")
        labels[original] += 1
        types[typ] += 1
        chosen = []
        for c in CATS:
            value = e[c]
            require(value in ALLOWED, f"Missing or invalid decision: {i}, {c}: {value!r}")
            chosen.append(value)
            decisions[c][value] += 1
            if value == "Yes":
                yes_by_label[c][original] += 1
        n_yes = chosen.count("Yes")
        n_uncertain = chosen.count("Uncertain")
        overlap[n_yes] += 1
        # Do not treat unresolved criteria as negatives when no criterion is Yes.
        derived = "bully" if n_yes else ("uncertain" if n_uncertain else "not bully")
        consistency[original, derived] += 1

    freq = []
    for c, name in zip(CATS, NAMES):
        count = decisions[c]
        freq.append(dict(criterion=c, description=name, sample_n=N,
                         yes=count["Yes"], no=count["No"], uncertain=count["Uncertain"],
                         percent_all=pct(count["Yes"], N),
                         yes_original_bully=yes_by_label[c]["bully"],
                         original_bully_n=labels["bully"],
                         percent_original_bully=pct(yes_by_label[c]["bully"], labels["bully"]),
                         yes_original_not_bully=yes_by_label[c]["not bully"]))
    summary = []
    def add(metric, count, denominator=None):
        summary.append(dict(metric=metric, count=count,
                            denominator="" if denominator is None else denominator,
                            percent="" if denominator is None else pct(count, denominator)))
    add("sample_instances", N)
    for t in ("caption", "comment", "reply"):
        add("sample_" + t, types[t], N)
    for label in ("bully", "not bully"):
        add("original_" + label.replace(" ", "_"), labels[label], N)
    add("criterion_decisions", N * len(CATS))
    for value in ("Yes", "No", "Uncertain"):
        add("criterion_" + value.lower(), sum(d[value] for d in decisions.values()), N * len(CATS))
    for k in range(8):
        add(f"exactly_{k}_criteria_yes", overlap[k], N)
    add("any_criterion_yes", N - overlap[0], N)
    add("multiple_criteria_yes", sum(overlap[k] for k in range(2, 8)), N)
    add("multiple_criteria_among_original_bully",
        sum(sum(expert[i][c] == "Yes" for c in CATS) >= 2 and
            ref[i]["bullyLabel_original"] == "bully" for i in ids), labels["bully"])
    for original in ("bully", "not bully"):
        for derived in ("bully", "not bully", "uncertain"):
            add(f"original_{original.replace(' ', '_')}_derived_{derived.replace(' ', '_')}",
                consistency[original, derived], labels[original])
    add("binary_label_matches", sum(consistency[c,c] for c in ("bully","not bully")), N)
    add("binary_label_unresolved", sum(consistency[c,"uncertain"] for c in ("bully","not bully")), N)
    write_csv(outdir / "bencodic_criterion_audit_frequencies.csv", freq, tuple(freq[0]))
    write_csv(outdir / "bencodic_criterion_audit_summary.csv", summary, tuple(summary[0]))
    print(f"Verified {N} source instances, seed {SEED}, and {N*len(CATS)} valid decisions.")
    print(f"Criterion Yes assignments: {sum(d['Yes'] for d in decisions.values())}")
    print(f"Output: {outdir}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--expert", required=True, type=Path,
                   help="Completed private criterion_assessment workbook")
    p.add_argument("--reference", required=True, type=Path,
                   help="Private author reference workbook (private_reference sheet)")
    p.add_argument("--corpus", required=True, type=Path,
                   help="Released corpus CSV, or equivalent XLSX")
    p.add_argument("--output-dir", type=Path, default=Path("results"))
    a = p.parse_args()
    analyze(a.expert, a.reference, a.corpus, a.output_dir)


if __name__ == "__main__":
    main()
