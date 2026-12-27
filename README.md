# Ticket Sort

[GitHub repository](https://github.com/ElmanCod110/ticket-sort)

Ticket Sort is an offline, multilingual text-classification engine for routing social-media comments and customer-support messages.

It predicts two independent labels:

- **Team:** `billing`, `technical`, `refund`, `shipping`, `account`, or `other`
- **Urgency:** `low`, `medium`, or `high`

The first milestone establishes a reproducible data pipeline. No model-quality or accuracy claims are made yet.

## Project principles

- Persian, English, and Arabic are first-class languages; mixed-language messages are included.
- Runtime inference is intended to work fully offline.
- Team and urgency are separate classification tasks. Urgency must not be inferred from team.
- Synthetic data is useful for bootstrapping and tests, not a substitute for independently labeled real-world evaluation data.
- Ambiguous or low-confidence predictions should be routed for human review.

## Generate a starter dataset

Requires Python 3.11 or newer.

```bash
python -m data_factory.dataset_builder --count 40 --output data/generated/starter.jsonl --seed 42
python -m data_factory.dataset_builder --validate data/generated/starter.jsonl
```

The initial scenario bank contains 40 distinct starter templates. The generator refuses to oversample it; expand and review scenarios before generating a larger corpus.

Generated examples are marked `source: synthetic` and `validation_status: rule_checked`. Automated checks catch malformed records and obvious contradictions; they do not prove semantic correctness. Human review is required before training.

## Development

```bash
python -m pip install -r requirements-dev.txt
python -m pytest
```

See [docs/data-labeling.md](docs/data-labeling.md) for annotation rules, [docs/dataset-design.md](docs/dataset-design.md) for quality and split requirements, and [docs/semantic-audit.md](docs/semantic-audit.md) for candidate-review tooling.
