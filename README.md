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
- Synthetic candidates can receive a separate AI screening pass; uncertain or conflicting labels remain quarantined.
- AI-screened synthetic data is not a substitute for an independently human-labeled evaluation set.

## Generate a starter dataset

Requires Python 3.11 or newer.

```bash
python -m data_factory.dataset_builder --count 40 --output data/generated/starter.jsonl --seed 42
python -m data_factory.dataset_builder --validate data/generated/starter.jsonl
```

The initial scenario bank contains 40 distinct starter templates. The generator refuses to oversample it; expand and review scenarios before generating a larger corpus.

Generated examples are marked `source: synthetic` and `validation_status: rule_checked`. Automated checks catch malformed records and obvious contradictions; they do not prove semantic correctness.

## Development

```bash
python -m pip install -r requirements-dev.txt
python -m pytest
```

For the first multilingual two-head model baseline and the separate human-evaluation workflow, see [docs/baseline-training.md](docs/baseline-training.md). The [Google Colab notebook](notebooks/ticket_sort_baseline_training.ipynb) runs the first training experiment without local setup. Training dependencies are listed separately in `requirements-train.txt` and are not needed by the offline runtime.

See [docs/data-labeling.md](docs/data-labeling.md) for annotation rules, [docs/dataset-design.md](docs/dataset-design.md) for quality and split requirements, [docs/semantic-audit.md](docs/semantic-audit.md) for heuristic triage, and [docs/ai-assisted-screening.md](docs/ai-assisted-screening.md) for the low-touch independent AI screening workflow.
