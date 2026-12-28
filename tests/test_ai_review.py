import pytest
from data_factory.ai_review import screen_records

def source():
    return [
        {"id":"A","text":"Invoice issue","team":"billing","urgency":"medium","validation_status":"pending_review"},
        {"id":"B","text":"App crashes","team":"technical","urgency":"high","validation_status":"pending_review"},
        {"id":"C","text":"Where is my parcel?","team":"shipping","urgency":"low","validation_status":"pending_review"},
    ]

def review(record_id, decision="confirm", team="billing", urgency="medium", confidence=0.99):
    return {"id":record_id,"decision":decision,"team":team,"urgency":urgency,"confidence":confidence,"rationale":"The primary request and stated impact support these labels."}

def test_only_high_confidence_exact_agreement_is_ai_confirmed():
    output, summary = screen_records(source(), [review("A"),review("B",team="technical",urgency="high"),review("C",team="shipping",urgency="low",confidence=0.90)])
    assert [r["validation_status"] for r in output] == ["ai_confirmed","ai_confirmed","needs_review"]
    assert summary["status_counts"] == {"ai_confirmed":2,"needs_review":1}

def test_suggested_correction_is_not_silently_applied():
    output, _ = screen_records(source(), [review("A",decision="correct",team="refund"),review("B",team="technical",urgency="high"),review("C",team="shipping",urgency="low")])
    assert output[0]["team"] == "billing"
    assert output[0]["validation_status"] == "needs_review"
    assert output[0]["ai_review"]["proposed_team"] == "refund"

def test_rejected_record_is_quarantined():
    output, _ = screen_records(source(), [review("A"),review("B",team="technical",urgency="high"),review("C",decision="reject",team="shipping",urgency="low")])
    assert output[2]["validation_status"] == "rejected"

def test_missing_review_is_a_hard_error():
    with pytest.raises(ValueError,match="incomplete"):
        screen_records(source(), [review("A"),review("B",team="technical",urgency="high")])

def test_duplicate_and_unknown_ids_are_rejected():
    with pytest.raises(ValueError,match="Duplicate"):
        screen_records(source(), [review("A"),review("A"),review("B",team="technical",urgency="high"),review("C",team="shipping",urgency="low")])
    with pytest.raises(ValueError,match="unknown"):
        screen_records(source(), [review("A"),review("B",team="technical",urgency="high"),review("C",team="shipping",urgency="low"),review("Z")])

def test_confirmation_with_different_labels_is_not_approved():
    output, _ = screen_records(source(), [review("A",team="refund"),review("B",team="technical",urgency="high"),review("C",team="shipping",urgency="low")])
    assert output[0]["validation_status"] == "needs_review"
    assert output[0]["team"] == "billing"

def test_invalid_confidence_is_rejected():
    with pytest.raises(ValueError,match="Confidence"):
        screen_records(source(), [review("A",confidence=1.2),review("B",team="technical",urgency="high"),review("C",team="shipping",urgency="low")])
