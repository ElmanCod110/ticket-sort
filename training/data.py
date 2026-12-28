"""Prepare AI-screened candidates and create scenario-grouped splits.

AI-confirmed synthetic records are allowed for baseline experimentation only.
They are never accepted by the independent evaluation loader.
"""
from __future__ import annotations

import hashlib
import json
import random
from collections import Counter
from pathlib import Path
from typing import Any

from data_factory.ai_review import read_jsonl, screen_records

TEAM_LABELS = ("billing", "technical", "refund", "shipping", "account", "other")
URGENCY_LABELS = ("low", "medium", "high")
LANGUAGES = ("fa", "en", "ar", "mixed")


def write_jsonl(path: Path, records: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")


def prepare_ai_confirmed(
    source_path: Path,
    decisions_path: Path,
    output_path: Path,
    manifest_path: Path,
    minimum_confidence: float = 0.95,
) -> dict[str, Any]:
    """Screen the raw pilot and export only exact, high-confidence confirmations."""
    source = read_jsonl(source_path)
    decisions = read_jsonl(decisions_path)
    screened, screening_summary = screen_records(source, decisions, minimum_confidence)
    accepted = []
    for row in screened:
        if row.get("validation_status") != "ai_confirmed":
            continue
        if row.get("source") != "synthetic":
            raise ValueError("This bootstrap pipeline accepts synthetic candidates only.")
        if row.get("language") not in LANGUAGES:
            raise ValueError(f"Unsupported language in {row.get('id')}: {row.get('language')!r}")
        if row.get("team") not in TEAM_LABELS or row.get("urgency") not in URGENCY_LABELS:
            raise ValueError(f"Invalid labels in {row.get('id')}")
        if not isinstance(row.get("scenario_id"), str) or not row["scenario_id"].strip():
            raise ValueError(f"Missing scenario_id in {row.get('id')}")
        if not isinstance(row.get("text"), str) or not row["text"].strip():
            raise ValueError(f"Missing text in {row.get('id')}")
        accepted.append({
            "id": row["id"],
            "text": row["text"],
            "language": row["language"],
            "team": row["team"],
            "urgency": row["urgency"],
            "scenario_id": row["scenario_id"],
            "source": row["source"],
            "validation_status": row["validation_status"],
        })
    if not accepted:
        raise ValueError("No ai_confirmed records are eligible for training.")
    write_jsonl(output_path, accepted)
    manifest = {
        "dataset_kind": "ai_screened_synthetic_bootstrap",
        "records": len(accepted),
        "minimum_ai_confidence": minimum_confidence,
        "source_sha256": hashlib.sha256(source_path.read_bytes()).hexdigest(),
        "review_sha256": hashlib.sha256(decisions_path.read_bytes()).hexdigest(),
        "status_counts": screening_summary["status_counts"],
        "team_counts": dict(sorted(Counter(row["team"] for row in accepted).items())),
        "urgency_counts": dict(sorted(Counter(row["urgency"] for row in accepted).items())),
        "language_counts": dict(sorted(Counter(row["language"] for row in accepted).items())),
        "scenario_groups": len({row["scenario_id"] for row in accepted}),
        "warning": "Synthetic AI-screened bootstrap data only. Do not report its validation metrics as real-world model quality. Final evaluation requires a separate source=real, validation_status=human_reviewed dataset.",
    }
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


def grouped_train_validation_split(
    records: list[dict[str, Any]], validation_fraction: float = 0.15, seed: int = 42
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Split by scenario_id; retry deterministic shuffles until all labels occur in both."""
    if not 0.05 <= validation_fraction <= 0.4:
        raise ValueError("validation_fraction must be between 0.05 and 0.4")
    groups: dict[str, list[dict[str, Any]]] = {}
    for row in records:
        group = row.get("scenario_id")
        if not isinstance(group, str) or not group:
            raise ValueError(f"Record {row.get('id')} has no scenario_id for leakage-safe splitting.")
        groups.setdefault(group, []).append(row)
    if len(groups) < 3:
        raise ValueError("At least three distinct scenario groups are required.")
    target = max(1, round(len(records) * validation_fraction))
    all_teams, all_urgencies = set(TEAM_LABELS), set(URGENCY_LABELS)
    group_items = list(groups.items())
    for attempt in range(100):
        shuffled = group_items[:]
        random.Random(seed + attempt).shuffle(shuffled)
        validation_groups: set[str] = set()
        validation_count = 0
        for group_id, rows in shuffled:
            if validation_count >= target:
                break
            validation_groups.add(group_id)
            validation_count += len(rows)
        train = [row for group_id, rows in group_items if group_id not in validation_groups for row in rows]
        validation = [row for group_id, rows in group_items if group_id in validation_groups for row in rows]
        if not train or not validation:
            continue
        if {row["team"] for row in train} == all_teams and {row["team"] for row in validation} == all_teams:
            if {row["urgency"] for row in train} == all_urgencies and {row["urgency"] for row in validation} == all_urgencies:
                return train, validation
    raise ValueError(
        "Could not create a scenario-disjoint validation split containing every team and urgency label. "
        "Add more diverse approved records or adjust the validation fraction."
    )


def load_human_evaluation(path: Path) -> list[dict[str, Any]]:
    """Load only independently human-reviewed real records for final evaluation."""
    rows = read_jsonl(path)
    if not rows:
        raise ValueError("The human evaluation dataset is empty.")
    for row in rows:
        if row.get("source") != "real" or row.get("validation_status") != "human_reviewed":
            raise ValueError(
                "Final evaluation accepts only source='real' and validation_status='human_reviewed' records."
            )
        if row.get("language") not in LANGUAGES:
            raise ValueError(f"Unsupported language in {row.get('id')}")
        if row.get("team") not in TEAM_LABELS or row.get("urgency") not in URGENCY_LABELS:
            raise ValueError(f"Invalid labels in {row.get('id')}")
        if not isinstance(row.get("text"), str) or not row["text"].strip():
            raise ValueError(f"Missing text in {row.get('id')}")
    return rows
