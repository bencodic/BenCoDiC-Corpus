# BenCoDiC Privacy Policy

BenCoDiC is a non-commercial academic research project led by Md. Nesarul Hoque, Department of Computer Science and Engineering, Gopalganj Science and Technology University, Bangladesh. This policy explains the data practices of the research software and corpus. BenCoDiC is not affiliated with or endorsed by YouTube or Google.

## 1. YouTube services and information collected

The research scripts use YouTube Data API v3 to retrieve publicly accessible video titles, publication dates, duration and engagement statistics; comments and replies, their identifiers, author display names, publication times and engagement statistics; and channel identifiers, titles, creation dates and numerical channel statistics. Historical channel-identifier resolution also used automated webpage parsing. No contributor was contacted or asked to authorize access to private account data. The collection workflow is described in [DATA_EXTRACTION.md](DATA_EXTRACTION.md).

The scripts are executed privately by the researcher, using the researcher's own Google environment. They are not a public web application, do not provide a public account or login interface and do not ask corpus users or YouTube contributors for their account passwords or tokens. The project does not serve advertisements or intentionally collect browsing data or cookies from dataset users. GitHub and Google services are operated separately and may process information under their own policies.

See the [YouTube Terms of Service](https://www.youtube.com/t/terms), [YouTube API Services Terms of Service](https://developers.google.com/youtube/terms/api-services-terms-of-service), [YouTube API Services Developer Policies](https://developers.google.com/youtube/terms/developer-policies), [Google Privacy Policy](https://policies.google.com/privacy) and [GitHub Privacy Statement](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement). If a Google account holder has granted the research software access, permissions may be reviewed or revoked through [Google Account permissions](https://security.google.com/settings/security/permissions). This does not itself delete data already collected.

## 2. Purpose, processing and disclosure

The data were used to develop and evaluate a Bengali corpus for context-aware cyberbullying-content detection and related academic research. Processing included integration, data cleaning, human annotation and auxiliary labeling. Author-created labels are research judgments, not YouTube-provided classifications. Annotators and research collaborators received relevant annotation or validation materials as needed; raw source identifier mappings are not intended for public disclosure.

The extraction scripts originally wrote intermediate outputs to Google Sheets. The original extracted data are stored on the principal researcher's personal computer and in his Google Drive/Sheets account; access to those original data is limited to him. The privacy-reduced CSV has replaced the earlier pseudonymized CSV in the public GitHub repository and is available to external researchers and other visitors without registration. Earlier versions may remain in repository history or in third-party copies. The research team intends to limit access to original identifiers and avoid public redistribution of raw extraction files. The public repository does not technically enforce individual acknowledgment of these documents.

## 3. Privacy-reduced revision and residual risk

The current privacy-reduced public representation preserves 50,250 textual instances and 24 columns. It pseudonymizes comment and reply authors' channel IDs, handles and titles, replaces comment and reply content IDs with internal identifiers, represents publication times at hourly precision in UTC and channel joining dates at monthly precision. Source-video IDs and source-news-channel information remain, as do full text, conversational relationships, human labels and exact engagement/channel statistics. See [DATA_SCHEMA.md](DATA_SCHEMA.md).

Pseudonymization is not anonymization. Full text, source-video references, persistent pseudonyms, time attributes and exact statistics may permit linkage to original public content or contributors. Re-identification is especially sensitive in political discourse. Earlier releases or downloaded copies may be accessible independently of the revised representation.

## 4. Retention, sharing and platform-policy status

Data were extracted between January 10 and March 19, 2025. The resulting historical snapshot has not been periodically refreshed. The ordinary YouTube API policy generally requires API data collected without source-user authorization to be refreshed or deleted within 30 calendar days (Section III.E.4). Automated webpage parsing also raises concerns under Section III.E.6. No special long-term retention or redistribution authorization has been obtained; public accessibility and pseudonymization do not establish such permission.

The project has submitted a request to YouTube API Services seeking written guidance and, if available, authorization for five-year retention from approval, with potential renewal, and public redistribution for non-commercial academic research. Receipt of the request has been acknowledged, but no such authorization has yet been obtained. These are requested arrangements, not existing permissions. Any continued retention, continued public availability or redistribution of the current release, or alternative controlled access is subject to applicable policies, rights and explicit authorization where required. A pending request does not suspend existing obligations. The project will seek guidance on remediation of historic storage and distribution and on refresh, deletion, and permitted data fields. Future collection should avoid webpage scraping and use the direct API author-channel identifier where available.

The MIT licence for the authors' original scripts does not licence YouTube content or third-party metadata. No independent open-data licence is granted for the corpus.

## 5. Removal and privacy inquiries

Contributors may contact the designated researcher at **nesarul@gstu.edu.bd** to request removal of their content or information or to ask about privacy practices. Provide only information necessary to locate records (for example, a content link or corpus serial number). Do not post identifying information in a public issue.

The researcher will verify the relevant records using only necessary information, delete applicable stored data promptly and within seven calendar days where the YouTube API deletion requirement applies, address affected conversational references and repository versions under the team's control, and notify the requester. Release-update records should not reproduce removed material. Removal from BenCoDiC does not delete content on YouTube; contributors may use the relevant YouTube controls for that purpose. Deletion from independently maintained forks, archives and previous downloads cannot be guaranteed.

## 6. Responsible use

Before running the research scripts or using the research resource, read and agree to this policy and the [Terms of Use](TERMS_OF_USE.md). Do not use the resource to identify, contact, harass, surveil, politically profile or punish individual contributors. A content-level research label or resolved channel identifier is not proof of a person's identity, political affiliation, repeated bullying behavior or perpetrator status.

Additional details are available in [ETHICS_AND_DATA_USE.md](ETHICS_AND_DATA_USE.md). The privacy contact is **nesarul@gstu.edu.bd**.
