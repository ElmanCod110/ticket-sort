# Candidate semantic audit

The semantic audit is a conservative triage step for incoming candidate datasets. It does not use an external API or model, does not rewrite labels, and must not be treated as an automatic approval gate.

## Run it

From the repository root:

\`\`\`bash
python -m data_factory.semantic_audit \
  --input data/incoming/gemini/pilot_batch_001.jsonl \
  --report data/evaluation/pilot_batch_001_audit.json \
  --review-queue data/evaluation/pilot_batch_001_review_queue.jsonl
\`\`\`

The report contains aggregate flag counts and candidate IDs. The review queue contains only flagged original records, with an additional \`audit_flags\` field. The source JSONL remains unchanged.

## What it checks

- Conflicting or mismatched keyword signals for the assigned support team.
- High-urgency labels without configured explicit urgency phrases, and low-urgency labels with such phrases.
- Obvious language/script inconsistencies and unconfirmed mixed-language labels.
- Possible email addresses, URLs, and phone-like strings.
- Very short or unusually long messages.
- Conservative near-duplicate candidates.

These are review signals, not semantic verdicts. Keyword matching cannot reliably resolve the primary requested outcome, Persian and Arabic share much of their writing system, and urgency can be conveyed without a fixed phrase. A flagged record is not necessarily wrong; an unflagged record is not necessarily correct.

## Human review

Review both labels independently using [the labeling guide](data-labeling.md). Keep uncertain candidates in \`pending_review\`. Mark a record \`human_reviewed\` only after a human annotator has checked the original text and both labels. Record adjudication decisions separately; do not silently overwrite the raw Gemini batch.

Do not use this synthetic pilot as the final evaluation set. Model evaluation still requires independently collected and human-labeled examples.
