# BenCoDiC Annotation Guidelines

This document summarizes the context-aware guideline used to assign the binary labels `bully` and `not bully` in BenCoDiC.

## 1. Annotation Rule

Annotators evaluated each target text with its available conversational context. The seven categories below were used as annotation criteria, not as mutually exclusive class labels. A sample was labeled `bully` when at least one criterion was satisfied. Otherwise, it was labeled `not bully`. A sample could satisfy multiple criteria, with no precedence among them. Only the final binary label was retained.

The binary labels represent contextually interpreted, target-directed bullying-related content rather than verified cyberbullying episodes. An identifiable target is required, whereas repetition, power imbalance, and interpersonal relationships between participants are not systematically assessed. Intent is not inferred beyond observable textual and contextual evidence.

The target-directed requirement was applied during the original human annotation process. The wording of Cat1, Cat3, and Cat5 in this public summary was subsequently clarified to reflect the existing target-directed requirement. These documentation clarifications did not introduce new annotation criteria, and no labels were reassessed or changed as a result.

## 2. Training and Context

The guideline was developed in consultation with a sociolinguistics expert, who conducted three one-hour training sessions on the guideline, contextual interpretation, and the distinction between `bully` and `not bully`.

Available context was used as follows:

- **Caption:** caption text
- **Comment:** caption and target comment
- **Reply:** caption, parent comment, and target reply

## 3. Annotation Criteria

### Cat1. Profanity or Slurs

Target-directed vulgar expressions, profane words, swearing, or slurs are labeled `bully` when they function as derogatory attacks against an identifiable person, group, or organization, considering the available conversational context. Profanity used as a general exclamation, without a targeted attack, is not sufficient on its own for a `bully` label.

**Example:** কানকির পুত কি বলে  
**Translation:** What does the son of a prostitute say?

The word **কানকি** (prostitute) functions as a profane and derogatory expression.

### Cat2. Direct Personal Attack

Explicit threats, insults, demeaning expressions, or disparagement directed at an individual are labeled `bully`.

**Example:** তুই তো মীরজাফর  
**Translation:** You are a traitor.

### Cat3. Indirect Personal Attack

Implicit mocking or disparagement of an individual without explicit abusive language is labeled `bully` when the available context supports this interpretation.

**Target text:** এত খিদা  
**Translation:** So much hunger.

**Caption:** জনপ্রতিনিধির হাতে ক্ষমতা হস্তান্তরের বিকল্প নেই: ফারুক  
**Translation:** There is no alternative to transferring power to the people's representatives: Faruk.

The target text appears harmless in isolation but functions as an indirect personal attack in context.

### Cat4. Direct Group or Organizational Attack

Explicit insults, demeaning expressions, dehumanization, or threats directed at a group or organization are labeled `bully`.

**Example:** এরা এখন হায়েনা হয়ে গেছে  
**Translation:** They have become cruel.

### Cat5. Indirect Group or Organizational Attack

Implicit mocking or disparagement of a group or organization without explicit abusive language is labeled `bully` when the available context supports this interpretation.

**Target text:** জাতীয় পার্টির নতুন ভার্সন  
**Translation:** New version of the National Party.

**Caption:** রাষ্ট্রপতি ইস্যুতে নিজেদের অবস্থান স্পষ্ট করলো গণঅধিকার  
**Translation:** Gonadhikar clarified its position on the president issue.

The target text implicitly disparages the organization mentioned in the caption.

### Cat6. Support for Bullying Statements

A comment or reply that explicitly endorses a bullying statement is labeled `bully`.

**Comment:** এদের লজ্জা সরম বলতে কিছুই নেই  
**Translation:** They have no shame at all.

**Reply:** সহমত  
**Translation:** Agree.

The reply is labeled `bully` because it endorses the preceding bullying statement.

### Cat7. Insult through Negative Emojis

Derogatory emojis, such as shoe or dog emojis, are labeled `bully` when the target and surrounding context indicate an insult toward a person, group, or organization. Emoji presence alone is not sufficient.

## 4. Edge Cases

For indirect attacks, contextual evidence of target-directed mockery or disparagement was required, rather than merely the possibility that an expression might provoke or irritate its recipient. Neutral expressions, agreement replies, emojis, and sarcasm were interpreted using the available conversational context, as illustrated in Cat3, Cat5, Cat6, and Cat7. Romanized Bengali and code-mixed texts posed different linguistic challenges because of non-standard Romanized spelling and script mixing. These variations were considered during interpretation before applying the same seven annotation criteria.

## 5. Boundary Between Targeted Attacks and Political Criticism

The following examples are actual labeled comments from BenCoDiC. Both are associated with the same source-video caption (`slno = 26190`), which discusses a state minister's statements about sensitive social-media content.

### Example 1: Legitimate Political Criticism

**Corpus ID:** `slno = 26204`  
**Text:** আপনার সকল বক্তব্যই প্রত্যাখ্যান করলাম!  
**Translation:** I reject all your statements!  
**Label:** `not bully`

**Explanation:** The comment expresses disagreement with the public figure's statements without a personal insult or threat.

### Example 2: Target-Directed Profanity

**Corpus ID:** `slno = 26321`  
**Text:** খানকি**পোলা  
**Translation:** Son of a prostitute  
**Label:** `bully`

**Explanation:** The comment uses a derogatory, profane expression. Although the individual is not explicitly named in the comment, the associated source-video context supports its interpretation as a targeted personal insult.

These examples illustrate the distinction between legitimate criticism and contextually targeted derogatory attacks. Their original texts and binary labels are available in the released corpus.

## Retrospective Criterion-Level Assessment

The seven categories are non-mutually exclusive annotation criteria used to operationalize contextually interpreted target-directed abusive or aggressive content. Legitimate political criticism, disagreement, neutral comparisons, and calls for lawful accountability do not independently satisfy these criteria.

A blinded retrospective assessment of 300 randomly selected instances was conducted to examine the frequency and overlap of Cat1–Cat7. The original binary labels were retained. The assessment procedure, aggregate findings, and limitations are documented in [CRITERION_AUDIT.md](CRITERION_AUDIT.md).