# Data labeling guide

Assign labels from the message's primary request and intended outcome, not isolated keywords.

## Team labels

| Label | Use when the primary request concerns |
|---|---|
| `billing` | Charges, invoices, payment methods, subscription price, renewal, taxes, discounts, or payment processing |
| `technical` | Product errors, crashes, performance, outages, broken features, failed application behavior, or a payment flow that is technically broken |
| `refund` | Returning money, refund eligibility or status, or cancellation when the requested outcome is money back |
| `shipping` | Dispatch, parcel tracking, delivery status, missing or delayed shipments |
| `account` | Credentials, login identity, profile details, account access, compromised accounts |
| `other` | General questions, suggestions, broad feedback, spam, or requests outside the categories above |

### Resolve overlap by requested outcome

- “I paid, but my subscription is still inactive” → `technical` (the requested fix is activation).
- “I was charged twice; explain the duplicate charge” → `billing` (the request is to investigate payment processing).
- “I was charged twice; return the extra payment” → `refund` (the explicit requested outcome is money back).
- “The payment page crashes for every customer” → `technical` (the payment words describe a broken product flow).
- “The parcel arrived damaged; I want my money back” → `refund`.
- “The parcel has not arrived; where is it?” → `shipping`.
- “I cannot sign in because the password-reset page crashes” → `technical` if the failure is the main issue; `account` if the user only needs account-access help.

A message may contain several topic words. Do not assign multiple teams. Identify the one action the user most wants support to take.

## Urgency

Urgency is independent of team. Do not infer it from the product area or the mere presence of a problem.

- `high`: active outage, severe business interruption, security compromise, data loss, immediate safety concern, or a hard deadline with a concrete consequence.
- `medium`: a real obstacle or unresolved issue without clear critical impact; the user may have a workaround or no immediate deadline.
- `low`: general questions, suggestions, routine information requests, or non-urgent feedback.

### Urgency calibration

- “Not urgent at all; the tooltip is slightly clipped” → `low`.
- “What is the minimum order amount right now?” → `low`; the word “now” alone is not urgency.
- “My invoice is missing a tax breakdown” → usually `medium` or `low`, depending on the stated impact.
- “All users are locked out and our launch is blocked” → `high`.
- “The event starts in 20 minutes and nobody can check in” → `high`.
- “A suspicious person accessed our admin account and is deleting members” → `high`.

Words such as “today”, “tomorrow”, “now”, “urgent”, or an exclamation mark are not sufficient by themselves. Check whether the message states a concrete impact or deadline. Negated urgency (“not urgent”, “فوری نیست”) must not be labeled high.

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
