# Dataset design and quality policy

## Record format

Each JSONL line is one independent message. The canonical field contract is in [schema.json](../data/schema.json).

- `id`: stable unique record identifier
- `text`: original message text
- `language`: `fa`, `en`, `ar`, or `mixed`
- `team`, `urgency`: independent classification targets
- `source`: `synthetic` or `real`
- `generator_version`: synthetic provenance
- `validation_status`: `pending_review`, `rule_checked`, `human_reviewed`, or `rejected`
- `scenario_id`: scenario family for leakage-safe splitting
- `reviewer`: optional reviewer identifier, otherwise null

## Data lifecycle

1. Scenario design defines intent, language, team, and urgency separately.
2. Comment generation creates candidate text and provenance.
3. Structural and conservative heuristic validation flags malformed or suspicious examples.
4. Quality filtering removes exact normalized duplicates and records rejections.
5. Human review resolves semantic ambiguity and approves data for training.
6. Dataset export creates versioned, reproducible artifacts.

Automated checks are triage aids, not an independent oracle. They cannot establish semantic correctness for all languages.

## Splitting and leakage prevention

Do not randomly split individual rows when several rows derive from the same scenario, conversation, customer, or source. Group by `scenario_id` (and conversation/customer/source where available) before assigning train, validation, and test partitions. Keep related paraphrases in one partition.

The final test set must be independent of synthetic generation and training decisions, with human-reviewed labels. Synthetic data may bootstrap development but must not be presented as final evidence of generalization.

## Privacy and provenance

Do not commit private customer messages, credentials, personal identifiers, or sensitive support content. Obtain appropriate permission, minimize personal data, and document lawful source and consent/retention constraints before importing real data.

## Known limitations

The starter scenario bank is intentionally small and repetitive. It exists to test the pipeline and label contract, not train a production classifier. Broader natural-language coverage, human-reviewed samples, class balancing, adversarial examples, and independent evaluation remain future work.
