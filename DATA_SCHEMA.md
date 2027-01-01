# BenCoDiC Data Schema

This document describes the released BenCoDiC corpus schema and its relationship to the conceptual star schema presented in the manuscript.

## 1. Schema Overview

BenCoDiC contains 50,250 textual instances representing YouTube video captions, comments, and replies. The conceptual model consists of the `CyberbullyingAnalysis` fact table and nine analytical dimensions: `User`, `Video`, `TextualContent`, `Context`, `Time`, `ImpactScore`, `PoliticalParty`, `TargetIdentity`, and `Language`.

The released corpus is provided as a single flattened table in which each row represents one textual instance.

## 2. Released Column Order

The corpus contains 24 columns in the following order:

```text
slno
userId
handler
title
subscriberCount
videoCount
userViewCount
joinedDate
contentId
contentType
partyName
partyShortName
duration
viewCount
commentCount
text
publishedTime
likeCount
replyCount
parentSlno
grandparentSlno
targetName
languageName
bullyLabel
```

## 3. Column Dictionary

| Column | Schema Component | Type / Format | Description |
|---|---|---|---|
| `userId` | User | String | Persistent pseudonymized channel identifier for comment and reply authors; caption records retain the public source-news-channel identifier. |
| `handler` | User | String | Persistent pseudonymized channel handle for comment and reply authors; caption records retain the public source-news-channel handle. |
| `title` | User | String | Persistent pseudonymized channel title for comment and reply authors; caption records retain the public source-news-channel title. |
| `subscriberCount` | User | Integer | Subscriber count recorded at data collection time. |
| `videoCount` | User | Integer | Number of videos uploaded by the associated channel at data collection time. |
| `userViewCount` | User | Integer | Total channel view count at data collection time. |
| `joinedDate` | User | String (`YYYY-MM`) | Year and month in which the associated channel joined YouTube. |
| `duration` | Video | String (ISO 8601 duration) | Duration of the source video. |
| `viewCount` | Video | Integer | Source-video view count at data collection time. |
| `commentCount` | Video | Integer | Source-video comment count at data collection time. |
| `slno` | TextualContent | Integer | Unique serial number used to identify each instance and reconstruct the conversational hierarchy. |
| `contentId` | TextualContent | String | Original source-video ID for a caption, or a unique internal content identifier for a comment or reply. |
| `contentType` | TextualContent | String (categorical) | `caption`, `comment`, or `reply`. |
| `text` | TextualContent | String | Text of the caption, comment, or reply. |
| `parentSlno` | Context | Integer | Serial number of the direct parent in the hierarchy. |
| `grandparentSlno` | Context | Integer | Serial number of the associated source caption. |
| `publishedTime` | Time | String (`YYYY-MM-DD HH`) | Publication date and hour in UTC. Minutes and seconds are omitted. |
| `likeCount` | Video / ImpactScore | Integer | Source-video likes for captions, and textual-instance likes for comments/replies. |
| `replyCount` | ImpactScore | Integer | Number of replies to a top-level comment. |
| `partyName` | PoliticalParty | String (categorical) | Full political-party category associated with the source video. |
| `partyShortName` | PoliticalParty | String (categorical) | Abbreviated political-party category associated with the source video. |
| `targetName` | TargetIdentity | String (categorical) | Target-identity category assigned to the textual instance. |
| `languageName` | Language | String (categorical) | Language category assigned to the textual instance. |
| `bullyLabel` | CyberbullyingAnalysis (Fact) | String (categorical) | Final human-annotated content-level binary label: `bully` or `not bully`. |

## 4. Conversational Hierarchy

| `contentType` | `parentSlno` | `grandparentSlno` |
|---|---|---|
| `caption` | Own `slno` | Own `slno` |
| `comment` | Source caption `slno` | Source caption `slno` |
| `reply` | Parent comment `slno` | Source caption `slno` |

This structure allows the parent comment and source caption of a reply to be recovered directly.

## 5. Allowed Categorical Values

| Field | Values |
|---|---|
| `contentType` | `caption`, `comment`, `reply` |
| `partyShortName` | `AL`, `BNP`, `JaPa`, `Jamaat`, `NCP`, `Other` |
| `targetName` | `male`, `female`, `individual`, `people group`, `organization`, `general people` |
| `languageName` | `bengali`, `romanized bengali`, `code-mix`, `english`, `emoji-only` |
| `bullyLabel` | `bully`, `not bully` |

Political-party, target-identity, and language labeling procedures are described in `DATA_EXTRACTION.md`. Cyberbullying annotation is described in `ANNOTATION_GUIDELINES.md`. The seven annotation criteria (Cat1–Cat7) are not separate fields in the released corpus. Their frequencies and overlaps were examined through a retrospective assessment of 300 sampled instances, as documented in [CRITERION_AUDIT.md](CRITERION_AUDIT.md).

The target-identity, language, and political-party attributes
were assessed through a separate manual validation procedure.
The audit methodology, agreement statistics, accuracy results,
and identified corrections are documented in
[AUXILIARY_METADATA_AUDIT.md](AUXILIARY_METADATA_AUDIT.md).

Political-party attributes are assigned at the source-video level,
stored in caption records, and recoverable for comments and
replies through their source-caption identifiers.

## 6. Content-Type-Specific Metadata

| Field | Caption | Comment | Reply |
|---|---|---|---|
| `duration` | Source-video duration | Not applicable | Not applicable |
| `viewCount` | Source-video views | Not applicable | Not applicable |
| `commentCount` | Source-video comment count | Not applicable | Not applicable |
| `partyName` | Source-video party category | Recoverable through source caption | Recoverable through source caption |
| `partyShortName` | Source-video party abbreviation | Recoverable through source caption | Recoverable through source caption |
| `likeCount` | Source-video likes | Comment likes | Reply likes |
| `replyCount` | Not applicable | Number of replies | Not applicable |

## 7. Pseudonymization and Privacy Considerations

To reduce direct identifiability, `userId`, `handler`, and `title` are pseudonymized for comment and reply authors. The pseudonymized values remain consistent for records associated with the same resolved original channel ID, supporting channel-level linkage across interactions, subject to the accuracy of the original resolution procedure. Caption records retain public source-news-channel information, and channel-level numerical metadata are preserved. The persistent pseudonymized identifiers represent resolved YouTube channels rather than verified identities of individual users.

In the privacy-reduced representation, the original identifiers of comments and replies are replaced with unique internal content identifiers. Publication timestamps are represented at hourly precision in UTC, while channel joining dates are represented at monthly precision. The original source-video identifiers for caption records and exact numerical channel statistics are retained.

Pseudonymization and reduced temporal precision do not guarantee anonymity. Retained textual content, source-video information, persistent pseudonymous identifiers, temporal attributes, and detailed numerical metadata may still facilitate linkage with original public YouTube content and associated authors. The identifier-validation findings are documented in [USER_ID_AUDIT.md](USER_ID_AUDIT.md). Privacy, licensing, and removal-request procedures are described in [ETHICS_AND_DATA_USE.md](ETHICS_AND_DATA_USE.md).

## 8. Relationship to the Conceptual Star Schema

The conceptual star schema includes dimension-specific identifiers such as `contextId`, `timeId`, `impactScoreId`, `partyId`, `languageId`, and `targetId`, which are omitted from the flattened corpus. The source-video ID is represented by `contentId` in caption records rather than by a separate `videoId` column and is also provided in `video_list.csv`. The `likeCount` field represents video likes for captions and content-level likes for comments and replies.
