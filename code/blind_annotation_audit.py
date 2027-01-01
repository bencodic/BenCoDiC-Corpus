"""BenCoDiC binary annotation audit: full-corpus consistency and blinded Level-2 reassessment.

Requirements: Python 3.10+, openpyxl, numpy.
    pip install openpyxl numpy

Preparation (keep the original annotation workbooks private):
    python blind_annotation_audit.py prepare --corpus bencodic-corpus-v1-19-12-26.xlsx \
        --level1 All_Groups_Level_1_Annotation.xlsx --level2 Level_2_Annotation.xlsx \
        --outdir blind_audit_seed42

Analysis (after all three experts independently complete the workbooks):
    python blind_annotation_audit.py analyze \
        --reference blind_audit_seed42/BenCoDiC_Blind_Audit_PRIVATE_Original_Labels_Seed42.xlsx \
        --expert1 completed_expert1.xlsx --expert2 completed_expert2.xlsx \
        --expert3 completed_expert3.xlsx --level1 All_Groups_Level_1_Annotation.xlsx \
        --level2 Level_2_Annotation.xlsx --outdir audit_results

With both historical annotation files supplied, the analysis also audits all
50,250 instances, and checks that the private reference is the exact seed-42 draw.
The analysis writes ONE aggregate CSV only. It does not export row-level
annotations, text, notes, original identifiers or individual sample mappings.
Keep the private reference and completed individual workbooks offline.
Compare the original non-blinded and new blinded rounds on the same 500
instances. Results are descriptive; the previous exposure to the items,
elapsed time, and differing conditions prevent causal identification of
the anchoring effect. No agreement-based stopping rule is imposed on the
blinded reassessment. The historical 0.81 Level-2 threshold is reported
separately from the new blinded audit.
"""

from __future__ import annotations
import argparse
import csv
import math
import random
import sys
import unicodedata
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

SEED = 42
N = 500
POPULATION = 50_250
CLASSES = ("bully", "not bully")
BASE = ["audit_id", "contentType", "caption_context",
        "parent_comment_context", "target_text"]
EXPERT_FIELDS = BASE + ["bullyLabel_validated", "notes"]
OLD = [f"level2Annotator{i}_original" for i in range(1, 4)]
PRIVATE_FIELDS = ["audit_id", "slno", *BASE[1:], "level1Majority",
                  *OLD, "level2Majority"]
PRIVATE_NAME = "BenCoDiC_Blind_Audit_PRIVATE_Original_Labels_Seed42.xlsx"
EXPERT_NAMES = [f"BenCoDiC_Blind_Audit_Expert_{i}_Seed42.xlsx"
                for i in range(1, 4)]
RESULT_NAME = "blind_annotation_audit_results.csv"

INSTRUCTIONS = [
    ("Sample", "Annotate every one of the 500 sampled captions, comments and replies. Enter one binary label for each target_text."),
    ("Independence", "Work independently. Do not consult other annotators, look up earlier annotations, or access the labeled corpus. Complete one pass and return the file without discussing decisions."),
    ("Context", "For a caption, assess target_text alone. For a comment, use caption_context. For a reply, use both caption_context and parent_comment_context. Context assists interpretation; label only the target_text."),
    ("Decision rule", "Use the same seven criteria from the original BenCoDiC annotation guidelines. Choose bully if at least one criterion is satisfied in context; otherwise choose not bully."),
    ("Seven criteria", "Target-directed profanity or slurs; direct personal attack; indirect personal attack; direct group or organizational attack; indirect group or organizational attack; explicit endorsement of bullying; derogatory emojis targeting a person, group or organization."),
    ("Boundary", "An identifiable target is required. Legitimate political criticism, disagreement, or non-targeted profanity alone is not sufficient. Repetition and power imbalance are not required. Do not infer intent beyond textual and contextual evidence."),
    ("Agreement replies", "Agreement, emojis, sarcasm and ambiguous expressions must be interpreted using the provided context. Explicit endorsement of harmful content can qualify as bully."),
    ("Entry", "Use the dropdown in bullyLabel_validated and choose bully or not bully. Notes are optional. Do not change audit_id, contentType or the text columns."),
    ("Return", "Complete all 500 binary labels before returning your workbook. Do not compare your decisions with the other experts."),
]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_rows(path, required, sheet=None, *, data_only=True, optional=()):
    """Read exact cell values, retaining the text in the original corpus."""
    path = Path(path)
    if path.suffix.lower() == ".csv":
        require(sheet is None, "Expected an Excel workbook, not CSV.")
        with path.open(encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            headers = reader.fieldnames or []
            require(len(headers) == len(set(headers)), f"{path.name}: duplicate columns.")
            require(set(required) <= set(headers), f"{path.name}: missing columns {set(required)-set(headers)}")
            fields = [*required, *(k for k in optional if k in headers)]
            return [{k: r[k] for k in fields} for r in reader]
    require(path.suffix.lower() in (".xlsx", ".xlsm"),
            f"{path.name}: expected XLSX, XLSM or CSV.")
    wb = load_workbook(path, read_only=True, data_only=data_only)
    try:
        ws = wb[sheet] if sheet else wb.worksheets[0]
        it = ws.iter_rows(values_only=True)
        headers = list(next(it))
        require(all(headers.count(k) == 1 for k in required),
                f"{path.name}: missing or duplicate required columns.")
        fields = [*required, *(k for k in optional if headers.count(k) == 1)]
        indices = [headers.index(k) for k in fields]
        rows = []
        for values in it:
            if all(v is None for v in values):
                continue
            rows.append({k: values[j] if j < len(values) else None
                         for k, j in zip(fields, indices)})
        return rows
    finally:
        wb.close()


def integer(value, field):
    require(not isinstance(value, bool) and value is not None,
            f"Invalid {field}: {value!r}")
    try:
        i = int(value)
    except (ValueError, TypeError, OverflowError):
        raise ValueError(f"Invalid {field}: {value!r}") from None
    require(str(value).strip() in (str(i), f"{i}.0") or value == i,
            f"Non-integer {field}: {value!r}")
    return i


def index_rows(rows, key, name):
    out = {}
    for row in rows:
        k = integer(row[key], key) if key == "slno" else row[key]
        require(k not in (None, ""), f"{name}: missing {key}")
        require(k not in out, f"{name}: duplicate {key} {k!r}")
        out[k] = row
    return out


def binary(value, description):
    require(isinstance(value, str) and value.strip().lower() in CLASSES,
            f"{description}: missing or invalid binary label {value!r}")
    return value.strip().lower()


def majority(labels):
    return "bully" if list(labels).count("bully") >= 2 else "not bully"


def text_value(row, description):
    v = row["text"]
    require(isinstance(v, str) and bool(v.strip()),
            f"Missing/non-text {description}")
    return v


def build_sample(corpus_path, level1_path, level2_path):
    """Join by slno, validate historical labels; fixed seed and sorted frame."""
    corpus_fields = ["slno", "contentType", "text", "parentSlno",
                     "grandparentSlno", "bullyLabel"]
    corpus = index_rows(read_rows(corpus_path, corpus_fields), "slno", "Corpus")
    print("Corpus read:", len(corpus), flush=True)
    annotators = ["annotator1", "annotator2", "annotator3"]
    l1 = index_rows(read_rows(level1_path, ["slno", *annotators, "level1Majority"]),
                    "slno", "Level-1")
    l2 = index_rows(read_rows(level2_path, ["slno", *annotators, "level2Majority"]),
                    "slno", "Level-2")
    require(len(corpus) == POPULATION, f"Expected {POPULATION} corpus rows.")
    require(set(corpus) == set(l1) == set(l2), "Corpus and annotation ID sets differ.")
    for k in corpus:
        for index, group in ((1, l1), (2, l2)):
            row = group[k]
            labels = [binary(row[a], f"Level-{index} slno {k}, {a}") for a in annotators]
            m = f"level{index}Majority"
            require(majority(labels) == binary(row[m], f"{m} slno {k}"),
                    f"Inconsistent {m} at slno {k}.")
            for a, label in zip(annotators, labels):
                row[a] = label
            row[m] = majority(labels)
        require(binary(corpus[k]["bullyLabel"], f"Corpus slno {k}") == l2[k]["level2Majority"],
                f"Corpus and Level-2 majority mismatch at slno {k}.")
    ids = random.Random(SEED).sample(sorted(corpus), N)
    sample = []
    for i, k in enumerate(ids, start=1):
        row = corpus[k]
        typ = row["contentType"]
        p = integer(row["parentSlno"], "parentSlno")
        g = integer(row["grandparentSlno"], "grandparentSlno")
        caption, parent = None, None
        if typ == "caption":
            require(p == g == k, f"Invalid caption hierarchy at {k}.")
        elif typ == "comment":
            require(p == g and p in corpus and corpus[p]["contentType"] == "caption",
                    f"Invalid comment hierarchy at {k}.")
            caption = text_value(corpus[p], f"caption {p}")
        elif typ == "reply":
            require(p in corpus and g in corpus
                    and corpus[p]["contentType"] == "comment"
                    and corpus[g]["contentType"] == "caption"
                    and integer(corpus[p]["parentSlno"], "parentSlno") == g
                    and integer(corpus[p]["grandparentSlno"], "grandparentSlno") == g,
                    f"Invalid reply hierarchy at {k}.")
            caption = text_value(corpus[g], f"caption {g}")
            parent = text_value(corpus[p], f"parent {p}")
        else:
            raise ValueError(f"Unexpected contentType at {k}: {typ!r}")
        sample.append({
            "audit_id": f"B{i:03d}", "slno": k, "contentType": typ,
            "caption_context": caption, "parent_comment_context": parent,
            "target_text": text_value(row, f"target {k}"),
            "level1Majority": l1[k]["level1Majority"],
            **{field: l2[k][a] for field, a in zip(OLD, annotators)},
            "level2Majority": l2[k]["level2Majority"],
        })
    return sample


def sample_info(rows, sources):
    types = Counter(r["contentType"] for r in rows)
    original = Counter(r["level2Majority"] for r in rows)
    return [
        ("Confidentiality", "AUTHOR ONLY. Do not send this workbook, original serial numbers or original labels to the expert annotators."),
        ("Population", POPULATION),
        ("Sample design", "Simple random sampling without replacement from all corpus serial numbers sorted in ascending order. No stratification or label-based selection."),
        ("Random seed", SEED),
        ("Reproducibility", "Python random.Random(42).sample(sorted(slno), 500); assign B001–B500 in draw order."),
        ("Sample size", N),
        ("Content types", ", ".join(f"{t}: {types[t]}" for t in ("caption", "comment", "reply"))),
        ("Original Level-2 majority", ", ".join(f"{c}: {original[c]}" for c in CLASSES)),
        ("Corpus source", Path(sources[0]).name),
        ("Historical Level-1 source", Path(sources[1]).name),
        ("Historical Level-2 source", Path(sources[2]).name),
        ("Expert mapping", "Expert_1 corresponds to original Level-2 annotator1, Expert_2 to annotator2, Expert_3 to annotator3. Verify real-person assignments."),
        ("Join key", "audit_id is identical across all four files. slno is the original corpus identifier and is author-only."),
        ("Analysis", "Keep individual blind labels before any discussion. Compare historical and blind agreement on the same 500 instances. Export aggregate statistics only."),
    ]


def write_xlsx(path, sheet_name, fields, rows, guide_name, guide_title, guide_rows, blind):
    """Portable Excel writer for local Python/Colab; text is always literal."""
    wb = Workbook()
    ws = wb.active
    ws.title = sheet_name
    ws.sheet_view.showGridLines = False
    ws.freeze_panes = "A2"
    fmt = "Noto Sans Bengali"
    dark = PatternFill("solid", fgColor="233B50")
    light = PatternFill("solid", fgColor="F0F5F8")
    yellow = PatternFill("solid", fgColor="FFF2CC")
    widths = {"audit_id": 12, "slno": 11, "contentType": 14,
              "caption_context": 51, "parent_comment_context": 51,
              "target_text": 60, "bullyLabel_validated": 23, "notes": 32,
              "level1Majority": 20, "level2Majority": 20,
              **{x: 26 for x in OLD}}
    ws.append(fields)
    for j, field in enumerate(fields, 1):
        c = ws.cell(1, j)
        c.font = Font(name=fmt, bold=True, color="FFFFFF", size=10)
        c.fill = dark
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        ws.column_dimensions[get_column_letter(j)].width = widths[field]
    ws.row_dimensions[1].height = 32
    for ri, row in enumerate(rows, 2):
        longest = 1
        for j, field in enumerate(fields, 1):
            v = row.get(field)
            cell = ws.cell(ri, j, v)
            if isinstance(v, str):
                cell.data_type = "s"  # preserve literal source text, including '='
            cell.font = Font(name=fmt, size=10, color="212D36")
            narrative = field in ("target_text", "caption_context", "parent_comment_context", "notes")
            cell.alignment = Alignment(vertical="center", horizontal="left" if narrative else "center", wrap_text=True)
            if field in ("bullyLabel_validated", "notes"):
                cell.fill = yellow
            elif ri % 2 == 1:
                cell.fill = light
            if narrative and v:
                length = sum(max(1, math.ceil(sum(not unicodedata.combining(ch) for ch in line) / (52 if field=="target_text" else 44))) for line in str(v).split("\n"))
                longest = max(longest, length)
        ws.row_dimensions[ri].height = min(400, max(27, 19*longest+8))
    if blind:
        dv = DataValidation(type="list", formula1='"bully,not bully"', allow_blank=True)
        dv.showErrorMessage = True
        dv.errorTitle = "Invalid binary label"
        dv.error = "Select bully or not bully."
        ws.add_data_validation(dv)
        dv.add(f"F2:F{len(rows)+1}")
    guide = wb.create_sheet(guide_name)
    guide.sheet_view.showGridLines = False
    guide.column_dimensions["A"].width = 2.8
    guide.column_dimensions["B"].width = 28
    guide.column_dimensions["C"].width = 100
    guide["B2"] = guide_title
    guide["B2"].font = Font(name=fmt, size=14, bold=True, color="233B50")
    guide["B3"] = guide_name
    guide["B3"].font = Font(name=fmt, size=10, italic=True, color="233B50")
    guide["B5"] = "Task"
    guide["C5"] = "Instructions"
    for c in guide[5][1:3]:
        c.fill = dark
        c.font = Font(name=fmt, size=10, bold=True, color="FFFFFF")
    for ri, (key, value) in enumerate(guide_rows, 6):
        for col, v in [(2, key), (3, value)]:
            c = guide.cell(ri, col, v)
            if isinstance(v, str):
                c.data_type = "s"
            c.font = Font(name=fmt, size=10, bold=(col == 2))
            c.alignment = Alignment(vertical="center", wrap_text=True)
            if ri % 2 == 1:
                c.fill = light
        guide.row_dimensions[ri].height = max(26, 18*math.ceil(len(str(value))/100)+9)
    wb.save(path)


def prepare(corpus, level1, level2, outdir):
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    paths = [outdir / filename for filename in [*EXPERT_NAMES, PRIVATE_NAME]]
    require(not any(p.exists() for p in paths),
            "Output files already exist. Use a new directory to avoid overwriting annotation work.")
    rows = build_sample(corpus, level1, level2)
    for path in paths[:3]:
        write_xlsx(path, "Annotation", EXPERT_FIELDS, rows, "Instructions",
                   "Independent binary cyberbullying annotation", INSTRUCTIONS, True)
    write_xlsx(paths[3], "Original labels", PRIVATE_FIELDS, rows, "Sample info",
               "PRIVATE: author reference only", sample_info(rows, [corpus, level1, level2]), False)
    print(f"Seed {SEED}, n={N}; content types: {dict(Counter(r['contentType'] for r in rows))}")
    print("All four files written. Send only the three expert files.")
    return paths


def ratio(numerator, denominator):
    return float(numerator / denominator) if denominator != 0 else float("nan")


def multi_rater(matrix):
    """Nominal alpha (without replacement) and Fleiss' kappa for 3 complete ratings."""
    matrix = np.asarray(matrix, dtype=int)
    require(matrix.ndim == 2 and matrix.shape[1] == 3
            and len(matrix) > 0 and np.isin(matrix, [0, 1]).all(), "Invalid rating matrix.")
    n, m = matrix.shape
    n_b = matrix.sum(axis=1)
    n_n = m - n_b
    observed = float(np.mean((n_b*(n_b-1)+n_n*(n_n-1))/(m*(m-1))))
    total_b = int(n_b.sum())
    total = n*m
    total_n = total - total_b
    p_b = total_b/total
    expected = p_b**2 + (1-p_b)**2
    exp_disagreement = ratio(2*total_b*total_n, total*(total-1))
    return {
        "unanimous_count": int(np.sum((n_b == 0) | (n_b == m))),
        "unanimous_agreement_pct": float(np.mean((n_b == 0) | (n_b == m))*100),
        "split_2_to_1_count": int(np.sum((n_b > 0) & (n_b < m))),
        "mean_pairwise_agreement_pct": 100*observed,
        "fleiss_kappa": ratio(observed-expected, 1-expected),
        "krippendorff_alpha_nominal": 1-ratio(1-observed, exp_disagreement),
        "bully_votes": total_b,
        "not_bully_votes": total_n,
        "majority_bully_count": int(np.sum(n_b >= 2)),
        "majority_not_bully_count": int(np.sum(n_b < 2)),
    }


def paired_metrics(a, b):
    """Symmetric class agreement and Cohen's kappa; a=earlier, b=later."""
    a, b = np.asarray(a, dtype=int), np.asarray(b, dtype=int)
    require(a.shape == b.shape and a.ndim == 1 and len(a) > 0, "Unpaired labels.")
    bb = int(np.sum((a == 1) & (b == 1)))
    bn = int(np.sum((a == 1) & (b == 0)))
    nb = int(np.sum((a == 0) & (b == 1)))
    nn = int(np.sum((a == 0) & (b == 0)))
    n = len(a)
    po = (bb+nn)/n
    p, q = (bb+bn)/n, (bb+nb)/n
    pe = p*q+(1-p)*(1-q)
    return {
        "agreement_count": bb+nn,
        "agreement_pct": 100*po,
        "cohen_kappa": ratio(po-pe, 1-pe),
        "symmetric_bully_agreement_pct": 100*ratio(2*bb, 2*bb+bn+nb),
        "symmetric_not_bully_agreement_pct": 100*ratio(2*nn, 2*nn+bn+nb),
        "changed_count": bn+nb,
        "changed_pct": 100*(bn+nb)/n,
        "bully_to_bully": bb, "bully_to_not_bully": bn,
        "not_bully_to_bully": nb, "not_bully_to_not_bully": nn,
    }


def match_text(actual, expected):
    # Treat blank Excel cells and empty string as equivalent only.
    return ("" if actual is None else actual) == ("" if expected is None else expected)


def full_corpus_audit(level1, level2, ref, ids):
    """Reproduce the original agreement, group checks and majority transitions."""
    annotators = ["annotator1", "annotator2", "annotator3"]
    a = index_rows(read_rows(level1, ["slno", "group", *annotators, "level1Majority"]),
                   "slno", "Level-1")
    b = index_rows(read_rows(level2, ["slno", *annotators, "level2Majority"]),
                   "slno", "Level-2")
    require(len(a) == len(b) == POPULATION and set(a) == set(b),
            "Historical annotation ID sets or population size differ.")
    frame = sorted(a)
    expected = random.Random(SEED).sample(frame, N)
    require([integer(ref[k]["slno"], "slno") for k in ids] == expected,
            "Private reference is not the exact seed-42 sample in draw order.")
    matrix1, matrix2, groups = [], [], defaultdict(list)
    for slno in frame:
        item1 = [binary(a[slno][v], f"Level-1 {slno} {v}") for v in annotators]
        item2 = [binary(b[slno][v], f"Level-2 {slno} {v}") for v in annotators]
        require(majority(item1) == binary(a[slno]["level1Majority"], f"Level-1 {slno}"),
                f"Level-1 majority mismatch at {slno}.")
        require(majority(item2) == binary(b[slno]["level2Majority"], f"Level-2 {slno}"),
                f"Level-2 majority mismatch at {slno}.")
        row1 = [int(x == "bully") for x in item1]
        row2 = [int(x == "bully") for x in item2]
        matrix1.append(row1)
        matrix2.append(row2)
        group = a[slno]["group"]
        require(isinstance(group, str) and group.strip(), "Missing Level-1 group.")
        groups[group].append(row1)
    require(len(groups) == 17, "Expected 17 Level-1 groups.")
    for k in ids:
        v = ref[k]
        slno = integer(v["slno"], "slno")
        require(binary(v["level1Majority"], k) == binary(a[slno]["level1Majority"], slno),
                f"Sample Level-1 majority mismatch: {k}.")
        require(binary(v["level2Majority"], k) == binary(b[slno]["level2Majority"], slno),
                f"Sample Level-2 majority mismatch: {k}.")
        for c, field in zip(OLD, annotators):
            require(binary(v[c], k) == binary(b[slno][field], slno),
                    f"Sample individual historical label mismatch: {k}.")
    a1, a2 = np.asarray(matrix1), np.asarray(matrix2)
    stats = [multi_rater(rows) for rows in groups.values()]
    kappas = [g["fleiss_kappa"] for g in stats]
    alphas = [g["krippendorff_alpha_nominal"] for g in stats]
    require(all(np.isfinite(k) for k in kappas + alphas), "Undefined group agreement.")
    return {
        "full_corpus_level1": multi_rater(a1),
        "full_corpus_level2_non_blinded": multi_rater(a2),
        "full_corpus_level1_vs_final_majority": paired_metrics(a1.sum(axis=1) >= 2, a2.sum(axis=1) >= 2),
        "full_corpus_level1_group_summary": {
            "group_count": len(groups),
            "minimum_fleiss_kappa": min(kappas),
            "maximum_fleiss_kappa": max(kappas),
            "minimum_krippendorff_alpha": min(alphas),
            "maximum_krippendorff_alpha": max(alphas),
            "groups_fleiss_kappa_below_0_81": sum(k < 0.81 for k in kappas),
            "groups_krippendorff_alpha_below_0_81": sum(k < 0.81 for k in alphas),
        },
    }


def analyze(reference, expert1, expert2, expert3, outdir, level1=None, level2=None):
    """Check exact sample correspondence before aggregating; no row-level export."""
    ref = index_rows(read_rows(reference, PRIVATE_FIELDS, "Original labels", data_only=False),
                     "audit_id", "Private reference")
    ids = [f"B{i:03d}" for i in range(1, N+1)]
    require(set(ref) == set(ids), "Private reference must contain B001–B500 exactly.")
    require(len({integer(ref[k]["slno"], "slno") for k in ids}) == N, "Duplicate private slno.")
    wb = load_workbook(reference, read_only=True, data_only=True)
    try:
        info = {r[1]: r[2] for r in wb["Sample info"].iter_rows(values_only=True)
                if len(r) >= 3 and r[1] is not None}
        require(integer(info.get("Random seed"), "Random seed") == SEED, "Private reference must use seed 42.")
    finally:
        wb.close()
    old, new = [], []
    for k in ids:
        labels = [binary(ref[k][c], f"Original {k} {c}") for c in OLD]
        require(majority(labels) == binary(ref[k]["level2Majority"], f"{k} Level-2 majority"),
                f"Original majority mismatch: {k}.")
        old.append([int(v == "bully") for v in labels])
    for j, path in enumerate([expert1, expert2, expert3], 1):
        # Files returned as .xlsm are read without ever running macros.
        # Notes are optional; an appended historical column is checked if present,
        # but historical labels used in calculations always come from the reference.
        expert = index_rows(read_rows(path, BASE + ["bullyLabel_validated"],
                                     "Annotation", data_only=False, optional=(OLD[j-1],)),
                            "audit_id", f"Expert {j}")
        require(set(expert) == set(ids), f"Expert {j}: missing/extra audit IDs.")
        mismatches = [k for k in ids if not all(match_text(expert[k][c], ref[k][c]) for c in BASE[1:])]
        require(not mismatches, f"Expert {j}: sample/context differs for {mismatches[:10]}; check seed and file.")
        for k in ids:
            if OLD[j-1] in expert[k]:
                require(binary(expert[k][OLD[j-1]], f"Expert {j} {k} appended historical label")
                        == binary(ref[k][OLD[j-1]], f"Reference {k}"),
                        f"Appended historical label does not match the private reference: {k}.")
        new.append([int(binary(expert[k]["bullyLabel_validated"], f"Expert {j} {k}") == "bully")
                    for k in ids])
    old, new = np.array(old, dtype=int), np.array(new, dtype=int).T
    earlier, later = multi_rater(old), multi_rater(new)
    results = []
    def record(scope, metric, value, unit, n_items=N, seed=SEED):
        # Values remain unrounded in CSV; NaN denotes an undefined measure.
        results.append({"seed": seed, "n_items": n_items, "scope": scope,
                        "metric": metric, "value": value, "unit": unit})
    def emit(scope, measures, n_items=N, seed=SEED):
        for metric, value in measures.items():
            unit = ("percent" if metric.endswith("_pct") else
                    "coefficient" if ("kappa" in metric or "alpha" in metric) and not metric.startswith("groups_") else "count")
            record(scope, metric, value, unit, n_items, seed)
    for t in ("caption", "comment", "reply"):
        record("sample_composition", t, sum(ref[k]["contentType"] == t for k in ids), "count")
    emit("original_non_blinded", earlier)
    emit("new_blinded", later)
    for metric in earlier:
        unit = "percentage_points" if metric.endswith("_pct") else (
            "coefficient" if "kappa" in metric or "alpha" in metric else "count")
        record("blinded_minus_original", metric, later[metric]-earlier[metric], unit)
    for j in range(3):
        emit(f"expert_{j+1}_original_vs_blinded", paired_metrics(old[:, j], new[:, j]))
    for i, j in combinations(range(3), 2):
        emit(f"original_experts_{i+1}_{j+1}", paired_metrics(old[:, i], old[:, j]))
        emit(f"blinded_experts_{i+1}_{j+1}", paired_metrics(new[:, i], new[:, j]))
    emit("original_vs_blinded_majority", paired_metrics(old.sum(axis=1) >= 2, new.sum(axis=1) >= 2))
    l1 = np.array([binary(ref[k]["level1Majority"], f"{k} Level-1 majority") == "bully" for k in ids])
    emit("level1_majority_vs_original_level2_majority", paired_metrics(l1, old.sum(axis=1) >= 2))
    emit("level1_majority_vs_blinded_level2_majority", paired_metrics(l1, new.sum(axis=1) >= 2))
    # Flattened decisions are descriptive counts over 1,500 ratings of 500 items.
    emit("all_expert_decisions_original_vs_blinded", paired_metrics(old.ravel(), new.ravel()))
    repeated_l1 = np.repeat(l1, 3)
    emit("level1_majority_vs_original_individual_decisions", paired_metrics(repeated_l1, old.ravel()))
    emit("level1_majority_vs_blinded_individual_decisions", paired_metrics(repeated_l1, new.ravel()))
    old_majority = old.sum(axis=1) >= 2
    new_majority = new.sum(axis=1) >= 2
    old_align, new_align = old_majority == l1, new_majority == l1
    record("level1_alignment", "original_agree_blinded_disagree_count", int(np.sum(old_align & ~new_align)), "count")
    record("level1_alignment", "original_disagree_blinded_agree_count", int(np.sum(~old_align & new_align)), "count")
    record("level1_alignment", "blinded_minus_original_agreement", 100*(np.mean(new_align)-np.mean(old_align)), "percentage_points")
    require((level1 is None) == (level2 is None), "Provide both historical annotation files, or neither.")
    if level1 is not None:
        for label, values in full_corpus_audit(level1, level2, ref, ids).items():
            emit(label, values, n_items=POPULATION, seed="")
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    output = outdir / RESULT_NAME
    require(not output.exists(), "Aggregate output already exists. Use a new output directory.")
    with output.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["seed", "n_items", "scope", "metric", "value", "unit"])
        writer.writeheader()
        writer.writerows(results)
    print("Inter-annotator agreement (same 500 items)")
    print(f"{'Metric':36} {'Original':>12} {'Blinded':>12} {'Difference':>12}")
    for metric in ["unanimous_agreement_pct", "mean_pairwise_agreement_pct", "fleiss_kappa", "krippendorff_alpha_nominal"]:
        print(f"{metric:36} {earlier[metric]:12.4f} {later[metric]:12.4f} {later[metric]-earlier[metric]:12.4f}")
    print("Saved aggregate CSV:", output)
    return output


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="mode", required=True)
    prep = sub.add_parser("prepare")
    for x in ["corpus", "level1", "level2"]:
        prep.add_argument("--"+x, required=True)
    prep.add_argument("--outdir", required=True)
    ana = sub.add_parser("analyze")
    for x in ["reference", "expert1", "expert2", "expert3"]:
        ana.add_argument("--"+x, required=True)
    ana.add_argument("--outdir", required=True)
    ana.add_argument("--level1", help="Original Level-1 annotation file (for full-corpus audit)")
    ana.add_argument("--level2", help="Original Level-2 annotation file (for full-corpus audit)")
    args = p.parse_args()
    if args.mode == "prepare":
        prepare(args.corpus, args.level1, args.level2, args.outdir)
    else:
        analyze(args.reference, args.expert1, args.expert2, args.expert3, args.outdir, args.level1, args.level2)


if __name__ == "__main__":
    main()
