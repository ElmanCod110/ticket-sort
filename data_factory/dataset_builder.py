"""CLI for generating and validating Ticket Sort JSONL datasets."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from .comment_generator import generate_records
from .quality_filter import filter_records, normalize_text
from .label_validator import validate_record


def write_jsonl(path: Path, records: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\\n") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\\n")


def validate_file(path: Path) -> tuple[int, list[str]]:
    valid_count, errors, seen = 0, [], set()
    with path.open(encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            if not line.strip():
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError as exc:
                errors.append(f"line {line_number}: invalid JSON ({exc.msg})")
                continue
            if not isinstance(record, dict):
                errors.append(f"line {line_number}: record must be a JSON object")
                continue
            record_errors = validate_record(record)
            text = record.get("text")
            if isinstance(text, str):
                key = normalize_text(text)
                if key in seen:
                    record_errors.append("duplicate normalized text")
                seen.add(key)
            if record_errors:
                errors.extend(f"line {line_number}: {message}" for message in record_errors)
            else:
                valid_count += 1
    return valid_count, errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--count", type=int, default=120)
    parser.add_argument("--output", type=Path, default=Path("data/generated/starter.jsonl"))
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--validate", type=Path, help="validate an existing JSONL file")
    args = parser.parse_args()
    if args.validate:
        count, errors = validate_file(args.validate)
        print(f"Valid records: {count}")
        for error in errors:
            print(f"ERROR: {error}")
        print(f"Validation errors: {len(errors)}")
        return 1 if errors else 0
    accepted, rejected = filter_records(generate_records(args.count, args.seed))
    write_jsonl(args.output, accepted)
    print(f"Wrote {len(accepted)} records to {args.output}")
    print(f"Rejected records: {len(rejected)}")
    return 0 if not rejected else 1


if __name__ == "__main__":
    raise SystemExit(main())
