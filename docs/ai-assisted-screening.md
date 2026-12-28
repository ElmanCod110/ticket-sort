# AI-assisted candidate screening

A separate AI pass can screen synthetic candidates without requiring a person to inspect every row manually.

## One-time pilot workflow

1. Run GitHub Actions for the branch containing the pilot data.
2. Download the pilot-batch-001-semantic-audit artifact. It contains the heuristic report and flagged-record queue.
3. Start a fresh Gemini conversation and use the independent-review prompt at prompts/gemini_independent_review.md. Attach the original data/incoming/gemini/pilot_batch_001.jsonl and the audit JSON report.
4. Ask Gemini to create ticket_sort_pilot_001_ai_review.jsonl as a downloadable file. Do not ask it to print the rows in chat.
5. Add the returned file at data/incoming/gemini/pilot_batch_001_ai_review.jsonl on the PR branch.
6. CI validates completeness and applies the conservative policy. Download the pilot-batch-001-ai-screening artifact for the screened JSONL and summary.

This is a file handoff, not a requirement to read or manually label hundreds of examples. The raw source remains unchanged.

## Automatic acceptance policy

A record is marked ai_confirmed only when:
- The independent reviewer returns decision=confirm.
- Both proposed labels exactly match the original labels.
- Confidence is at least 0.95.
- Every source ID appears exactly once, with no unknown or missing IDs.

Suggested corrections are never silently applied. Corrections, low-confidence confirmations, and uncertain decisions become needs_review. Explicitly rejected records become rejected. Original text and labels are preserved; the AI proposal is recorded separately.

## Limits

ai_confirmed means a separate AI pass agreed with both labels under a strict threshold. It is a useful quality filter for a synthetic training pilot, not human ground truth. Keep a separately human-labeled evaluation set; do not use this synthetic pilot as the final test set or publish accuracy claims from it.

The workflow prefers quarantine over guessing. A smaller clean candidate pool is better than silently changing labels based on an uncertain model opinion.
