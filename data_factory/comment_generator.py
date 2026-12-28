"""Deterministic synthetic comment generation."""
from __future__ import annotations
from .scenarios import SCENARIOS

GENERATOR_VERSION = "0.1.0"
MAX_UNIQUE_STARTER_RECORDS = sum(len(item.templates) for item in SCENARIOS)


def generate_records(count: int, seed: int = 42) -> list[dict]:
    if count < 1:
        raise ValueError("count must be at least 1")
    if count > MAX_UNIQUE_STARTER_RECORDS:
        raise ValueError(
            f"starter scenario bank contains only {MAX_UNIQUE_STARTER_RECORDS} unique templates; "
            "expand the scenario bank before requesting more records"
        )

    records: list[dict] = []
    for index in range(count):
        scenario_index = index % len(SCENARIOS)
        template_index = index // len(SCENARIOS)
        scenario = SCENARIOS[scenario_index]
        records.append({
            "id": f"syn-{seed}-{index + 1:06d}",
            "text": scenario.templates[template_index],
            "language": scenario.language,
            "team": scenario.team,
            "urgency": scenario.urgency,
            "source": "synthetic",
            "generator_version": GENERATOR_VERSION,
            "validation_status": "rule_checked",
            "scenario_id": scenario.scenario_id,
            "reviewer": None,
        })
    return records
