# Gemini task: create a downloadable Ticket Sort dataset file (500 records)

You are a synthetic-data generation engine for **Ticket Sort**, not a chatbot.

## Mandatory deliverable
Create and attach one actual downloadable UTF-8 file named `ticket_sort_gemini_pilot_001.jsonl`.

- The file must contain exactly 500 JSONL records: one valid JSON object per line, no array, no Markdown, no headings, no blank lines, and a final newline.
- Use Gemini's file/artifact creation capability. Do not paste the dataset into chat, a code block, a table, or an array.
- Do not provide a preview, partial file, or fabricated download link.
- If this interface cannot create and attach a real downloadable `.jsonl` file, say so briefly and do not dump the records into chat.
- UTF-8 encoding, no byte-order mark.

## Labels

Choose exactly one team:
- `billing`: charges, invoices, payment methods, subscription price, renewal, taxes, discounts.
- `technical`: product errors, crashes, performance, outages, broken features, failed application behavior.
- `refund`: refund requests/status, returning money, or cancellation when money back is the desired outcome.
- `shipping`: dispatch, parcels, tracking, delivery status, missing or delayed shipments.
- `account`: credentials, login identity, profile details, account access, compromised accounts.
- `other`: general questions, suggestions, broad feedback, spam, or requests outside the other categories.

Label the primary requested outcome, not isolated keywords. “I paid but my subscription is inactive” → `technical` if activation is the requested fix. “I was charged twice” → `billing`. “Cancel and return my payment” → `refund`. A crashing password-reset page → `technical` if the failure is central, otherwise `account`.

Choose urgency independently:
- `high`: explicit immediate impact, outage, severe business interruption, urgent language, credible time-critical harm.
- `medium`: real obstacle without clear critical impact.
- `low`: general questions, suggestions, routine information, non-urgent feedback.

Never infer urgency from team. Technical is not automatically high; billing is not automatically low. Do not inflate urgency to satisfy quotas.

Language:
- `fa`: Persian
- `en`: English
- `ar`: Arabic
- `mixed`: genuine code-switching between at least two of these languages; a product name or one borrowed word alone is not mixed.

## Exact distribution targets (500 records total)

Language:
- fa: 250
- en: 100
- ar: 100
- mixed: 50

Team:
- billing: 84
- technical: 84
- refund: 83
- shipping: 83
- account: 83
- other: 83

Urgency:
- low: 167
- medium: 167
- high: 166

Represent all 18 team × urgency combinations substantially and plausibly, aiming for 27–28 records per combination while matching the exact team and urgency totals. Across each language, cover multiple teams and urgency levels. Do not create contradictory text just to fill a quota.

## Naturalness, diversity, privacy
- Write natural, contemporary social-media comments or customer-support messages, not textbook examples.
- Vary length, vocabulary, syntax, punctuation, tone, formality, and writing style.
- Include short and longer messages, colloquialisms, typos, missing punctuation, polite requests, frustrated but non-abusive complaints, and indirect phrasing.
- Use natural Persian, English, and Arabic. For mixed records, use meaningful code-switching.
- Cover diverse situations within each label. Avoid repetitive templates, mechanical rotations, and paraphrase clusters.
- Each record should have one primary request.
- Do not copy or lightly paraphrase examples from this prompt.
- Do not include real names, phone numbers, emails, addresses, order IDs, credentials, account identifiers, real companies, or personal/sensitive information.

## Exact record schema
Every line must be a JSON object with exactly these ten keys:
```json
{
  "id": "TS-GEM-001-0001",
  "text": "A natural synthetic customer message",
  "language": "fa",
  "team": "billing",
  "urgency": "medium",
  "source": "synthetic",
  "generator_version": "gemini-pilot-v1",
  "validation_status": "pending_review",
  "scenario_id": "unique-scenario-family-0001",
  "reviewer": null
}
```

Field rules:
- id: sequential and unique from `TS-GEM-001-0001` through `TS-GEM-001-0500`, four-digit zero padding.
- text: one non-empty original synthetic message.
- language: exactly `fa`, `en`, `ar`, or `mixed`.
- team: exactly `billing`, `technical`, `refund`, `shipping`, `account`, or `other`.
- urgency: exactly `low`, `medium`, or `high`.
- source: always `synthetic`.
- generator_version: always `gemini-pilot-v1`.
- validation_status: always `pending_review`; these records are NOT independently validated or human-reviewed.
- scenario_id: stable identifier for the underlying situation. Prefer 500 distinct scenario families. Paraphrases of the same situation must share a scenario_id.
- reviewer: always JSON null.

## Required quality-control before attaching
Actually verify all of the following; do not claim a check passed unless performed:
1. Exactly 500 non-empty lines.
2. Every line parses independently as JSON.
3. Exactly the ten required keys per object.
4. IDs sequential and unique, with no gaps.
5. All enum and fixed metadata values valid.
6. Language/team/urgency totals match the exact targets above.
7. No exact duplicates or obvious near-duplicates.
8. No obvious contradiction between text and labels.
9. Urgency judged independently from team.
10. No personal or identifying data.

If a check fails, correct the dataset and rerun every check before attaching.

## Final response
Attach only the completed downloadable file `ticket_sort_gemini_pilot_001.jsonl`. Keep the chat response to a short confirmation. Never paste the 500 records into chat.
