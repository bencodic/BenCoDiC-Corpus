# BenCoDiC: Ethics, Privacy, and Data Use

## 1. Research Ethics and Annotator Participation

The corpus was constructed for research from publicly accessible YouTube content and metadata. Source contributors were not contacted, and no attempt was made to establish their real-world identities. The study did not undergo formal institutional ethics review, and no ethics-board approval or exemption was obtained.

Both Level-1 and Level-2 annotators participated voluntarily without financial compensation. They were informed about potentially distressing content and could pause or withdraw. Level-1 participation did not affect academic grades or assessments.

## 2. Data Acquisition, Platform Policies, and Licensing

Data acquisition primarily used the official YouTube Data API v3. Automated webpage parsing using the Parser library was employed specifically for channel-identifier resolution; the resolved identifiers were used to retrieve channel metadata through the API.

The corpus represents a historical research snapshot, and the extracted metadata were not periodically refreshed. YouTube's Developer Policies prohibit scraping by API clients and generally require API data obtained without user authorization to be refreshed or deleted within 30 days (Sections III.E.4 and III.E.6). The authors have submitted a request to YouTube API Services seeking guidance and authorization for long-term retention and redistribution for non-commercial academic research. Receipt of the request has been acknowledged, but no such authorization has yet been obtained. Full compliance with the applicable platform policies has not been established; public accessibility and pseudonymization do not establish permission for continued retention or redistribution.

The authors' original research scripts in `code/` and `examples/` are licensed under the MIT License, as specified in [LICENSE-CODE.txt](LICENSE-CODE.txt). This licence does not extend to the corpus, third-party YouTube content or metadata, or external libraries. No independent open-data licence is granted for the corpus.

Official policy references:

- [YouTube Terms of Service](https://www.youtube.com/t/terms)
- [YouTube API Services Terms of Service](https://developers.google.com/youtube/terms/api-services-terms-of-service)
- [YouTube API Services Developer Policies](https://developers.google.com/youtube/terms/developer-policies)

## 3. Privacy Protection and Residual Risk

Channel IDs, handles, and titles associated with comment and reply authors are consistently pseudonymized. The updated corpus also applies three transformations:

| Attribute | Privacy-reduced representation |
|---|---|
| `contentId` | Unique internal identifiers for 50,150 comments and replies; 100 original caption video IDs retained |
| `publishedTime` | Hourly precision in UTC (`YYYY-MM-DD HH`) |
| `joinedDate` | Monthly precision (`YYYY-MM`) |

All 50,250 records, 24 columns, 37,813 distinct channel-based user identifiers, textual content, annotations, conversational relationships, and benchmark assignments are preserved. Exact numerical channel statistics are retained to support quantitative analysis.

These transformations reduce direct identifiability but do not guarantee anonymity. Full text, source-video information, persistent pseudonyms, hourly publication times, monthly joining dates, and detailed channel and engagement statistics may enable linkage to original content or authors, particularly in politically sensitive discourse. Earlier versions may remain accessible through repository history or third-party copies. Original identifier mappings and private audit inputs must not be published.

Content-level labels and derived account-level associations must not be interpreted as verified personal characteristics, political affiliations, or perpetrator status. Users should refrain from re-identification, harassment, surveillance, political profiling, and punitive decisions about individuals.

## 4. Data Removal Requests

Contributors may request removal of their content or associated information by emailing **nesarul@gstu.edu.bd** privately. Requests should include only sufficient information to locate the relevant records, such as a content link or corpus serial number, if available; sensitive personal information should not be posted in public GitHub issues.

The designated author will:

1. Review the request promptly and verify the relevant records using only necessary information.
2. Delete applicable data as soon as possible and within the required seven-calendar-day limit where the YouTube API Services Developer Policies apply, address affected conversational references and repository versions under the authors' control, and record any release update without reproducing removed content.
3. Notify the requester of the action taken.

Removal from BenCoDiC does not remove content from YouTube. The authors cannot guarantee deletion from independently maintained forks, third-party archives, or previously downloaded copies.
