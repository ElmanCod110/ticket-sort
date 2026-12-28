import json
import pytest
from data_factory.comment_generator import generate_records
from data_factory.label_validator import validate_record
from data_factory.quality_filter import filter_records
from data_factory.dataset_builder import validate_file, write_jsonl


def test_generation_is_deterministic():
    assert generate_records(25, seed=7) == generate_records(25, seed=7)


def test_generated_records_have_valid_labels():
    records = generate_records(40)
    assert len(records) == 40
    assert all(validate_record(record) == [] for record in records)


def test_generator_rejects_counts_outside_starter_bank():
    with pytest.raises(ValueError):
        generate_records(41)


def test_quality_filter_rejects_duplicate_text():
    record = generate_records(1)[0]
    accepted, rejected = filter_records([record, record])
    assert len(accepted) == 1 and len(rejected) == 1
    assert "duplicate normalized text" in rejected[0]["errors"]


def test_low_urgency_with_urgent_marker_is_flagged():
    record = generate_records(1)[0]
    record.update(text="This is urgent, work has stopped", urgency="low")
    assert any("high-urgency" in error for error in validate_record(record))


def test_jsonl_round_trip_and_validation(tmp_path):
    records = generate_records(12)
    path = tmp_path / "nested" / "dataset.jsonl"
    write_jsonl(path, records)
    count, errors = validate_file(path)
    assert count == 12 and errors == []
    loaded = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    assert loaded == records


def test_malformed_jsonl_is_reported(tmp_path):
    path = tmp_path / "broken.jsonl"
    path.write_text('{"id":' + chr(10), encoding="utf-8")
    count, errors = validate_file(path)
    assert count == 0 and len(errors) == 1
