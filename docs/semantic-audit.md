# Candidate semantic audit

The semantic audit is a conservative triage step for incoming candidate datasets. It is offline, does not call an external API, does not rewrite labels, and must not be treated as an automatic approval gate.

## Run it

From the repository root:

```bash
python -m data_factory.semantic_audit \
  --input data/incoming/gemini/pilot_batch_001.jsonl \
  --report data/evaluation/pilot_batch_001_audit.json \
  --review-queue data/evaluation/pilot_batch_001_review_queue.jsonl
```

The report contains aggregate flag counts and candidate IDs. The review queue contains only flagged original records, with an additional `audit_flags` field. The source JSONL remains unchanged.

## What it checks

- Conflicting or mismatched keyword signals for the assigned support team.
- High-urgency labels without configured urgency or critical-impact phrases, and low-urgency labels with those phrases.
- Obvious language/script inconsistencies and unconfirmed mixed-language labels.
- Possible email addresses, URLs, and phone-like strings.
- Very short or unusually long messages.
- Conservative near-duplicate candidates.

These are review signals, not semantic verdicts. Keyword matching cannot reliably resolve the primary requested outcome, Persian and Arabic share much of their writing system, and urgency can be conveyed without a fixed phrase. A flagged record is not necessarily wrong; an unflagged record is not necessarily correct.

## Pilot batch 001 findings

The first 500-record Gemini pilot produced the following initial audit:

| Measure | Result |
|---|---:|
| Records audited | 500 |
| Records flagged for review | 172 |
| Records without heuristic flags | 328 |
| `high_without_explicit_signal` | 71 |
| `low_with_high_urgency_signal` | 6 |
| `multiple_team_topics` | 64 |
| `team_signal_mismatch` | 55 |

Flag counts overlap: one record may have more than one flag. The 172 flagged records are not 172 confirmed labeling errors.

The first review pass exposed two important weaknesses in the initial rules:

1. **Urgency phrase coverage was too narrow.** Many high-urgency examples described a concrete outage, imminent deadline, security incident, or business interruption without using one of the configured trigger phrases. These were incorrectly flagged as missing an urgency signal.
2. **Temporal and negated wording caused false positives.** A bare “now” can appear in a routine question, and the substring “urgent” appears in “not urgent”. Neither should independently trigger a high-urgency conflict.

The audit rules now include additional multilingual impact/deadline patterns, ignore a bare temporal “now”, and recognize common negated-urgency phrases. Focused regression tests cover these cases. Team-topic flags remain deliberately conservative: incidental payment, account, invoice, or delivery words can coexist with a different primary requested outcome.

A second CI run after the rule update, using the same unchanged source batch, reported 165 flagged records and 335 without flags. The low-urgency/high-signal conflict count fell from 6 to 0; high-urgency records without a configured signal fell from 71 to 68. Multiple-topic and team-mismatch counts remained 65 and 54 respectively. This is a modest reduction in heuristic noise, not proof of improved label accuracy. The remaining 68 high-urgency flags still require human review, and the rule set should not be expanded simply to force a zero-flag report.

For interpretation examples and the review workflow, see [pilot batch 001 review notes](pilot-batch-001-review.md).

## Human review

Review both labels independently using [the labeling guide](data-labeling.md). Keep uncertain candidates in `pending_review`. Mark a record `human_reviewed` only after a human annotator has checked the original text and both labels. Record adjudication decisions separately; do not silently overwrite the raw Gemini batch.

Do not use this synthetic pilot as the final evaluation set. Model evaluation still requires independently collected and human-labeled examples.
