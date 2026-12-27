# Data labeling guide

Assign labels from the message's primary request, not isolated keywords.

## Team labels

| Label | Use when the primary request concerns |
|---|---|
| `billing` | Charges, invoices, payment methods, subscription price, renewal, taxes, discounts |
| `technical` | Product errors, crashes, performance, outages, broken features, failed application behavior |
| `refund` | Returning money, refund eligibility or status, cancellation when the requested outcome is a refund |
| `shipping` | Dispatch, parcel tracking, delivery status, missing or delayed shipments |
| `account` | Credentials, login identity, profile details, account access, compromised accounts |
| `other` | General questions, suggestions, broad feedback, spam, or requests outside the categories above |

### Resolve overlap by requested outcome

- “I paid, but my subscription is still inactive” → `technical` (the requested fix is activation).
- “I was charged twice” → `billing`.
- “Cancel my plan and return the payment” → `refund`.
- “I cannot sign in because the password reset page crashes” → `technical` if the failure is the main issue; `account` if the user only needs account-access help.

## Urgency

Urgency is independent of team. Do not infer it from the product area or the mere presence of a problem.

- `high`: explicit immediate impact, outage, severe business interruption, urgent language, or credible time-critical harm.
- `medium`: a real obstacle or unresolved issue without clear critical impact.
- `low`: general questions, suggestions, routine information requests, or non-urgent feedback.

A technical issue can be low urgency; a billing question can be high urgency. Judge stated impact and language.

## Language

Use `fa` for Persian, `en` for English, `ar` for Arabic, and `mixed` when meaningful code-switching occurs. A product name or common borrowed word alone does not make a message mixed.

## Annotation workflow

1. Read the full message and identify the primary requested outcome.
2. Assign one team and one urgency independently.
3. Preserve original text, including spelling, punctuation, and code-switching.
4. Send ambiguous, contradictory, or context-dependent messages for human adjudication.
5. Record reviewer identity only where collection and privacy rules permit it.

Never invent missing context. Keep messages that cannot be labeled reliably out of training until reviewed.
