"""Structural and conservative heuristic checks for dataset records."""
from __future__ import annotations
from collections.abc import Mapping

TEAMS = {"billing", "technical", "refund", "shipping", "account", "other"}
URGENCIES = {"low", "medium", "high"}
LANGUAGES = {"fa", "en", "ar", "mixed"}
SOURCES = {"synthetic", "real"}
STATUSES = {"pending_review", "rule_checked", "human_reviewed", "rejected"}
URGENT_MARKERS = ("فوری", "همه کاربرا", "کارمون خوابیده", "ضرر", "الان", "asap", "urgent", "everyone", "work has stopped", "عاجل", "متوقف")


def validate_record(record: Mapping[str, object]) -> list[str]:
    errors: list[str] = []
    required = ("id", "text", "language", "team", "urgency", "source", "generator_version", "validation_status", "scenario_id")
    for key in required:
        if key not in record:
            errors.append(f"missing required field: {key}")
    for key in ("id", "text"):
        if not isinstance(record.get(key), str) or not str(record.get(key, "")).strip():
            errors.append(f"{key} must be a non-empty string")
    for key, allowed in (("language", LANGUAGES), ("team", TEAMS), ("urgency", URGENCIES), ("source", SOURCES), ("validation_status", STATUSES)):
        if key in record and record[key] not in allowed:
            errors.append(f"invalid {key}: {record[key]!r}")
    for key in ("generator_version", "scenario_id"):
        if key in record and (not isinstance(record[key], str) or not record[key].strip()):
            errors.append(f"{key} must be a non-empty string")
    text = record.get("text")
    if isinstance(text, str) and text.strip():
        normalized = text.casefold()
        if record.get("urgency") == "low" and any(marker in normalized for marker in URGENT_MARKERS):
            errors.append("low urgency conflicts with an explicit high-urgency marker")
        if record.get("source") == "real" and record.get("validation_status") in {"pending_review", "rule_checked"}:
            errors.append("real records require human review before being marked usable")
    return errors
