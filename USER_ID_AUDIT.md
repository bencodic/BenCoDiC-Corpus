# BenCoDiC User-Identifier Consistency and Author-Channel Validation Audit

## 1. Scope and provenance

BenCoDiC was assembled from 100 Bengali political-news YouTube videos and their associated comments and replies. The **original extracted dataset** contained 50,352 textual instances, and the cleaned released corpus contains 50,250. Original identifying channel metadata are kept private. The released corpus uses persistent **pseudonymized** identifiers for commenters and repliers.

During the original extraction, the YouTube Data API's `authorDisplayName` was lowercased and stored as `handler` for comments and replies. A second extraction stage attempted to resolve these values to a channel ID by visiting corresponding YouTube URLs and parsing the returned pages. Channel metadata were retrieved using a resolved channel ID. The stage outputs were integrated through normalized `handler` values. If the Stage-2 lookup file contained repeated normalized lookup values, the original merge script retained the first occurrence. This is not equivalent to direct `authorChannelId.value` capture.

An original resolved channel ID is a stronger key for attribution and pseudonymization than the lookup value, but the correctness of the original author-to-ID association must be assessed separately.

## 2. Internal identifier-consistency audit

The corpus authors checked the complete **50,352 retained original extracted records**, before cleaning, for missing or conflicting `userId` and `handler` values. Here, a conflict means more than one distinct nonempty original channel ID for the same normalized lookup value, or more than one distinct normalized lookup value for the same channel ID. Repeated rows with identical handle/ID pairs do not constitute a conflict.

| Measure | Result |
|---|---:|
| Original extracted textual instances checked | 50,352 |
| Missing `userId` values in those records | 0 |
| Missing `handler` values in those records | 0 |
| Lookup values associated with two or more different channel IDs | 0 observed |
| Channel IDs associated with two or more different lookup values | 0 observed |
| Reported distinct users before cleaning | 37,915 |
| Cleaned textual instances | 50,250 |
| Reported distinct users after cleaning | 37,813 |

The pre-cleaning identifier count includes the eight source-news channels associated with the 100 caption records. The overall consistency assessment covers captions, comments, and replies, whereas direct author-channel validation focuses on comments and replies.

These are the authors' reported full-record consistency findings. The original identifying records are not published for privacy reasons. The checking script `code/audit_user_id_mappings.py` provides an aggregate, reproducible implementation. For a more complete assessment, it should also be run on the unmodified original Stage-2 lookup output before the merger discards duplicate normalized lookup values, then on the pre-cleaning integrated records and optionally on the cleaned corpus.

**Scope qualification:** The zero-missing and zero-conflict findings apply to the **retained integrated extraction records**. They do not measure the number of failed Stage-2 lookup attempts outside the retained records and do not alone prove that every display-name-derived value correctly identifies the original comment author. The before-/after-cleaning distinct-user counts are descriptive and should not be substituted for a separate count of resolved Stage-2 lookup attempts.

### Pre-integration Stage-2 check

The original Stage-2 lookup output should be checked **before** duplicate removal for: missing channel IDs, duplicate lookup keys with consistent IDs, lookup keys linked to conflicting IDs, and IDs linked to multiple lookup keys. These are logically distinct from the counts reported above for the 50,352 retained integrated records. **Separate Stage-2 audit counts have not been supplied**, so the zero-conflict finding above must not be interpreted as a verified zero-conflict result for all original Stage-2 attempts.

## 3. Direct author-channel validation using original comment IDs

To assess actual author attribution, the authors **manually selected 385 records** without a formal probability-sampling procedure, comprising **340 comments and 45 replies**. Each was queried with YouTube Data API `comments.list` using the original `contentId`. For retrieved records, `snippet.authorChannelId.value` was compared directly with the corresponding **original non-pseudonymized** stored channel ID. Videos/captions were excluded from this test.

| Outcome | Number | Share of all selected records |
|---|---:|---:|
| Selected comments and replies | 385 | 100.00% |
| Matching original author-channel IDs | 382 | 99.22% |
| Mismatching author-channel IDs | 0 | 0.00% |
| Comment/reply records not returned by the API | 3 | 0.78% |

All **382 retrievable records** returned the same author-channel ID as the original stored mapping (**382/382, 100% agreement among retrievable records**). Three requested comment/reply records were not returned and were classified as **unverifiable**, not as matches. The authors additionally reported that the associated author channels were no longer accessible when checked. This observation does not independently establish whether those channels were deleted or why the comments were unavailable.

**Sampling limitation:** Because the 385 records were manually assembled, the results represent **descriptive sample-level evidence**, not a probability-based estimate of author-ID accuracy for all corpus records. Neither a confidence interval nor a population-wide accuracy claim is warranted from this sampling design.

The direct author-channel validation was conducted before content-ID pseudonymization. The privacy-reduced representation replaces original comment and reply identifiers with internal identifiers. Consequently, the direct YouTube author-channel validation cannot be repeated using the privacy-reduced representation alone. This transformation does not change the previously reported audit outcomes.

## 4. Interpretation and limitations

- Internally consistent lookup-to-channel mappings are not, by themselves, evidence that all source authors were identified correctly. The separate author-channel test provides additional evidence for the selected, retrievable records.
- YouTube `authorDisplayName` and `authorChannelId.value` are distinct fields. A display name is not necessarily a stable or unique handle.
- YouTube handles and display names may change. The original channel ID offers a more persistent linkage key once correctly resolved, but the original lookup procedure cannot guarantee recovery after such changes.
- Channel-based histories represent activity attributed to YouTube channels, not proof of a natural person's real-world identity.
- The audit does not validate every original author-to-channel attribution and does not assess the entire population of failed Stage-2 resolution attempts that may have preceded retention in the integrated dataset.

## 5. Reproducibility and privacy

The public repository contains:

```text
USER_ID_AUDIT.md
code/audit_user_id_mappings.py
code/verify_comment_authors.py
```

The first script produces aggregate consistency counts from the original Stage-2 lookup output (when supplied) and the integrated pre-cleaning dataset. The second retrieves individual comment/reply author IDs using a privately supplied YouTube API key and reports **aggregate outcomes only**. The two scripts require Python, `pandas`, and `openpyxl` for Excel support. The external author-check script additionally requires `requests`.

For example, on private local inputs:

```bash
python code/audit_user_id_mappings.py --stage2 original_stage2.xlsx --raw original_extracted.xlsx --cleaned bencodic-corpus-v1.csv
```

The second command is run on a private file with `contentId`, `contentType`, and **original raw** `userId` values after configuring the `YOUTUBE_API_KEY` environment variable:

```bash
python code/verify_comment_authors.py --input private_author_validation_sample.xlsx
```

Do not commit original channel IDs, handles, source comment IDs linked to channel IDs, API keys, or row-level validation outputs to the public repository. For citation and inspection, the aggregate findings above are sufficient.

## 6. Official API references

- [YouTube comment resource (`authorDisplayName` and `authorChannelId.value`)](https://developers.google.com/youtube/data/reference/rest/v3/comments)
- [YouTube `comments.list` method](https://developers.google.com/youtube/v3/docs/comments/list)
- [YouTube's handle-change policy](https://support.google.com/youtube/answer/15920820)
