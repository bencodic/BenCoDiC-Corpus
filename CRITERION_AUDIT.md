# BenCoDiC retrospective criterion-level assessment

## Purpose and scope

The seven criteria (Cat1–Cat7) in [ANNOTATION_GUIDELINES.md](ANNOTATION_GUIDELINES.md) describe the operational definition of contextually interpreted, target-directed abusive or aggressive content and its explicit endorsement. They are non-mutually exclusive decision criteria, not seven mutually exclusive classes. The released corpus retains its original binary `bullyLabel` field; this assessment documents criterion frequencies retrospectively and does not add criterion labels to the full corpus or change any original binary label.

The criteria do not establish repeated bullying against the same target, power imbalance, intent beyond observable evidence, or the status of an account holder as a perpetrator. Political criticism, disagreement, and calls for lawful accountability are not sufficient on their own. For indirect attacks there must be contextual evidence of target-directed mockery or disparagement. For Cat6, agreement qualifies only when it endorses a bullying statement; for Cat7, emojis qualify only when they function as a targeted insult.

## Sampling and assessment

- Population: 50,250 textual instances (captions, comments and replies).
- Sampling: reuse of the same 300-record simple random sample drawn without replacement for auxiliary metadata validation (see [AUXILIARY_METADATA_AUDIT.md](AUXILIARY_METADATA_AUDIT.md)). The draw uses Python's `random.Random(42).sample(sorted(slno), 300)` with integer corpus serial numbers.
- Sample composition: 273 comments, 27 replies, and no captions. All content types were eligible; no caption happened to be selected.
- Assessor: the senior Level-2 domain expert, who also served as adjudicator in the auxiliary metadata audit and is not an author of the manuscript.
- Information supplied: the target text, the associated caption and, where applicable, the parent comment, plus the seven assessment criteria and instructions. The distributed workbook did not include original binary labels or private reference labels; the expert was instructed not to consult prior labels, auxiliary audit decisions or AI assessments.
- Procedure: a separate Yes/No/Uncertain decision for each criterion per instance. More than one criterion could be marked Yes. The original binary labels were withheld during the assessment and joined afterward by audit ID for descriptive comparison.
- Integrity checks: all 300 audit IDs, target texts, content types and contextual fields matched the private sample reference; its serial numbers in audit-ID order matched the seed-42 draw from the corpus. All 2,100 decisions were complete, with no Uncertain assignments.

## Frequencies

| Criterion | Description | Yes | No | Uncertain | % of all 300 | % of 181 original bully |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Cat1 | Profanity or Slurs | 15 | 285 | 0 | 5.00 | 8.29 |
| Cat2 | Direct Personal Attack | 47 | 253 | 0 | 15.67 | 25.97 |
| Cat3 | Indirect Personal Attack | 53 | 247 | 0 | 17.67 | 29.28 |
| Cat4 | Direct Group or Organizational Attack | 41 | 259 | 0 | 13.67 | 22.65 |
| Cat5 | Indirect Group or Organizational Attack | 58 | 242 | 0 | 19.33 | 32.04 |
| Cat6 | Support for Bullying Statements | 4 | 296 | 0 | 1.33 | 2.21 |
| Cat7 | Insult through Negative Emojis | 15 | 285 | 0 | 5.00 | 8.29 |

Each frequency counts the number of sampled instances satisfying the corresponding criterion. The denominators are either all 300 sampled instances or the 181 instances bearing the original `bully` label. There were 233 Yes assignments overall (1,867 No, zero Uncertain). Percentages may sum to more than 100% for the original-bully subset because individual instances can meet multiple criteria.

## Criterion overlap

| Number of criteria marked Yes | Instances | % of all 300 |
| ---: | ---: | ---: |
| 0 | 119 | 39.67 |
| 1 | 135 | 45.00 |
| 2 | 41 | 13.67 |
| 3 | 4 | 1.33 |
| 4 | 1 | 0.33 |
| 5–7 | 0 | 0.00 |
| Total | 300 | 100.00 |

At least one criterion was satisfied in 181 instances (60.33%); 46 instances satisfied multiple criteria (15.33% of the sample and 25.41% of the 181 original bully instances).

## Retrospective comparison with the original binary labels

| Original label | At least one Yes | All seven No | Total |
| --- | ---: | ---: | ---: |
| bully | 181 | 0 | 181 |
| not bully | 0 | 119 | 119 |
| Total | 181 | 119 | 300 |

The observed correspondence was complete in the examined sample. This is a descriptive within-sample consistency result, not an independent estimate of annotation accuracy, criterion-specific inter-annotator agreement or evidence of longitudinal bullying. The criterion audit did not change the existing binary labels.

## Interpretation and limitations

Cat5 and Cat3 were the most frequent criterion assignments in the examined sample. Indirect attacks therefore warrant attention when interpreting contextual political discourse. These frequencies are estimates from a sample, not criterion annotations for the entire corpus. The single assessor participated in the original Level-2 annotation and auxiliary metadata adjudication, and the same 300-record sample was reused. Prior familiarity cannot be ruled out despite withholding original binary labels in this assessment. Criterion-specific inter-annotator reliability was not measured. No caption was selected in this draw, so no caption-specific inference is supported. The assessment does not establish the validity of a broader behavioral definition of cyberbullying or eliminate contextual ambiguity.

User-level analyses must be limited to observed account-level contributions and explicitly defined association measures. A content label, posting frequency, or similarity-based network edge is not evidence that a person is a cyberbullying perpetrator or that two accounts coordinate harmful behavior. The resource should not be used to re-identify, publicly accuse, profile for punitive action, or automatically sanction individuals solely on the basis of these labels or network measures.

## Reproducibility

- [results/bencodic_criterion_audit_frequencies.csv](results/bencodic_criterion_audit_frequencies.csv): seven criterion-level aggregate rows.
- [results/bencodic_criterion_audit_summary.csv](results/bencodic_criterion_audit_summary.csv): sample composition, completeness, criterion overlap and descriptive binary-label consistency.
- [code/analyze_criterion_audit.py](code/analyze_criterion_audit.py): reproducible analysis of the completed expert workbook and the private author reference against the released corpus; validates sample selection, context matching and categorical judgments.

The two workbooks are author-retained private inputs. The public outputs contain aggregate statistics only and do not contain sample-wise criterion labels, raw text, or channel identifiers. With access to the private workbooks, run from the repository root:

```bash
pip install openpyxl
python code/analyze_criterion_audit.py \
  --expert /path/to/BenCoDiC_Criterion_Audit_Expert.xlsx \
  --reference /path/to/BenCoDiC_Criterion_Audit_Private_Reference.xlsx \
  --corpus bencodic-corpus-v1.csv \
  --output-dir results
```

Use the actual filename of the completed expert workbook. The script also accepts an equivalent .xlsx corpus. Without the private input workbooks, readers can inspect the public aggregate results, but cannot independently recreate or verify individual criterion assignments.
