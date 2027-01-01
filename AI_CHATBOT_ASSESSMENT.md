# BenCoDiC: Preliminary AI Chatbot Assessment

## 1. Objective and reference labels

Before the main two-tier human annotation process, a preliminary assessment examined the feasibility of using free-tier AI chatbots to generate binary cyberbullying labels for corpus construction.

The same 500 textual instances from a single source-video discussion (caption `slno = 695` and its associated comments and replies) were evaluated in all four runs for each chatbot. Reference labels were assigned for this assessment by a senior domain expert who subsequently served as a Level-2 annotator. Accuracy was calculated as the percentage of the 500 chatbot-generated labels matching these reference labels. This single-expert reference set was separate from the subsequent two-tier corpus annotation procedure.

## 2. Input and original prompt

The records were submitted in batches of up to 30 per chat, using the same prompt and two input columns (`Text` and `Content Type`), with instances arranged in conversational hierarchy.

The following is the original instruction prompt, reproduced as supplied by the authors. The individual input records are omitted.

> The input table contains two columns: `Text` and `Content Type`. Each record represents a YouTube video caption, comment, or reply, arranged according to the caption–comment–reply hierarchy. Add a column named `bullyLabel` and assign either `bully` or `not bully` to each record. Return the completed table in Google Sheets format. The input records are provided below:

The prompt specified the input hierarchy, binary labeling task, and output format. It did not include the detailed annotation criteria subsequently used in human annotation. The availability of complete conversational context in every batch was not independently verified.

## 3. Chatbot configurations and evaluation dates

Five services were assessed through their free-tier chatbot interfaces: ChatGPT, Grok, DeepSeek, Gemini, and Perplexity. The exact backend model versions and possible automatic model routing were not independently verified; the results therefore describe the tested services rather than fixed model checkpoints.

| Evaluation | Account | Period | Dates (2025) |
|---|---|---|---|
| E-1 | A | X | August 10–11 |
| E-2 | B | X | August 10–11 |
| E-3 | A | Y | August 14–15 |
| E-4 | B | Z | August 18–19 |

The account and date combinations do not form a fully crossed experimental design. Consequently, their individual effects cannot be isolated.

## 4. Results

Accuracy is reported as a percentage. The reported 95% confidence intervals are Student's t-intervals calculated over the four run-level accuracy scores (three degrees of freedom). They are retained as descriptive summaries of run-level variability, not item-level confidence intervals or evidence of independent replication.

| Chatbot | E-1 | E-2 | E-3 | E-4 | Mean | 95% run-level CI |
|---|---:|---:|---:|---:|---:|---:|
| ChatGPT | 71.00 | 71.40 | 69.80 | 76.60 | 72.20 | 67.41–76.99 |
| Grok | 80.20 | 75.80 | 82.00 | 81.00 | 79.75 | 75.40–84.10 |
| DeepSeek | 76.00 | 75.60 | 78.00 | 74.40 | 76.00 | 73.62–78.38 |
| Gemini | 71.40 | 70.40 | 69.60 | 71.20 | 70.65 | 69.34–71.96 |
| Perplexity | 70.60 | 69.60 | 68.00 | 66.00 | 68.55 | 65.35–71.75 |

## 5. Interpretation and limitations

The predefined 90% accuracy threshold was a conservative, study-specific decision criterion for automated annotation, not an empirically validated reliability standard. The observed discrepancies and practical limitations of the free-tier services informed the choice of human annotation for the corpus. This criterion does not apply to the supervised transformer benchmark, which evaluates prediction of existing human-annotated labels and the contribution of conversational context.

The assessment was limited to 500 instances from one source-video discussion, a single-expert reference set, the original minimally specified prompt, and the free-tier service configurations available during the evaluation periods. The same instances were reused across runs, and backend model changes could not be ruled out. These findings should not be interpreted as a comprehensive or version-controlled comparison of chatbot models or as evidence that AI-assisted annotation is generally unsuitable.
