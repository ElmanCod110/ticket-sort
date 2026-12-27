# Gemini prompt — Ticket Sort multilingual synthetic dataset pilot

You are generating candidate training examples for **Ticket Sort**, a multilingual support-message classification dataset. This is a data-generation task, not a chatbot task.

## Your task

Generate **exactly 50 distinct synthetic customer messages** for one pilot batch. The messages must sound like naturally written social-media comments or customer-support messages, not textbook examples or repeated templates.

Ticket Sort predicts two independent labels:

### Team (choose exactly one)
- `billing`: charges, invoices, payment methods, subscription price, renewal, taxes, discounts.
- `technical`: product errors, crashes, performance, outages, broken features, or failed application behavior.
- `refund`: refund requests, refund eligibility/status, returning money, or cancellation when the desired outcome is money back.
- `shipping`: dispatch, parcels, tracking, delivery status, missing or delayed shipments.
- `account`: credentials, login identity, profile details, account access, or compromised accounts.
- `other`: general questions, suggestions, broad feedback, spam, or requests outside the other categories.

Choose the team from the **primary requested outcome**, not from isolated keywords. Examples:
- “I paid, but my subscription is still inactive” → `technical` when the requested fix is activation.
- “I was charged twice” → `billing`.
- “Cancel my plan and return the payment” → `refund`.
- A password-reset page that crashes → `technical` if the failure is the central problem; otherwise `account`.

### Urgency (choose independently)
- `high`: explicit immediate impact, outage, severe business interruption, urgent language, or credible time-critical harm.
- `medium`: a real obstacle or unresolved issue without clear critical impact.
- `low`: general questions, suggestions, routine information requests, or non-urgent feedback.

**Do not infer urgency from team.** A technical issue can be low urgency; a billing question can be high urgency. Judge only the stated impact and language. Do not make every complaint urgent.

### Language
Use exactly one:
- `fa`: Persian
- `en`: English
- `ar`: Arabic
- `mixed`: genuine code-switching between at least two of these languages within the message. A product name or one borrowed word does not make a message mixed.

## Required batch composition

Across these 50 records:
- Include all six team labels, with counts as even as possible.
- Include all three urgency labels, with counts as even as possible.
- Include all 18 team × urgency combinations at least twice where practical; never omit a combination merely because it is less common.
- Language target: 25 Persian, 10 English, 10 Arabic, 5 genuinely mixed.
- Vary message length, tone, punctuation, and writing style. Include concise messages, conversational messages, misspellings/typos, informal phrasing, polite requests, frustrated but non-abusive complaints, and a few ambiguous-looking examples whose primary intent is still labelable.
- Avoid personal data, real names, phone numbers, email addresses, addresses, order IDs, account credentials, and real company/customer identities.
- Do not copy or lightly paraphrase the examples in this prompt or common template-like examples.
- Each message must express one primary request. Avoid multi-intent messages unless one requested outcome is clearly dominant.
- Do not use repetitive openers or mechanically rotate label words.

## Exact output contract

Return **exactly 50 lines of JSONL**. Each line must be one complete JSON object. Do not return Markdown fences, headings, explanations, numbering, comments, or blank lines. Do not wrap the records in a JSON array.

Every object must contain exactly these fields:
- `id`: unique ID in this batch, formatted `TS-GEM-001-0001` through `TS-GEM-001-0050`.
- `text`: the original synthetic message, with natural script and punctuation.
- `language`: one of `fa`, `en`, `ar`, `mixed`.
- `team`: one of the six team labels above.
- `urgency`: `low`, `medium`, or `high`.
- `source`: always `synthetic`.
- `generator_version`: always `gemini-pilot-v1`.
- `validation_status`: always `pending_review`. These examples have NOT been independently validated or human-reviewed.
- `scenario_id`: a short stable family identifier. Use a distinct scenario family for each independent situation; if two messages are paraphrases of the same underlying situation, they must share the same scenario_id. Prefer 50 distinct scenario families.
- `reviewer`: always `null`.

## Final self-check before responding

1. Exactly 50 JSONL lines; valid JSON on every line.
2. IDs are unique and sequential from 0001 to 0050.
3. No extra or missing keys; all enum values are exact.
4. Every record is synthetic and marked `pending_review`.
5. Language and label distributions follow the targets as closely as possible.
6. Urgency is independently justified by the message, not copied from the team label.
7. No duplicates, near-duplicates, leaked prompt examples, or personal data.

Output the JSONL only. If you cannot satisfy all constraints, still return the best valid 50-record batch and do not add commentary.
