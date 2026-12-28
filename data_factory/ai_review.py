"""Apply conservative decisions from an independent AI review without rewriting raw data."""
from __future__ import annotations
import argparse, json
from collections import Counter
from pathlib import Path
from typing import Any

TEAMS = {"billing", "technical", "refund", "shipping", "account", "other"}
URGENCIES = {"low", "medium", "high"}
DECISIONS = {"confirm", "correct", "reject", "uncertain"}
REVIEW_KEYS = {"id", "decision", "team", "urgency", "confidence", "rationale"}

def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    with path.open(encoding="utf-8") as stream:
        for line_no, line in enumerate(stream, 1):
            if not line.strip(): continue
            try: row = json.loads(line)
            except json.JSONDecodeError as exc: raise ValueError(f"Invalid JSON at {path}:{line_no}: {exc}") from exc
            if not isinstance(row, dict): raise ValueError(f"Expected a JSON object at {path}:{line_no}")
            rows.append(row)
    return rows

def screen_records(source: list[dict[str, Any]], reviews: list[dict[str, Any]], minimum_confidence: float = 0.95):
    source_by_id = {}
    for row in source:
        record_id = row.get("id")
        if not isinstance(record_id, str) or not record_id: raise ValueError("Every source record must have a non-empty string id.")
        if record_id in source_by_id: raise ValueError(f"Duplicate source id: {record_id}")
        source_by_id[record_id] = row
    review_by_id = {}
    for review in reviews:
        if set(review) != REVIEW_KEYS: raise ValueError("Each AI decision must contain exactly: " + ", ".join(sorted(REVIEW_KEYS)))
        record_id = review["id"]
        if not isinstance(record_id, str) or not record_id: raise ValueError("Every AI decision must have a non-empty string id.")
        if record_id in review_by_id: raise ValueError(f"Duplicate review id: {record_id}")
        if record_id not in source_by_id: raise ValueError(f"AI review contains unknown id: {record_id}")
        if review["decision"] not in DECISIONS: raise ValueError(f"Invalid decision for {record_id}: {review['decision']!r}")
        if review["team"] not in TEAMS or review["urgency"] not in URGENCIES: raise ValueError(f"Invalid proposed labels for {record_id}")
        confidence = review["confidence"]
        if isinstance(confidence, bool) or not isinstance(confidence, (int, float)) or not 0 <= confidence <= 1:
            raise ValueError(f"Confidence must be a number from 0 to 1 for {record_id}")
        if not isinstance(review["rationale"], str) or not review["rationale"].strip() or len(review["rationale"]) > 500:
            raise ValueError(f"Rationale must be 1-500 characters for {record_id}")
        review_by_id[record_id] = review
    missing = set(source_by_id) - set(review_by_id)
    if missing:
        sample = ", ".join(sorted(missing)[:5])
        raise ValueError(f"AI review is incomplete: {len(missing)} source records missing (e.g. {sample})")
    output, counts = [], Counter()
    for record_id, original in source_by_id.items():
        review = review_by_id[record_id]
        confidence = float(review["confidence"])
        same_labels = review["team"] == original.get("team") and review["urgency"] == original.get("urgency")
        if review["decision"] == "reject": status = "rejected"
        elif review["decision"] == "confirm" and same_labels and confidence >= minimum_confidence: status = "ai_confirmed"
        else: status = "needs_review"
        candidate = dict(original)
        candidate["validation_status"] = status
        candidate["ai_review"] = {
            "decision": review["decision"], "proposed_team": review["team"],
            "proposed_urgency": review["urgency"], "confidence": confidence,
            "rationale": review["rationale"],
        }
        output.append(candidate); counts[status] += 1
    summary = {
        "records_processed": len(output), "minimum_confidence": minimum_confidence,
        "status_counts": dict(sorted(counts.items())),
        "policy": "Only high-confidence AI confirmations that exactly agree with both original labels are marked ai_confirmed. Suggested corrections are never silently applied.",
        "warning": "AI screening is a synthetic-data quality gate, not independent human ground truth. Keep a separately human-labeled evaluation set.",
    }
    return output, summary

def main():
    parser = argparse.ArgumentParser(description="Conservatively apply an independent AI review JSONL.")
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--decisions", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--summary", required=True, type=Path)
    parser.add_argument("--minimum-confidence", type=float, default=0.95)
    args = parser.parse_args()
    if not 0 <= args.minimum_confidence <= 1: parser.error("--minimum-confidence must be between 0 and 1")
    screened, summary = screen_records(read_jsonl(args.input), read_jsonl(args.decisions), args.minimum_confidence)
    args.output.parent.mkdir(parents=True, exist_ok=True); args.summary.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8", newline="\n") as stream:
        for row in screened: stream.write(json.dumps(row, ensure_ascii=False) + "\n")
    args.summary.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("AI screening complete: " + ", ".join(f"{k}={v}" for k, v in summary["status_counts"].items()))

if __name__ == "__main__": main()
