"""CLI for creating the AI-confirmed synthetic bootstrap dataset."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from training.data import grouped_train_validation_split, prepare_ai_confirmed
from data_factory.ai_review import read_jsonl


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True, help="Original candidate JSONL")
    parser.add_argument("--decisions", type=Path, required=True, help="Independent AI review JSONL")
    parser.add_argument("--output", type=Path, required=True, help="Prepared bootstrap JSONL")
    parser.add_argument("--manifest", type=Path, required=True, help="Preparation manifest JSON")
    parser.add_argument("--minimum-confidence", type=float, default=0.95)
    parser.add_argument("--validation-fraction", type=float, default=0.15)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    if not 0 <= args.minimum_confidence <= 1:
        parser.error("--minimum-confidence must be between 0 and 1")
    manifest = prepare_ai_confirmed(
        args.source, args.decisions, args.output, args.manifest, args.minimum_confidence
    )
    records = read_jsonl(args.output)
    train_rows, validation_rows = grouped_train_validation_split(
        records, validation_fraction=args.validation_fraction, seed=args.seed
    )
    manifest["synthetic_validation_split"] = {
        "strategy": "scenario_id_grouped",
        "seed": args.seed,
        "validation_fraction_target": args.validation_fraction,
        "training_records": len(train_rows),
        "validation_records": len(validation_rows),
        "scenario_overlap": len(
            {row["scenario_id"] for row in train_rows}
            & {row["scenario_id"] for row in validation_rows}
        ),
    }
    args.manifest.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        f"Prepared {manifest['records']} ai_confirmed records; "
        f"scenario-disjoint split: {len(train_rows)} train / {len(validation_rows)} validation."
    )
    print(f"Manifest: {args.manifest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
