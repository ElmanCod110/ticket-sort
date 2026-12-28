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


def codes(report):
    return {
        flag["code"]
        for item in report["flagged_records"]
        for flag in item["flags"]
    }


def test_clear_team_keyword_mismatch_is_flagged():
    report = audit_records([record(team="shipping")])
    assert "team_signal_mismatch" in codes(report)


def test_high_urgency_without_phrase_is_review_signal_not_relabel():
    item = record(urgency="high")
    report = audit_records([item])
    assert "high_without_explicit_signal" in codes(report)
    assert item["urgency"] == "high"


def test_critical_deadline_and_business_impact_are_recognized():
    report = audit_records([
        record(
            text="Our finance deadline is today and the account shuts off in two hours.",
            urgency="high",
        )
    ])
    assert "high_without_explicit_signal" not in codes(report)


def test_outage_and_all_users_blocked_are_recognized():
    report = audit_records([
        record(
            text="Everything is down and no one can access the service.",
            urgency="high",
        )
    ])
    assert "high_without_explicit_signal" not in codes(report)


def test_negated_urgent_phrase_does_not_flag_low_urgency():
    report = audit_records([
        record(
            text="Not urgent at all, just noticed a minor tooltip alignment issue.",
            urgency="low",
        )
    ])
    assert "low_with_high_urgency_signal" not in codes(report)


def test_bare_now_does_not_flag_low_urgency():
    report = audit_records([
        record(
            text="الان حداقل مبلغ سبد خرید برای ارسال رایگان چقدر است؟",
            language="fa",
            team="shipping",
            urgency="low",
        )
    ])
    assert "low_with_high_urgency_signal" not in codes(report)


def test_possible_personal_data_is_flagged_without_echoing_value():
    report = audit_records([record(text="Contact me at person@example.com about my invoice.")])
    assert "possible_personal_data" in codes(report)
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
    assert "mixed_language_unconfirmed" in codes(report)


def test_persian_hamahanegi_does_not_match_hang_signal_inside_word():
    report = audit_records([
        record(
            text="برای دعوت از مدیر به عنوان مهمان در پادکست با چه بخشی هماهنگ کنیم؟",
            language="fa",
            team="other",
            urgency="low",
        )
    ])
    assert report["records_flagged"] == 0


def test_standalone_persian_hang_signal_still_matches():
    report = audit_records([
        record(
            text="اپلیکیشن هنگام باز کردن صفحه هنگ می‌کند.",
            language="fa",
            team="technical",
            urgency="medium",
        )
    ])
    assert report["records_flagged"] == 0


def test_english_down_signal_does_not_match_download():
    report = audit_records([
        record(
            text="Where can I download the monthly statement?",
            language="en",
            team="billing",
            urgency="low",
        )
    ])
    assert report["records_flagged"] == 0
