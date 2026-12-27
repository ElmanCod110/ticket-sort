"""Deterministic synthetic comment generation."""
from __future__ import annotations
import random
from .scenarios import SCENARIOS

GENERATOR_VERSION = "0.1.0"


def generate_records(count: int, seed: int = 42) -> list[dict]:
    if count < 1:
        raise ValueError("count must be at least 1")
    rng = random.Random(seed)
    records: list[dict] = []
    for index in range(count):
        scenario = SCENARIOS[index % len(SCENARIOS)]
        records.append({
            "id": f"syn-{seed}-{index + 1:06d}",
            "text": rng.choice(scenario.templates),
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
