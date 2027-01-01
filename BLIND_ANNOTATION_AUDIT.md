# Binary Annotation Reliability Audit

This document reports the original two-tier binary annotation agreement across all 50,250 BenCoDiC instances and the subsequent blinded Level-2 reassessment of a random sample of 500 instances. The reassessment evaluates label stability and the potential influence of the original Level-1 primary labels. It does not establish a causal estimate of anchoring bias or an independent ground truth.

## 1. Original annotation procedure

At Level-1, 51 annotators were organized into 17 groups of three. Each textual instance was independently annotated by the three members of its assigned group. Majority voting generated the Level-1 primary binary label.

Three domain experts (none of whom is an author of the manuscript) subsequently reviewed each instance in Level-2. Each expert received the text, relevant conversational context and the Level-1 primary label. The experts assigned their own binary labels without consulting one another, but they were not blinded to the primary label. The historical Level-2 procedure specified additional guideline-based training and reassessment if agreement fell below 0.81; this acted as a stopping criterion. Majority voting on the Level-2 decisions determined the final corpus labels. The Level-1 results are the primary independent inter-annotator agreement estimates, whereas the original Level-2 results are non-blinded inter-annotator agreement estimates.

## 2. Original inter-annotator agreement (full corpus)

The following estimates were recomputed from the original individual annotation files. Level-1 agreement is pooled over items, each with three ratings from its assigned group; the identities of raters vary across groups.

| Measure | Level-1 (independent) | Level-2 (non-blinded) |
|---|---:|---:|
| Instances | 50,250 | 50,250 |
| Fleiss' kappa | 0.8071 | 0.8601 |
| Krippendorff's nominal alpha | 0.8071 | 0.8601 |
| Unanimous decisions (3–0) | 43,286 (86.14%) | 45,158 (89.87%) |
| Split decisions (2–1) | 6,964 (13.86%) | 5,092 (10.13%) |
| Mean pairwise agreement | 90.76% | 93.24% |

At Level-1, group-wise Fleiss' kappa ranged from 0.7425 to 0.8492, and group-wise nominal alpha ranged from 0.7426 to 0.8492. Seven of the 17 groups had agreement coefficients below 0.81. The pooled Level-1 value (0.8071, rounded to 0.81) does not imply that every group met the Level-2 stopping criterion.

The higher agreement in the original Level-2 round should not be interpreted as a fully independent improvement in annotation reliability because the experts saw the Level-1 primary labels and the original Level-2 annotation procedure used an agreement-based stopping criterion.

## 3. Level-1 majority versus final Level-2 majority (full corpus)

Rows are the Level-1 primary majority labels. Columns are the final Level-2 majority labels.

| Level-1 majority | Final bully | Final not bully | Total |
|---|---:|---:|---:|
| bully | 28,801 | 1,998 | 30,799 |
| not bully | 1,282 | 18,169 | 19,451 |
| Total | 30,083 | 20,167 | 50,250 |

| Measure | Result |
|---|---:|
| Matching majority labels | 46,970 |
| Overall agreement | 93.47% |
| Cohen's kappa | 0.8634 |
| Symmetric class-specific agreement: bully | 94.61% |
| Symmetric class-specific agreement: not bully | 91.72% |
| Changed majority labels | 3,280 (6.53%) |

The symmetric class-specific agreement for a class c is twice the count assigned to c by both labeling rounds, divided by the sum of the counts assigned to c in each round. In the table, bully agreement is 2 × 28,801 / (2 × 28,801 + 1,998 + 1,282), and not-bully agreement is 2 × 18,169 / (2 × 18,169 + 1,998 + 1,282). These are agreement measures, not independent accuracy estimates.

## 4. Blinded reassessment protocol

- Population: all 50,250 instances in the updated corpus (including captions, comments and replies).
- Sampling: simple random sampling without replacement on the actual corpus serial numbers (`slno`) sorted in ascending order, with Python's `random.Random(42).sample(sorted(slno), 500)`.
- Sample composition: 1 caption, 444 comments and 55 replies. The sample was not stratified or selected by the original binary labels.
- Raters: the same three Level-2 domain experts, each reassessing the identical 500 instances independently.
- Information supplied: sampled target text, the caption for a comment, and both the caption and parent comment for a reply, as applicable; the same documented binary annotation criteria.
- Blinding: the distributed workbooks excluded all previous labels and original corpus serial numbers. The experts did not see original Level-1 or Level-2 labels during reassessment. Historical individual labels were appended to the returned workbooks by the authors only after receiving the independently completed annotations.
- Procedure: the experts completed a single reassessment pass, without consulting one another or repeating annotation to meet an agreement threshold. No adjudication was applied before calculating agreement.
- Integrity checks: 500 unique audit IDs were present in each returned file, all 1,500 binary decisions were valid and complete, and all sampled texts and conversational contexts matched the author-only reference. The historical individual labels in the returned workbooks matched the private reference. The analysis also checked the seed-42 draw against the original annotation identifier sets and matched historical individual and majority labels by `slno`.

## 5. Blinded reassessment results (same 500 instances)

### 5.1 Within-round inter-annotator agreement

Both columns are calculated on the identical 500 instances using the individual labels of the same three experts.

| Measure | Original Level-2 (non-blinded) | Blinded reassessment | Blinded minus original |
|---|---:|---:|---:|
| Fleiss' kappa | 0.8734 | 0.8447 | −0.0286 |
| Krippendorff's nominal alpha | 0.8734 | 0.8448 | −0.0286 |
| Unanimous decisions (3–0), n (%) | 454 (90.80%) | 443 (88.60%) | −11 (−2.20 pp) |
| Split decisions (2–1), n (%) | 46 (9.20%) | 57 (11.40%) | +11 (+2.20 pp) |
| Mean pairwise agreement | 93.87% | 92.40% | −1.47 pp |

Differences are calculated before rounding. Mean pairwise agreement averages the agreement of the three expert pairs across items; unanimous agreement requires all three experts to agree on an item.

### 5.2 Consistency of individual decisions

| Expert | Decisions compared | Matching decisions | Changed decisions | Agreement | Cohen's kappa |
|---|---:|---:|---:|---:|---:|
| 1 | 500 | 490 | 10 | 98.00% | 0.9590 |
| 2 | 500 | 488 | 12 | 97.60% | 0.9508 |
| 3 | 500 | 492 | 8 | 98.40% | 0.9671 |
| Total | 1,500 | 1,470 | 30 | 98.00% | — |

The pooled percentage is descriptive over 1,500 decisions for 500 items, not 1,500 independent observations.

### 5.3 Majority-label consistency

| Original Level-2 majority | Blinded bully | Blinded not bully | Total |
|---|---:|---:|---:|
| bully | 291 | 4 | 295 |
| not bully | 1 | 204 | 205 |
| Total | 292 | 208 | 500 |

The two majority labels matched for 495 of 500 instances (99.00%; Cohen's kappa = 0.9794). The labels differed for five instances (1.00%), comprising four bully-to-not-bully changes and one not-bully-to-bully change.

### 5.4 Agreement with the Level-1 primary labels

| Comparison on the 500-instance sample | Matches | Agreement |
|---|---:|---:|
| Level-1 majority versus original Level-2 majority | 466/500 | 93.20% |
| Level-1 majority versus blinded Level-2 majority | 461/500 | 92.20% |

All five majority-label changes moved away from the corresponding Level-1 primary label. Agreement with the Level-1 majority decreased by 1.00 percentage point after blinding. At the individual-decision level, agreement with the Level-1 majority declined from 1,352/1,500 (90.13%) to 1,336/1,500 (89.07%).

These results show high observed label stability and a modest decrease in agreement after hiding the previous labels. The directional reduction in agreement with the Level-1 majority is consistent with a limited observable influence of potential anchoring in this reassessment. It does not measure an exact percentage of anchoring bias.

## 6. Interpretation and limitations

The original Level-2 figures remain non-blinded agreement estimates; the blinded reassessment is a separate sensitivity audit, not a replacement for the independently obtained Level-1 agreement. The comparison is paired on items and raters, but the same experts previously reviewed these instances. Prior exposure, ordinary within-rater variability, elapsed time and differences in annotation conditions, including the original agreement-based stopping criterion, cannot be separated from the influence of seeing the primary labels. Therefore, neither the majority-label change rate nor the decline in alignment with Level-1 is a causal estimate of anchoring bias.

The results describe the sampled instances, which include only one caption and are predominantly comments. The audit does not provide reliable separate estimates by content type. No universally established threshold for negligible anchoring is assumed; the numerical differences are descriptive. The blinded labels serve as a reliability reassessment, not an independently adjudicated replacement gold standard. The original final binary corpus labels and their published distribution are retained.

## 7. Reproducibility and released evidence

- `code/blind_annotation_audit.py`: deterministic sample preparation and aggregate analysis, including the full-corpus Level-1/Level-2 agreement, group summary, majority-label cross-tabulation, and the paired 500-instance reassessment comparison.
- `results/blind_annotation_audit_results.csv`: aggregate statistics; `seed` is blank for the full-corpus statistics, `n_items` is the number of textual instances, and `unit` distinguishes counts, percentages, coefficients and percentage-point differences. For individual-decision scopes, counts and percentages refer to 1,500 ratings of the 500 items when all three experts are pooled.

The public corpus's stable `slno` values and the documented seed permit reproduction of the sample selection. The original individual annotation workbooks, private reference, and completed reassessment files are retained by the authors and are not included in the public repository. Consequently, users can reproduce selection and inspect the aggregate results, but exact recomputation of all agreement statistics requires those private annotation inputs.

### Running the script with the private inputs

Install the dependencies:

```bash
pip install numpy openpyxl
```

Preparation (use an unused output directory):

```bash
python code/blind_annotation_audit.py prepare \
  --corpus bencodic-corpus-v1.csv \
  --level1 private/All_Groups_Level_1_Annotation.xlsx \
  --level2 private/Level_2_Annotation.xlsx \
  --outdir private/blind_audit_seed42
```

Analysis after the independent reassessment:

```bash
python code/blind_annotation_audit.py analyze \
  --reference private/blind_audit_seed42/BenCoDiC_Blind_Audit_PRIVATE_Original_Labels_Seed42.xlsx \
  --expert1 private/BenCoDiC_Blind_Audit_Expert_1_Seed42.xlsm \
  --expert2 private/BenCoDiC_Blind_Audit_Expert_2_Seed42.xlsm \
  --expert3 private/BenCoDiC_Blind_Audit_Expert_3_Seed42.xlsm \
  --level1 private/All_Groups_Level_1_Annotation.xlsx \
  --level2 private/Level_2_Annotation.xlsx \
  --outdir local_audit_results
```

The script reads Excel cell values without executing macros, validates sample correspondence, and writes one aggregate results CSV. It does not export sample-level labels, text, IDs or notes. The private input filenames in these commands refer to author-held files and are not public repository dependencies.
