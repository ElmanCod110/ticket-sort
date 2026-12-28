# Independent AI review — Ticket Sort pilot batch 001

Use this prompt in a **fresh Gemini conversation**. Do not reuse the chat that generated the dataset. Attach the original JSONL file and the semantic-audit JSON report (the report is optional context).

Your task is independent quality screening, not rewriting the dataset.

## Required output

Create and attach a downloadable UTF-8 JSONL file named exactly:

ticket_sort_pilot_001_ai_review.jsonl

Do not print the records in chat. The file must contain exactly one JSON object per original record, preserving every original id, with no markdown fences, no header, no blank lines, and no extra keys. For this pilot, expect exactly 500 output lines.

Each line must have exactly these keys:
- id: exact source ID
- decision: confirm, correct, reject, or uncertain
- team: independently proposed label: billing, technical, refund, shipping, account, or other
- urgency: independently proposed label: low, medium, or high
- confidence: numeric value from 0.0 to 1.0
- rationale: concise evidence-based explanation, maximum 500 characters

## Review policy

1. Read each complete message. Decide team from the primary requested outcome, not isolated keywords.
2. Judge urgency independently from team. Use only impact, consequence, and deadline stated in the message. Do not infer high urgency from a topic or from words such as “now” alone.
3. Treat original labels as hypotheses, not answers. Independently check every message, including records without heuristic flags.
4. Use confirm only when both proposed labels match the original labels and you are confident. Use correct when either label should change. Use reject for malformed, incoherent, spam-like, privacy-sensitive, or unusable samples. Use uncertain when context is insufficient or labels are genuinely ambiguous.
5. Never invent missing context, add facts, rewrite message text, or fabricate IDs. Preserve Persian, English, Arabic, and mixed-language meaning.
6. Treat audit flags as weak pointers only. They may be false positives. Absence of a flag does not mean correctness.
7. Be conservative. If confidence is below 0.95, do not use confirm; use uncertain or correct as appropriate.
8. For correct, provide your best proposed labels, but do not modify the source dataset. The repository importer will keep original labels and quarantine the record.
9. Do not include personal data in rationales. If a message appears to contain personal data, prefer reject and explain generically without echoing the data.
10. Verify every source ID appears exactly once, exactly 500 lines exist, all enum values are valid, and the file is valid UTF-8 JSONL.

If your interface cannot create a downloadable file, do not paste 500 lines into chat. State only that file attachment is unavailable.

The output is a machine-readable review artifact, not a narrative report. Do not include summaries, code fences, commentary, or extra fields.
