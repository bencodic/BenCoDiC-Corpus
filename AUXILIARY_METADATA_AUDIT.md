# BenCoDiC auxiliary metadata audit

## Scope and target reassessment

The auxiliary fields describe the content or the source-video topic, not verified personal characteristics or political affiliation of an account holder.

- `targetName`: six target-identity categories.
- `languageName`: five text-language categories.
- `partyShortName`: six source-video political-party or movement categories. This field is assigned on caption records. The corresponding category for comments and replies is recovered using the source-caption identifier, `grandparentSlno`.

Following preliminary validation, the target-identity labels were reassessed using more explicit contextual decision criteria. The procedure prioritized captions and context-dependent comments and replies, while screening for inconsistent target assignments elsewhere. The binary cyberbullying labels were not changed by this metadata reassessment.

## Audit design

The audit comprises the 300 records originally selected without replacement by `random.Random(42).sample(sorted(slno), 300)` from the 50,250 corpus records (273 comments, 27 replies) and a separate enumeration of all 100 source-video captions. The 300-record sample was reused from the preliminary audit that informed the target reassessment; it is not an independent holdout sample.

The two validators and the expert adjudicator were the three domain experts involved in the Level-2 binary cyberbullying annotation, with the most senior expert serving as the adjudicator. None of these experts was an author of the manuscript.

Raw agreement and unweighted Cohen's kappa were computed between the two independent sets of validator labels before adjudication. The authors identified 26 attribute-level cases requiring adjudication (26 distinct records):

- 15 cases where the validators selected different labels (10 instances from the 300-record sample and 5 captions, all target identity);
- 11 cases where both validators agreed on a label different from the stored corpus label (10 target-identity assignments and 1 language assignment).

One expert reviewed these flagged cases using the relevant text, context, and the two validator decisions, without access to the stored corpus labels. The expert was permitted to select a different valid category from both validators. The expert supplied final categorical labels for all 26 cases; individual written rationales were not retained. The expert was blinded to corpus labels but not to the validator decisions.

Final reference labels were the expert labels for the flagged cases and the agreed validator labels for unflagged cases. This is a selective adjudication protocol rather than an independently annotated reference for every record. Manual audit accuracy equals the number of stored labels matching the final reference labels divided by the number of evaluated assignments.

## Results before the five audit-driven corrections

| Sample | Attribute | n | Raw agreement (%) | Cohen's kappa | Adjudicated | Corpus matches | Audit accuracy (%) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Random sample | Target identity | 300 | 96.67 | 0.9531 | 17 | 296 | 98.67 |
| Random sample | Language | 300 | 100.00 | 1.0000 | 1 | 299 | 99.67 |
| Caption census | Target identity | 100 | 95.00 | 0.9329 | 8 | 100 | 100.00 |
| Caption census | Language | 100 | 100.00 | 1.0000 | 0 | 100 | 100.00 |
| Caption census | Political party | 100 | 100.00 | 1.0000 | 0 | 100 | 100.00 |

The complete-caption party audit assesses source-video topic assignments, not the political affiliation of individual commenters. All 50,250 records in the audited corpus link to an existing source caption through `grandparentSlno`.

The audit revealed four target-identity discrepancies and one language discrepancy.

| slno | Attribute | Pre-correction label | Reference label |
| ---: | --- | --- | --- |
| 33195 | targetName | male | people group |
| 35795 | targetName | individual | organization |
| 6096 | targetName | people group | male |
| 30362 | targetName | male | people group |
| 16330 | languageName | bengali | code-mix |

These discrepancies identify the five metadata corrections for the revised release. The reported accuracy remains based on the pre-correction labels, so correcting them does not inflate the reported audit accuracy. No change to the text, binary cyberbullying labels, or political-party categories is implicated by these five findings.

## Reproducibility files

- [results/bencodic_auxiliary_audit_records.csv](results/bencodic_auxiliary_audit_records.csv): 900 attribute-level judgments, covering 400 distinct corpus instances. Includes sample, audit ID, corpus serial number, content type, attribute, pre-correction label, both validator labels, selection status, expert label if adjudicated, and final reference label. It excludes full text, channel identifiers, validator identities and working notes.
- [results/bencodic_auxiliary_audit_summary.csv](results/bencodic_auxiliary_audit_summary.csv): five sample-by-attribute rows containing counts, agreement, kappa and accuracy.
- [code/reproduce_auxiliary_metadata_audit.py](code/reproduce_auxiliary_metadata_audit.py): reproducible calculation of agreement, Cohen's kappa, adjudication counts and accuracy from the audit record-level file. It requires Python 3 and the standard library only.

From the repository root:

```bash
python code/reproduce_auxiliary_metadata_audit.py
```

To regenerate the summary CSV:

```bash
python code/reproduce_auxiliary_metadata_audit.py --output results/bencodic_auxiliary_audit_summary.csv
```

## Interpretation and limitations

The reported measurements support the reliability of the assessed auxiliary metadata within the audit design. Target and language accuracy for the 300-record sample should not be interpreted as independently measured accuracy on every corpus instance. Reuse of the preliminary audit sample and selective adjudication limit generalization. The complete-caption party audit assesses the 100 source-video assignments; the inherited topic labels are recoverable through source-caption linkage. The separate binary-cyberbullying annotation assessment is unaffected.
