from data_factory.semantic_audit import audit_records


def record(**overrides):
    value = {
        "id": "TS-1",
        "text": "My invoice shows an incorrect payment amount.",
        "language": "en",
        "team": "billing",
        "urgency": "medium",
    }
    value.update(overrides)
    return value


def test_clear_team_keyword_mismatch_is_flagged():
    report = audit_records([record(team="shipping")])
    codes = {item["code"] for item in report["flagged_records"][0]["flags"]}
    assert "team_signal_mismatch" in codes


def test_high_urgency_without_phrase_is_review_signal_not_relabel():
    item = record(urgency="high")
    report = audit_records([item])
    codes = {flag["code"] for flag in report["flagged_records"][0]["flags"]}
    assert "high_without_explicit_signal" in codes
    assert item["urgency"] == "high"


def test_possible_personal_data_is_flagged_without_echoing_value():
    report = audit_records([record(text="Contact me at person@example.com about my invoice.")])
    codes = {flag["code"] for flag in report["flagged_records"][0]["flags"]}
    assert "possible_personal_data" in codes
    assert "person@example.com" not in str(report)


def test_matching_record_can_have_no_flags():
    report = audit_records([record()])
    assert report["records_flagged"] == 0
    assert report["records_without_flags"] == 1


def test_near_duplicate_pair_is_flagged_on_both_records():
    first = record(id="A", text="Please refund the payment for my annual subscription today.")
    second = record(id="B", text="Please refund the payment for my annual subscription today!")
    report = audit_records([first, second])
    assert report["flag_counts"]["possible_near_duplicate"] == 2


def test_mixed_language_requires_both_scripts():
    report = audit_records([record(language="mixed", text="This is only English text.")])
    codes = {flag["code"] for flag in report["flagged_records"][0]["flags"]}
    assert "mixed_language_unconfirmed" in codes
