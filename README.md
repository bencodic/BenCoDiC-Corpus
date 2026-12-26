# BenCoDiC: A Large-Scale Contextual Cyberbullying Corpus for Bengali Political News Discourse

BenCoDiC is a 50,250-instance Bengali cyberbullying corpus constructed from political YouTube news discourse. It contains captions, comments, and replies with preserved conversational hierarchy, metadata, and binary `bully`/`not bully` labels.

## Dataset

**Data source:** YouTube (via YouTube Data API v3; historical channel-identifier resolution also used webpage parsing). BenCoDiC is an independent academic project, not affiliated with or endorsed by YouTube or Google. Before using any research scripts or permitted research data, read and agree to the [Privacy Policy](PRIVACY_POLICY.md) and [Terms of Use](TERMS_OF_USE.md). Use of the API client is subject to the [YouTube Terms of Service](https://www.youtube.com/t/terms).

**Data-use status:** The corpus is a historical research snapshot. Special authorization for continued retention and public redistribution has not been obtained. The privacy-reduced CSV described below has replaced the earlier pseudonymized CSV in the public GitHub repository. This replacement does not establish permission for continued retention or public distribution. See [ETHICS_AND_DATA_USE.md](ETHICS_AND_DATA_USE.md) for details.

The current annotated corpus is identified by the filename below. Its continued availability and redistribution are subject to applicable permissions:

```text
bencodic-corpus-v1.csv
```

It contains 24 fields described in `DATA_SCHEMA.md`.

```text
Content type     Instances
caption                100
comment             44,368
reply                5,782
Total               50,250

Label            Instances
bully              30,083
not bully          20,167
```

### Scope and Interpretation of Binary Labels

The `bullyLabel` field represents a content-level judgment assigned to each textual instance (caption, comment, or reply) based on its textual content, available conversational context, and the BenCoDiC annotation criteria. 
An identifiable target, determined from the text and available conversational context, is required. Legitimate political criticism and profanity without a targeted derogatory attack are not independently sufficient for a `bully` label. Repetition and power imbalance were not required for annotation, and intent was not inferred beyond observable textual and contextual evidence. Therefore, a `bully` label indicates that an individual textual instance meets the corpus's operational definition of cyberbullying content, rather than establishing a verified repeated bullying episode or a judgment about the account holder.

### Two-Tier Human Annotation and Agreement

Each textual instance was independently labeled by three Level-1 annotators, and majority voting was used to determine its primary label. The Level-1 primary label, together with the textual and contextual information, was then provided to three Level-2 domain experts, who independently reviewed the samples and assigned their own binary labels without consulting one another. None of the three Level-2 domain experts is an author of the manuscript.

Independent Level-1 annotation achieved Fleiss' κ = 0.81 and Krippendorff's α = 0.81. Non-blinded Level-2 expert annotation achieved κ = 0.86 and α = 0.86. Agreement between the Level-1 majority-voted labels and the final corpus labels was 93.47%, with symmetric class-specific agreement of 94.61% for `bully` and 91.72% for `not bully`.

To examine potential anchoring effects, the same three Level-2 experts independently reassessed 500 randomly selected instances (random seed 42) without access to the original labels. The blinded reassessment achieved Fleiss' κ = 0.8447 and Krippendorff's α = 0.8448, with 99.00% agreement between the original and blinded majority-voted labels.

The experimental procedure, aggregate results, and limitations are documented in [BLIND_ANNOTATION_AUDIT.md](BLIND_ANNOTATION_AUDIT.md).

### Auxiliary Metadata Validation

Two of the three Level-2 domain experts independently assessed target identity and language for 300 randomly selected corpus records and assessed target identity, language, and political-party assignment for all 100 source-video captions. Both validators were blinded to the existing auxiliary metadata labels. The most senior Level-2 expert served as the adjudicator and reviewed 26 flagged records without access to the existing auxiliary metadata labels. None of these experts was an author of the manuscript.

The pre-correction audit accuracies were 98.67% for target identity and 99.67% for language in the 300-record sample. All three auxiliary attributes achieved 100% accuracy for the set of 100 captions. The 300-record sample was retained from the preliminary assessment that informed the target-identity reassessment. Therefore, these results should not be interpreted as independently established corpus-wide accuracy for target identity and language.

The audit methodology, agreement measures, adjudication procedure, record-level evidence, and limitations are documented in [AUXILIARY_METADATA_AUDIT.md](AUXILIARY_METADATA_AUDIT.md).

### Retrospective Criterion-Level Assessment

The most senior Level-2 domain expert assessed the seven annotation criteria (Cat1–Cat7) using the same 300 randomly selected instances as the auxiliary metadata audit (random seed 42), without access to the original binary labels. Multiple criteria could be satisfied by a single instance.

A total of 233 positive criterion assignments were identified across 181 instances, of which 46 satisfied multiple criteria. The most frequently satisfied criteria were Cat5 (Indirect Group or Organizational Attack) and Cat3 (Indirect Personal Attack). All 181 originally bullying-labeled instances satisfied at least one criterion, whereas none of the 119 originally non-bullying-labeled instances satisfied any criterion.

The assessment characterizes criterion frequencies and overlaps within the examined sample rather than providing an independent estimate of annotation accuracy. The procedure, aggregate results, and limitations are documented in [CRITERION_AUDIT.md](CRITERION_AUDIT.md).

## Video-Level Statistical Analysis of Contextual Gains

To account for dependence among repeated evaluations and textual instances associated with the same source video, contextual macro-F1 gains were evaluated using video-level paired cluster bootstrapping (10,000 repetitions) and paired permutation testing (100,000 permutations), with random seed 42. The analysis covered 46 distinct test videos across the three video-disjoint splits. Holm correction was applied across the six model comparisons.

All six models achieved modest positive mean contextual gains, while only IndicBERT v2 and mBERT showed statistically significant improvements after Holm correction at the 0.05 level. These results are conditional on the fitted models and selected video partitions.

The aggregate results and video-level confusion counts are provided in the `results/` directory. The statistical analysis can be reproduced without access to the individual test-prediction files:

```bash
pip install numpy pandas
python code/video_cluster_statistical_analysis.py \
  --cluster-counts results/bencodic_video_cluster_counts.csv \
  --splits benchmark_splits.csv \
  --run-results results/bencodic_run_level_results.csv \
  --output reproduced_video_cluster_results.csv
```

## Context-Sensitive Subset and Textual Overlap Analysis

Contextual performance was further examined on two proxy subsets: replies and instances whose majority-voted binary labels changed between Level-1 and Level-2 annotations.

Exact and near-duplicate textual overlap was assessed across the video-disjoint benchmark partitions. The proportion of test instances with detected textual matches in the training or validation partitions ranged from 9.54% to 11.49%. Following the exclusion of these instances, all six models retained positive mean contextual macro-F1 gains ranging from 0.43 to 0.73 percentage points.

These analyses are descriptive and were conducted using the existing paired test predictions without retraining the models. The methodology, aggregate results, reproducibility procedure, and limitations are documented in [CONTEXT_SUBSET_OVERLAP_AUDIT.md](CONTEXT_SUBSET_OVERLAP_AUDIT.md).

## Repository Contents

```text
BenCoDiC/
├── README.md
├── DATA_SCHEMA.md
├── DATA_EXTRACTION.md
├── USER_ID_AUDIT.md
├── AI_CHATBOT_ASSESSMENT.md
├── ANNOTATION_GUIDELINES.md
├── BLIND_ANNOTATION_AUDIT.md
├── CRITERION_AUDIT.md
├── AUXILIARY_METADATA_AUDIT.md
├── CONTEXT_SUBSET_OVERLAP_AUDIT.md
├── ETHICS_AND_DATA_USE.md
├── PRIVACY_POLICY.md
├── TERMS_OF_USE.md
├── LICENSE-CODE.txt
├── bencodic-corpus-v1.csv
├── video_list.csv
├── benchmark_splits.csv
├── code/
│   ├── extract_text_and_metadata.gs
│   ├── extract_channel_info.gs
│   ├── merge_extracted_data.py
│   ├── clean_data.py
│   ├── audit_user_id_mappings.py
│   ├── verify_comment_authors.py
│   ├── blind_annotation_audit.py
│   ├── analyze_criterion_audit.py
│   ├── reproduce_auxiliary_metadata_audit.py
│   ├── video_cluster_statistical_analysis.py
│   └── context_subset_overlap_analysis.py
├── results/
│   ├── blind_annotation_audit_results.csv
│   ├── bencodic_criterion_audit_frequencies.csv
│   ├── bencodic_criterion_audit_summary.csv
│   ├── bencodic_auxiliary_audit_records.csv
│   ├── bencodic_auxiliary_audit_summary.csv
│   ├── bencodic_run_level_results.csv
│   ├── bencodic_paired_macro_f1_results.csv
│   ├── bencodic_split_level_paired_gains.csv
│   ├── bencodic_video_cluster_counts.csv
│   ├── bencodic_video_cluster_results.csv
│   ├── bencodic_context_subset_run_results.csv
│   ├── bencodic_context_subset_sizes.csv
│   ├── bencodic_context_subset_summary.csv
│   ├── bencodic_text_overlap_by_split.csv
│   └── bencodic_text_overlap_corpus_summary.csv
└── examples/
    └── load_dataset.py
```

- `DATA_SCHEMA.md`: corpus fields, hierarchy, categorical values, pseudonymization, and privacy considerations
- `DATA_EXTRACTION.md`: source-video selection, extraction, integration, and auxiliary labeling
- `USER_ID_AUDIT.md`: identifier-consistency findings, direct author-channel validation, procedures, and limitations
- `AI_CHATBOT_ASSESSMENT.md`: preliminary chatbot annotation assessment, reference labels, original prompt, evaluation configurations, results, and limitations
- `ANNOTATION_GUIDELINES.md`: binary cyberbullying annotation criteria
- `BLIND_ANNOTATION_AUDIT.md`: original binary annotation agreement, class-specific agreement, blinded reassessment protocol, aggregate results, and limitations
- `CRITERION_AUDIT.md`: blinded retrospective criterion-level assessment, criterion frequencies, overlapping assignments, and limitations
- `AUXILIARY_METADATA_AUDIT.md`: auxiliary metadata assessment, sampling, agreement measures, adjudication, audit results, and limitations
- `CONTEXT_SUBSET_OVERLAP_AUDIT.md`: context-sensitive proxy subset assessment, cross-partition textual overlap, sensitivity analysis, and limitations
- `ETHICS_AND_DATA_USE.md`: research ethics, annotator participation, privacy, platform policies, data licensing, and removal procedures
- `PRIVACY_POLICY.md`: data collection, processing, sharing, retention, and privacy/removal requests
- `TERMS_OF_USE.md`: applicable platform policies, research-use conditions, and responsible interpretation
- `LICENSE-CODE.txt`: MIT License for the authors' original research scripts
- `bencodic-corpus-v1.csv`: final annotated BenCoDiC corpus
- `video_list.csv`: exact source-video list
- `benchmark_splits.csv`: video-disjoint benchmark split assignments for content-level `bully`/`not bully` classification
- `code/`: data extraction, integration, cleaning, user-identifier validation, blinded binary annotation audit, retrospective criterion-level assessment, auxiliary metadata audit, video-level statistical analysis, and subset and textual overlap analysis scripts
- `results/blind_annotation_audit_results.csv`: aggregate agreement statistics for the original and blinded binary annotations
- `results/bencodic_criterion_audit_frequencies.csv`: aggregate frequencies of the seven annotation criteria
- `results/bencodic_criterion_audit_summary.csv`: sample composition, criterion overlap, and retrospective binary-label consistency
- `results/bencodic_auxiliary_audit_records.csv`: record-level evidence from the auxiliary metadata audit
- `results/bencodic_auxiliary_audit_summary.csv`: aggregate auxiliary metadata agreement and accuracy results
- `results/bencodic_run_level_results.csv`: individual evaluation metrics for six transformer models under two input settings, three video-disjoint splits, and three training seeds
- `results/bencodic_paired_macro_f1_results.csv`: matched context-free and flat-context macro-F1 scores and their paired differences
- `results/bencodic_split_level_paired_gains.csv`: descriptive split-level mean contextual gains averaged across three training seeds
- `results/bencodic_video_cluster_counts.csv`: aggregate video-level confusion counts for reproducing the paired statistical analysis
- `results/bencodic_video_cluster_results.csv`: mean contextual gains, cluster bootstrap confidence intervals, permutation p-values, and Holm-adjusted p-values
- `results/bencodic_context_subset_run_results.csv`: run-level subset performance and aggregate confusion counts
- `results/bencodic_context_subset_sizes.csv`: test subset sizes and binary class distributions
- `results/bencodic_context_subset_summary.csv`: subset-level mean macro-F1 scores, standard deviations, and paired contextual gains
- `results/bencodic_text_overlap_by_split.csv`: exact and near-duplicate textual overlap across benchmark partitions
- `results/bencodic_text_overlap_corpus_summary.csv`: corpus-level textual overlap statistics
- `examples/load_dataset.py`: basic dataset-loading example

## Privacy and Re-identification Risk

User IDs, channel handles, and channel titles associated with comment and reply authors are pseudonymized consistently across the corpus to support user-level and network analysis. Comment and reply content IDs are also replaced with unique internal identifiers, while original source-video IDs and public source-news-channel information are retained for caption records. Publication timestamps have hourly precision in UTC, and channel joining dates have monthly precision. Exact numerical channel statistics are retained for quantitative analyses.

Although pseudonymization and reduced temporal precision mitigate re-identification risk, they do not guarantee anonymity. The released textual content, source-video information, persistent pseudonyms, temporal attributes, and detailed channel-level statistics may enable linkage to the original public content and its authors, creating a residual re-identification risk. Earlier publicly distributed versions may remain accessible through repository history or third-party copies.

Dataset users should not attempt to re-identify, contact, or target individual contributors and should follow applicable research ethics and data-protection requirements. The methods and aggregate results of the identifier-validation audit are provided in `USER_ID_AUDIT.md`.

Content-level bullying labels and user-level network associations should not be interpreted as verified evidence of individual perpetrator status or coordinated harmful behavior. The corpus should not be used to make punitive decisions concerning individual users solely on the basis of these labels or derived network measures.

## Research Ethics, Licensing, and Data Removal

The study did not undergo formal institutional ethics review, and no ethics-board approval or exemption was obtained. Annotators at both levels participated voluntarily without financial compensation and could withdraw. Level-1 participation did not affect academic grades or assessments.

Data acquisition primarily used the YouTube Data API v3, with webpage parsing for channel-identifier resolution. The metadata represent a historical snapshot and were not periodically refreshed. No special authorization for long-term retention or redistribution was obtained, and full compliance with the applicable YouTube platform policies has not been established. The MIT License applies only to the authors' original research scripts and does not grant a licence to the underlying YouTube content or metadata.

Contributors may request removal privately by contacting **nesarul@gstu.edu.bd**. The applicable policies, privacy limitations, and removal procedure are documented in [ETHICS_AND_DATA_USE.md](ETHICS_AND_DATA_USE.md). See also the [Privacy Policy](PRIVACY_POLICY.md) and [Terms of Use](TERMS_OF_USE.md). A proposed retention or redistribution request does not itself authorize continued storage or distribution.

## Quick Start

```bash
pip install pandas
python examples/load_dataset.py
```

Where access to the corpus is permitted, the script loads `bencodic-corpus-v1.csv` and displays basic corpus statistics and sample records.
