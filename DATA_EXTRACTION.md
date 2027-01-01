# BenCoDiC Data Extraction Procedure

This document describes source-video selection, YouTube data extraction, data integration, and auxiliary labeling for BenCoDiC.

## 1. Source Video Selection

The corpus was constructed from 100 political-news videos collected from eight Bengali YouTube news channels. For the established political-party categories, relevant videos were identified using party names, acronyms, and the names of prominent leaders. For the retrospectively assigned NCP category, the search used movement-related Bengali terms, including "সমন্বয়ক" and "বৈষম্যবিরোধী ছাত্র আন্দোলন", along with the names of prominent coordinators and representatives. NCP was formally established on February 28, 2025, after the source-video publication period. The selected source videos were published from July 24 to November 10, 2024.

The exact source-video set is provided in `video_list.csv` with:

```text
userId
videoId
partyName
publishedTime
```


## 2. Extraction Workflow

Data extraction was implemented in Google Apps Script and divided into two stages to accommodate its execution-time limitation:

1. extraction of source-video records, comments, replies, and associated metadata
2. extraction of channel/user information

The resulting spreadsheet files were subsequently integrated using Python.

The publication-period restriction applied only to source-video selection. The associated comments and replies were posted as late as March 19, 2025, and data extraction was conducted from January 10 to March 19, 2025.

The released scripts use an API-key placeholder. A valid YouTube Data API key must be supplied before execution.

## 3. Stage 1: Text and Associated Metadata

The script `extract_text_and_metadata.gs` retrieves video information, top-level comments, replies, and associated metadata for each selected video.

### 3.1 Video Information

Three YouTube Data API v3 `videos` requests are used:

| Resource | `part` | Parameter | Retrieved information |
|---|---|---|---|
| `videos` | `snippet` | `id = videoId` | video title and publication time |
| `videos` | `contentDetails` | `id = videoId` | video duration |
| `videos` | `statistics` | `id = videoId` | view count, comment count, and like count |

The source-video record is stored with `contentType = caption`, and `snippet.title` is stored in `text`. The political-party or movement category is assigned at the source-video level according to the party, movement, or associated public figures covered. The NCP category is a retrospective topical grouping of the earlier student movement, not evidence of contemporaneous NCP party activity.

### 3.2 Top-Level Comments

Top-level comments are retrieved using:

```text
YouTube.CommentThreads.list(
    'snippet',
    {
        videoId: <videoId>,
        maxResults: 100,
        pageToken: <nextPageToken>
    }
)
```

Pagination continues until no `nextPageToken` is returned. The script records the comment ID, author display name (stored in the `handler` field), text, publication time, like count, and reply count.

### 3.3 Replies

Replies are retrieved using:

```text
YouTube.Comments.list(
    'snippet',
    {
        maxResults: 100,
        pageToken: <nextPageTokenRep>,
        parentId: <parentCommentId>
    }
)
```

Pagination continues until no further page token is returned. The script records the reply ID, author display name (stored in the `handler` field), text, publication time, and like count.

`slno`, `parentSlno`, and `grandparentSlno` preserve the caption-comment-reply hierarchy defined in `DATA_SCHEMA.md`. Before combining outputs from multiple source videos, serial numbers and their corresponding hierarchical references must be adjusted consistently to ensure corpus-wide uniqueness.

## 4. Stage 2: Channel/User Information

For comments and replies, the Stage-1 `handler` values were obtained from the YouTube API `authorDisplayName` field, rather than directly from `authorChannelId.value`. The script `extract_channel_info.gs` attempted to resolve these display-name-derived values to YouTube channel IDs by constructing channel URLs, retrieving the returned HTML pages, and extracting channel identifiers using the Parser library. Channel/user information was processed in configurable `startRow` and `endRow` ranges to accommodate the Google Apps Script execution-time limitation.

After a channel ID is resolved, two YouTube Data API v3 `channels` requests are used:

| Resource | `part` | Parameter | Retrieved information |
|---|---|---|---|
| `channels` | `snippet` | `id = channelId` | channel title and creation date |
| `channels` | `statistics` | `id = channelId` | subscriber count, video count, and total view count |

If a channel ID cannot be resolved, the corresponding channel-information fields remain empty.

This procedure describes the historical extraction workflow. Future extraction should obtain `authorChannelId.value` directly from the official YouTube Data API when available, rather than relying on webpage-based channel-ID resolution. Applicable platform policies and data-use conditions are documented in [ETHICS_AND_DATA_USE.md](ETHICS_AND_DATA_USE.md).

## 5. Data Integration

The Stage-1 and Stage-2 spreadsheet outputs were combined in Python using the `handler` field after stripping surrounding whitespace and converting values to lowercase. If the Stage-2 file contained repeated normalized lookup values, the original merging script retained the first occurrence. Identical repeated handle-to-ID mappings are duplicates rather than conflicts, but conflicting Stage-2 records could be masked by this operation. Therefore, the recommended reproducibility check examines the complete Stage-2 lookup output **before** duplicate removal and checks the integrated dataset **after** merging but before cleaning. The integrated data contain 21 pre-annotation fields. The three annotation fields and subsequent privacy-reduction transformations produce the released 24-column representation described in `DATA_SCHEMA.md`. Original extraction files, intermediate files, and removed-sample audit files are retained privately.

An audit of the 50,352 retained pre-cleaning integrated records found no missing `userId` or `handler` values and no observed handle-to-channel-ID or channel-ID-to-handle conflicts. A separate manual validation of 385 comment/reply records compared the original stored channel IDs with the API `authorChannelId.value` field: 382 matched and 3 were unavailable. These results and their limitations are documented in `USER_ID_AUDIT.md`. The integrated-data findings do not by themselves establish the success rate of all attempted Stage-2 lookups.

### Data Cleaning and Duplicate Handling

The integrated dataset was cleaned to remove noisy or irrelevant textual elements and exclude samples identified as empty, numeric-only, or unsuitable due to unsupported scripts, while retaining valid single-word and emoji-only samples. This procedure reduced the dataset from 50,352 to 50,250 instances.

No text-based or content-ID-based deduplication was performed during cleaning. The final corpus contains 50,250 distinct content IDs. Repeated textual expressions associated with different content IDs were retained as separate records because their conversational contexts and metadata may differ.

Exact and near-duplicate textual overlap across the video-disjoint benchmark partitions was assessed separately. The assessment procedure and aggregate findings are documented in [CONTEXT_SUBSET_OVERLAP_AUDIT.md](CONTEXT_SUBSET_OVERLAP_AUDIT.md).

## 6. Auxiliary Labeling

### 6.1 Target Identity

Target identities are assigned by considering the primary target of the textual expression and its available conversational context. The source-video political category is not a criterion for assigning target identity.

| Category (`targetName`) | Definition | Corpus example (English translation) |
|---|---|---|
| `male` | A single identifiable male person. | ধন্যবাদ ভাই (Thank you, brother) |
| `female` | A single identifiable female person. | ধন্যবাদ আপা।। (Thank you, sister) |
| `individual` | A single person whose gender cannot reliably be determined. | তুমি কে??? (Who are you?) |
| `people group` | Multiple jointly targeted persons or an identifiable group of people. | ধন্যবাদ ছাত্র সমাজ কে (Thanks to the student community) |
| `organization` | An institution, political party, association, or other organized entity. | সময় টিভি কে ধন্যবাদ (Thank you, Somoy TV) |
| `general people` | The general public or expressions without an identifiable target. | কি অবস্থা (What a situation!) |

The assigned target-identity category does not independently determine whether an instance satisfies the bullying criteria.

For comments, the associated caption is considered. For replies, both the parent comment and the associated caption are considered. Context-dependent expressions of agreement or disagreement are interpreted using the relevant preceding content.

Following a preliminary assessment, target-identity metadata were reassessed using clarified context-aware assignment criteria.

### 6.2 Language Category

Language categories are assigned using a semi-automated procedure incorporating the Python `langdetect` module, followed by manual verification and correction where necessary.

| Category (`languageName`) | Definition | Corpus example |
|---|---|---|
| `bengali` | Bengali text written in Bengali script. | ধন্যবাদ ভাই (Thank you, brother) |
| `romanized bengali` | Bengali text written in Latin script. | Akdom thik kotha (Absolutely right) |
| `code-mix` | Text combining Bengali and Latin-script material. | Unsubscribe করে দিলাম ধন্যবাদ (I unsubscribed, thank you) |
| `english` | English-language text. | THANK YOU |
| `emoji-only` | Emoji-based expressions without words. | 👍👍👍 |

The released `code-mix` category also includes cross-script numerical expressions (e.g., 100% সঠিক কথা বলেছেন।).

Language categories describe individual textual instances rather than the linguistic identities of their authors.

### 6.3 Political-Party Assignment

Political-party labels represent the political topic associated with the source video.

| `partyShortName` | `partyName` | Example topic from corpus captions |
|---|---|---|
| `AL` | Bangladesh Awami League | Public apology by Palak. |
| `BNP` | Bangladesh Nationalist Party | Bail of BNP leader Annie. |
| `JaPa` | Jatiyo Party | GM Quader's remarks on Jatiyo Party. |
| `Jamaat` | Bangladesh Jamaat-e-Islami | Inclusion of martyrs' history in textbooks. |
| `NCP` | National Citizen Party | Coordinator Abu Baker's account of the Bangla Blockade. |
| `Other` | Other | Registration of Ganosamhati Andolon. |

The NCP category represents a retrospective topical grouping, as the party was formally established after the source-video publication period.

Political-party labels are stored in the corresponding caption records and can be retrieved for associated comments and replies through `grandparentSlno`.

These labels do not represent the political affiliations of individual users.

The examples are drawn from the released corpus. Political topics are summarized in English from the corresponding source-video captions.

### 6.4 Auxiliary Metadata Validation

Target identity, language, and political-party assignment were subjected to a separate manual audit involving two independent validators and expert adjudication of flagged cases.

The audit methodology and results are documented in [AUXILIARY_METADATA_AUDIT.md](AUXILIARY_METADATA_AUDIT.md).
