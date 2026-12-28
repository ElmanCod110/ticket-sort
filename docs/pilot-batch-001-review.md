# Pilot batch 001: review notes

## Scope

This note records a first-pass inspection of the heuristic report for the 500 synthetic records in `data/incoming/gemini/pilot_batch_001.jsonl`. It is not a human annotation sign-off and does not approve any record for training.

The initial CI artifact reported:

- 500 records audited
- 172 records with at least one heuristic flag
- 328 records without heuristic flags
- 71 `high_without_explicit_signal` flags
- 6 `low_with_high_urgency_signal` flags
- 64 `multiple_team_topics` flags
- 55 `team_signal_mismatch` flags

Flag counts overlap and therefore do not sum to the number of flagged records.

## What the flagged queue tells us

### Urgency

The original high-urgency lexicon missed many clear impact patterns. Examples in the queue include:

- A workshop whose doors open shortly, while attendee check-in is completely unavailable.
- A business account about to be suspended while a payment deadline expires.
- A suspected account takeover with unauthorized access or active deletion.
- A service outage affecting every user or customer.
- A perishable shipment that will be spoiled if it misses the same-day delivery window.

These are plausible high-urgency cases even when they do not contain the small set of phrases in the first audit version. The first 71 high-urgency flags therefore cannot be interpreted as 71 bad labels.

The six low-urgency conflicts also exposed rule weaknesses. Examples include an explicitly “not urgent” cosmetic tooltip issue and routine questions that merely use the word “الان” (“now”). A temporal word alone is not an urgency signal, and negated urgency must be respected.

The audit now recognizes a wider set of multilingual urgency/impact phrases, no longer treats a bare “الان” as high urgency, and suppresses common negated-urgency matches. Regression tests cover the observed failure patterns.

### Team labels

The team checks rely on broad keyword families. A single message can legitimately mention billing, an account, delivery, and a refund while still having one clear requested outcome. For example:

- A refund-status question can mention a bank account and payment history but still belong to `refund`.
- A technically broken checkout can mention payments while the requested fix is technical.
- A shipping request can mention an invoice or customs document without becoming a billing request.

The 64 multiple-topic and 55 mismatch counts are review workload indicators, not verified errors. In the first inspection of the mismatch queue, many alerts appeared to come from incidental vocabulary rather than a contradictory primary outcome. The updated labeling guide and generation prompt now make the requested-outcome rule more explicit and provide cross-label examples.

## Actions before pilot batch 002

1. Keep batch 001 unchanged as the raw generator output.
2. Use the review queue as a worklist, not as an automatic rejection list.
3. Have a human reviewer adjudicate both labels for every candidate intended for training.
4. Record reviewer decisions in a separate reviewed export; do not silently rewrite the raw file.
5. For future generated batches, use the updated prompt and rerun structural validation, duplicate checks, and semantic triage.
6. Maintain an independent, human-labeled evaluation set. This synthetic pilot must not become the final test set.

## Second audit after rule refinement

The revised code was run by GitHub Actions against the same unchanged 500-record source file:

| Measure | Initial audit | Revised audit |
|---|---:|---:|
| Records flagged | 172 | 126 |
| Records without flags | 328 | 374 |
| High urgency without configured signal | 71 | 68 |
| Low urgency with high signal | 6 | 0 |
| Multiple team topics | 64 | 31 |
| Team signal mismatch | 55 | 36 |

The revised rules removed the six observed low-urgency conflicts, including the negated phrase “not urgent” and routine uses of “الان”. They also recognized several additional impact/deadline patterns. The remaining high-urgency flags are not automatically incorrect; examples still include urgent cases whose wording is not yet represented in the phrase list. Team-topic counts can rise or fall as language coverage changes and remain triage signals only.

The final CI artifact for the whole-word matcher reports 126 flagged records and 374 without flags. Its flag counts are 68 high-urgency-without-configured-signal, 31 multiple-team-topics, and 36 team-signal-mismatch. Counts overlap; they are flags, not unique records. A follow-up code review found a substring false positive: the short Persian technical signal “هنگ” also appears inside “هماهنگ” (“coordinate”). The team matcher was updated to use whole-word/phrase boundaries, with regression tests for Persian “هماهنگ”, standalone “هنگ”, and English “download” versus “down”.

## Important limitation

The revised heuristic audit is still a keyword-based triage tool. It can miss semantic errors and can still produce false positives, especially for Persian/Arabic script overlap and multi-topic messages. A clean audit report is not evidence that a record is correct.

## Independent AI screening

A separate AI screening handoff is documented in [AI-assisted candidate screening](ai-assisted-screening.md). It checks all 500 candidates in a fresh model session. Only high-confidence (at least 0.95) confirmations that agree with both original labels can receive the ai_confirmed status. Corrections are not silently applied; uncertain or corrected candidates remain quarantined. This is a synthetic-data quality gate, not human ground truth.
