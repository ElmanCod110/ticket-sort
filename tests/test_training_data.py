import json

import pytest

from training.data import grouped_train_validation_split, load_human_evaluation, prepare_ai_confirmed


TEAMS = ("billing", "technical", "refund", "shipping", "account", "other")
URGENCIES = ("low", "medium", "high")


def test_prepare_exports_only_confirmed_exact_matches(tmp_path):
    source, reviews = [], []
    for index in range(30):
        team = TEAMS[index % len(TEAMS)]
        urgency = URGENCIES[index % len(URGENCIES)]
        record_id = f"R-{index}"
        source.append({
            "id": record_id, "text": f"Message {index}", "language": "en",
            "team": team, "urgency": urgency, "source": "synthetic",
            "scenario_id": f"scenario-{index}", "validation_status": "pending_review",
        })
        reviews.append({
            "id": record_id, "decision": "confirm", "team": team, "urgency": urgency,
            "confidence": 0.99, "rationale": "Both labels match the stated request.",
        })
    reviews[0]["decision"] = "uncertain"
    source_path, review_path = tmp_path / "source.jsonl", tmp_path / "review.jsonl"
    source_path.write_text("".join(json.dumps(row) + "\n" for row in source), encoding="utf-8")
    review_path.write_text("".join(json.dumps(row) + "\n" for row in reviews), encoding="utf-8")
    output, manifest = tmp_path / "train.jsonl", tmp_path / "manifest.json"
    result = prepare_ai_confirmed(source_path, review_path, output, manifest)
    rows = [json.loads(line) for line in output.read_text(encoding="utf-8").splitlines()]
    assert len(rows) == 29
    assert all(row["validation_status"] == "ai_confirmed" for row in rows)
    assert result["records"] == 29
    assert result["dataset_kind"] == "ai_screened_synthetic_bootstrap"


def test_group_split_never_leaks_scenario_ids():
    records = []
    for index in range(120):
        records.append({
            "id": str(index), "scenario_id": f"group-{index}",
            "team": TEAMS[index % len(TEAMS)], "urgency": URGENCIES[index % len(URGENCIES)],
        })
    train, validation = grouped_train_validation_split(records, seed=17)
    assert {row["scenario_id"] for row in train}.isdisjoint(
        {row["scenario_id"] for row in validation}
    )
    assert len(train) + len(validation) == len(records)


def test_human_eval_rejects_ai_screened_synthetic_rows(tmp_path):
    path = tmp_path / "eval.jsonl"
    path.write_text(json.dumps({
        "id": "synthetic-1", "text": "hello", "language": "en",
        "team": "other", "urgency": "low", "source": "synthetic",
        "validation_status": "ai_confirmed",
    }) + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="source='real'"):
        load_human_evaluation(path)


def test_human_eval_accepts_only_human_reviewed_real_rows(tmp_path):
    path = tmp_path / "eval.jsonl"
    path.write_text(json.dumps({
        "id": "real-1", "text": "hello", "language": "en",
        "team": "other", "urgency": "low", "source": "real",
        "validation_status": "human_reviewed",
    }) + "\n", encoding="utf-8")
    assert len(load_human_evaluation(path)) == 1
