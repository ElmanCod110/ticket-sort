"""CLI for creating the AI-confirmed synthetic bootstrap dataset."""
from __future__ import annotations

import argparse
from pathlib import Path

from training.data import prepare_ai_confirmed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True, help="Original candidate JSONL")
    parser.add_argument("--decisions", type=Path, required=True, help="Independent AI review JSONL")
    parser.add_argument("--output", type=Path, required=True, help="Prepared bootstrap JSONL")
    parser.add_argument("--manifest", type=Path, required=True, help="Preparation manifest JSON")
    parser.add_argument("--minimum-confidence", type=float, default=0.95)
    args = parser.parse_args()
    if not 0 <= args.minimum_confidence <= 1:
        parser.error("--minimum-confidence must be between 0 and 1")
    manifest = prepare_ai_confirmed(
        args.source, args.decisions, args.output, args.manifest, args.minimum_confidence
    )
    print(
        f"Prepared {manifest['records']} ai_confirmed records "
        f"from {manifest['status_counts'].get('ai_confirmed', 0)} confirmations."
    )
    print(f"Manifest: {args.manifest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
