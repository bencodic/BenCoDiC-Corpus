# BenCoDiC context-sensitive subset and text-overlap assessment

## Purpose

This post hoc assessment examines whether the observed modest average contextual gains differ on two proxy subsets where context may be particularly informative, and quantifies repeated target-text overlap across the established video-disjoint partitions. The binary labels, corpus, split assignments and trained models remain unchanged. All comparisons use existing held-out predictions.

## Context-sensitive proxy subsets

- **Replies:** all test replies per split; the associated caption and parent comment are available in the flat-context formulation.
- **Level-2-changed items:** test records whose Level-1 majority-voted binary label differs from the final Level-2 majority-voted binary label. The complete corpus contains 3,280 such records. We recomputed both majority votes from the individual annotation files and verified that the Level-2 majority labels match the released corpus.
- These subsets were selected using content type and annotation history, not model prediction outcomes. They may overlap; neither is a verified set of items for which context is indispensable. Both annotation levels originally considered available context; changes at Level-2 can reflect factors other than contextual interpretation. No separate context-dependent flag was recorded for the full corpus.

For each model, split and training seed, macro-F1 is computed separately on the matched test records under the context-free and flat-context settings, using both binary classes. Means and sample standard deviations are computed over the same nine paired evaluations (three video-disjoint splits × three training seeds). Reported gains are the means of paired changes, expressed in percentage points. These are descriptive summaries; the nine evaluations are not independent and no subset-level significance tests are asserted.

| Test subset | Split 0 | Split 42 | Split 85 |
| --- | ---: | ---: | ---: |
| All | 9,966 | 10,097 | 9,958 |
| Replies | 1,034 | 1,101 | 1,047 |
| Level-2-changed items | 704 | 595 | 799 |
| No matching target text in train/validation under audit criteria | 8,866 | 9,134 | 8,814 |

The reply subset shows positive mean contextual gains for four of six models, including 1.05 pp for IndicBERT v2 and 1.82 pp for mBERT. The Level-2-changed subset shows positive mean gains for five models, ranging from 0.33 to 0.90 pp, and a decrease of 0.14 pp for XLM-R-base. The overall findings do not establish a consistent amplification of contextual gains on either proxy subset.

Practical error reductions were examined using the existing confusion counts. For each model, the differences in false-negative and false-positive counts between the two contextual settings were normalized per 1,000 evaluated instances and averaged across nine matched evaluations. Across the six models, flat context yielded approximately 9–18 fewer false negatives and 3–9 additional false positives per 1,000 test instances. On replies, the corresponding changes were 11–31 fewer false negatives and 11–20 additional false positives per 1,000 replies. These descriptive findings indicate a trade-off between detecting bullying-related content and incorrectly flagging non-bullying content.

## Exact and near-duplicate target-text overlap

The original cleaning procedure did not remove duplicates based on text or content ID; the released corpus contains 50,250 distinct content IDs. Repeated textual forms across distinct records are retained. Identical text is not proof of copy-paste or coordinated activity.

We normalize the released target text using Unicode NFKC normalization, case folding, and collapse of whitespace to single spaces (including trimming). Punctuation, emojis, and lexical content are not deleted. An **exact match** means equality after normalization. To screen for conservative **near-duplicate** matches, we compare distinct normalized strings of at least 20 Unicode code points using Jaccard similarity of their sets of consecutive character 4-grams and a threshold of at least 0.85. We apply deterministic prefix filtering based on global gram frequency, the necessary set-size lower bound, and exact intersection/union verification; no approximate nearest-neighbor or LSH search is used. Shorter strings are evaluated for exact matches only. Similarity is lexical rather than semantic; this method does not detect every possible paraphrase, short edited slogan or copy-paste variant.

For each split, the unit of measurement is a destination-partition **record** (not pairs or distinct strings). A record with a normalized exact match in the source partition(s) is counted once as exact; a record with a near match but no exact match is counted once as near-only. Their sum is the number with either type of match. We compare training to validation, training to test, validation to test, and the union of training and validation to test. The union count is not the sum of pairwise counts. All partitions refer to the same split realization.

| Split seed | Test records | Exact match in train or validation | Near-only | Either type | No detected match |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 9,966 | 1,046 (10.50%) | 54 (0.54%) | 1,100 (11.04%) | 8,866 |
| 42 | 10,097 | 923 (9.14%) | 40 (0.40%) | 963 (9.54%) | 9,134 |
| 85 | 9,958 | 1,057 (10.61%) | 87 (0.87%) | 1,144 (11.49%) | 8,814 |

Across all 50,250 records, there are 45,067 distinct raw texts and 44,904 distinct normalized texts. 6,641 records belong to 1,295 repeated normalized-text groups; 759 normalized texts occur in more than one source video. The audit found 578 pairs of distinct eligible normalized texts at or above the specified near-duplicate threshold across the corpus (before requiring different partitions). Full split-pair counts and destination denominators are released in the results CSV. These are lexical overlap rates under the specified normalization and threshold, not counts of independently verified copy-paste events.

## Overlap-excluded test sensitivity assessment

For each split, we excluded test records with an exact or near match to any target text in that split's training or validation partition under the preceding audit definition, and recomputed the paired macro-F1 summaries from the same predictions. This is a test-subset sensitivity assessment, not training on a deduplicated corpus or creation of new leakage-free partitions. Both settings were evaluated on the same subset within each split. All six models retained positive mean contextual gains (0.43–0.73 pp); absolute mean macro-F1 was lower than the full-test result for both settings for all models. The change in the absolute scores is descriptive and can also reflect differences in test-subset difficulty and class composition. The audit addresses repeated target text only, not all possible matches in contextual inputs or semantic similarities.

## Reproduction and outputs

Public-input overlap audit (requires Python, pandas, numpy; openpyxl for XLSX):

```bash
pip install numpy pandas openpyxl
python code/context_subset_overlap_analysis.py \
  --corpus bencodic-corpus-v1.csv \
  --splits benchmark_splits.csv \
  --output-dir results \
  --overlap-only
```

To reproduce the context-sensitive subset performance analysis, the authors' private historical annotation and original held-out prediction files are additionally required. Use the corrected run-level results and the previously identified replacements for the two affected context-free archive entries. The script validates the 108 unique model/setting/split/run combinations, test serial numbers, source-video membership, ground-truth binary labels, and the full-test macro-F1 against the run-level results. Example with the original prediction ZIP and corrected standalone predictions:

```bash
python code/context_subset_overlap_analysis.py \
  --corpus bencodic-corpus-v1.csv \
  --splits benchmark_splits.csv \
  --level1 /private/All_Groups_Level_1_Annotation.xlsx \
  --level2 /private/Level_2_Annotation.xlsx \
  --predictions /private/all_splits_runs.zip \
  --metrics results/bencodic_run_level_results.csv \
  --extra-predictions /private/mBERT_context_free_split_0_run_51_test_predictions_7988.csv /private/BanglishBERT_context_free_split_42_seed_51_test_predictions_7994.csv \
  --exclude-zip-member all_splits_runs/mbert_context_free_seed_51_test_predictions_7988.csv \
  --exclude-zip-member all_splits_runs/BanglishBERT_context_free_split_42_seed_51_metrics_7994.csv \
  --output-dir results
```

If a complete corrected prediction ZIP is used, the two corresponding exclusions and standalone replacement inputs are unnecessary. All CSV outputs of this assessment contain aggregate counts or statistics only.

- `results/bencodic_text_overlap_corpus_summary.csv`: corpus-level text overlap diagnostics.
- `results/bencodic_text_overlap_by_split.csv`: destination overlap counts and percentages for all four partition comparisons in all three splits.
- `results/bencodic_context_subset_sizes.csv`: test subset sizes and binary class counts.
- `results/bencodic_context_subset_run_results.csv`: per-model, per-setting, per-split, per-run, per-subset confusion counts and macro-F1; no record-level predictions.
- `results/bencodic_context_subset_summary.csv`: nine-evaluation mean, SD, paired gains and counts of positive paired gains.
- `code/context_subset_overlap_analysis.py`: analysis and verification procedure.

The original benchmark and predictions are not replaced. No individual annotation judgments, matching text pairs, or user identifiers appear in the additional public results; full reproduction of the context-sensitive subset analysis requires access to the private inputs.
