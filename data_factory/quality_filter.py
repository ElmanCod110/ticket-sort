"""Deterministic quality checks and exact-text deduplication."""
from __future__ import annotations
import re
from collections.abc import Iterable, Mapping
from .label_validator import validate_record


def normalize_text(value: str) -> str:
    return re.sub(r"\\s+", " ", value.casefold()).strip()


def filter_records(records: Iterable[Mapping[str, object]]) -> tuple[list[dict], list[dict]]:
    accepted: list[dict] = []
    rejected: list[dict] = []
    seen: set[str] = set()
    for source in records:
        record = dict(source)
        errors = validate_record(record)
        text = record.get("text")
        if isinstance(text, str):
            key = normalize_text(text)
            if key in seen:
                errors.append("duplicate normalized text")
            else:
                seen.add(key)
        if errors:
            rejected.append({"record": record, "errors": errors})
        else:
            accepted.append(record)
    return accepted, rejected
