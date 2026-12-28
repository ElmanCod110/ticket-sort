"""Conservative heuristic audit for candidate labels; never auto-corrects records."""
from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any

# Broad multilingual review signals, not a complete semantic lexicon.
TEAM_TERMS = {
    "billing": ("پرداخت", "فاکتور", "تراکنش", "مبلغ", "شارژ", "اشتراک", "invoice", "payment", "charged", "billing", "فاتورة", "دفع", "مبلغ"),
    "technical": ("خطا", "ارور", "کرش", "هنگ", "باز نمی", "کار نمی", "باگ", "error", "crash", "bug", "broken", "down", "timeout", "خطأ", "تعطل", "لا يعمل", "خربان", "يفشل"),
    "refund": ("بازگشت وجه", "برگشت پول", "عودت", "استرداد", "refund", "money back", "استرجاع", "إرجاع المبلغ"),
    "shipping": ("ارسال", "مرسوله", "تحویل", "رهگیری", "بسته", "پست", "delivery", "shipment", "tracking", "parcel", "شحن", "توصيل", "طرد"),
    "account": ("رمز", "پسورد", "ورود", "حساب", "پروفایل", "ایمیل", "login", "password", "account", "profile", "كلمة المرور", "تسجيل الدخول"),
}

# Avoid treating a bare temporal word (e.g. "الان") as urgency. Include
# impact/deadline patterns that the first pilot showed were being missed.
HIGH_TERMS = (
    "فوری", "اورژانسی", "هرچه سریع", "در اسرع وقت", "بلافاصله",
    "urgent", "asap", "immediately", "emergency", "critical",
    "right now", "work has stopped", "all users", "everyone is locked out",
    "everything is down", "business is down", "losing sales", "we are losing",
    "no one can", "nobody can", "can't access", "cannot access",
    "deadline is today", "finance deadline", "before end of day",
    "doors open in", "starts in", "tomorrow morning", "service will be shut off",
    "account shuts off", "unauthorized access", "hacked", "stolen",
    "data leak", "data loss", "halt the", "stop the background job",
    "عاجل", "فورا", "على الفور", "كل العملاء", "قاعدين نخسر",
    "كل شيء متوقف", "العمل متوقف", "قبل نهاية اليوم", "بكرة الصبح",
    "غدا صباحا", "بعد نصف ساعة", "اختراق", "تم اختراق", "إيقاف الخدمة",
    "همه کاربران", "همه کاربرا", "کارمون خوابیده", "در حال از دست دادن",
    "از دسترس خارج", "دسترسی ندارند", "داره از بین میره", "داده‌ها پاک",
    "اطلاعات حذف", "مهلت امروز", "ددلاین امروز", "تا چند ساعت دیگه",
    "تا فردا", "افتتاحیه فردا", "جلسه ... دیگه",
)

NEGATED_URGENCY = (
    re.compile(r"\bnot\s+(?:(?:at\s+all\s+)?(?:urgent|critical|an emergency)|(?:urgent|critical)\s+at\s+all)\b", re.I),
    re.compile(r"\bnon[- ]urgent\b", re.I),
    re.compile(r"فوری\s+نیست|اصلاً\s+فوری\s+نیست"),
    re.compile(r"غير\s+عاجل|ليس\s+عاجلاً|مو\s+مستعجل"),
)

ARABIC_SCRIPT = re.compile(r"[\u0600-\u06ff]")
LATIN_SCRIPT = re.compile(r"[A-Za-z]")
EMAIL = re.compile(r"\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b")
URL = re.compile(r"\b(?:https?://|www\.)\S+", re.I)
PHONE = re.compile(r"(?<!\w)(?:\+?\d[\d\s().-]{7,}\d)(?!\w)")


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.casefold()).strip()


def _contains_term(value: str, term: str) -> bool:
    """Match a whole word/phrase so short signals cannot fire inside other words."""
    normalized_term = _normalize(term).replace("\\u200c", " ")
    pattern = rf"(?<!\\w){re.escape(normalized_term)}(?!\\w)"
    return re.search(pattern, value) is not None


def _team_hits(text: str) -> set[str]:
    value = _normalize(text).replace("\\u200c", " ")
    return {
        team
        for team, terms in TEAM_TERMS.items()
        if any(_contains_term(value, term) for term in terms)
    }


def _has_high_signal(value: str) -> bool:
    matched = any(term.casefold() in value for term in HIGH_TERMS)
    if not matched:
        return False
    # A negated phrase such as "not urgent at all" must not count as a
    # positive urgency signal. Independent impact phrases still count.
    if any(pattern.search(value) for pattern in NEGATED_URGENCY):
        non_urgency_impact = (
            "all users", "everything is down", "business is down", "losing sales",
            "no one can", "nobody can", "unauthorized access", "hacked", "stolen",
            "data leak", "data loss", "work has stopped", "کل مشتریان",
            "كل العملاء", "قاعدين نخسر", "اختراق", "همه کاربران", "کارمون خوابیده",
            "از دسترس خارج", "اطلاعات حذف",
        )
        return any(term in value for term in non_urgency_impact)
    return True


def audit_records(records: list[dict[str, Any]], similarity_threshold: float = 0.88) -> dict[str, Any]:
    """Return review flags and aggregate counts without changing labels or source records."""
    flagged: dict[str, list[dict[str, str]]] = {}

    def flag(record: dict[str, Any], code: str, detail: str, severity: str = "review") -> None:
        flagged.setdefault(str(record.get("id", "unknown")), []).append(
            {"code": code, "severity": severity, "detail": detail}
        )

    for record in records:
        text = record.get("text")
        if not isinstance(text, str) or not text.strip():
            flag(record, "empty_text", "Text is empty or not a string.", "error")
            continue
        value = _normalize(text)
        hits = _team_hits(text)
        assigned = record.get("team")
        if len(hits) > 1:
            flag(record, "multiple_team_topics", f"Keyword signals appear for: {', '.join(sorted(hits))}. Check the primary requested outcome.")
        elif len(hits) == 1 and assigned != next(iter(hits)):
            detected = next(iter(hits))
            if assigned == "other" or assigned in TEAM_TERMS:
                flag(record, "team_signal_mismatch", f"Text contains {detected} indicators but is labeled {assigned!r}; review the main request.")

        high_signal = _has_high_signal(value)
        urgency = record.get("urgency")
        if urgency == "low" and high_signal:
            flag(record, "low_with_high_urgency_signal", "Low urgency conflicts with a configured urgency/critical-impact phrase.")
        elif urgency == "high" and not high_signal:
            flag(record, "high_without_explicit_signal", "No configured explicit urgency or critical-impact pattern found; verify stated impact. Absence of a phrase does not prove low urgency.")

        has_arabic_script = bool(ARABIC_SCRIPT.search(text))
        has_latin_script = bool(LATIN_SCRIPT.search(text))
        language = record.get("language")
        if language == "en" and has_arabic_script:
            flag(record, "language_script_mismatch", "English label contains Arabic-script characters.")
        elif language in {"fa", "ar"} and not has_arabic_script:
            flag(record, "language_script_mismatch", f"{language} label contains no Arabic-script characters.")
        elif language == "mixed" and not (has_arabic_script and has_latin_script):
            flag(record, "mixed_language_unconfirmed", "Mixed label does not contain both Arabic-script and Latin-script text.")

        if EMAIL.search(text) or URL.search(text) or PHONE.search(text):
            flag(record, "possible_personal_data", "Possible email, URL, or phone-like string; inspect and redact if personal data.")

        if len(text.strip()) < 8:
            flag(record, "very_short_text", "Very short text may lack enough context for reliable labels.")
        elif len(text) > 600:
            flag(record, "unusually_long_text", "Unusually long candidate; check whether it contains multiple messages or unrelated content.")

    # Conservative pairwise near-duplicate scan. This is a review signal, not proof of duplication.
    normalized = [_normalize(str(r.get("text", ""))) for r in records]
    for i, left in enumerate(normalized):
        if len(left) < 24:
            continue
        for j in range(i + 1, len(normalized)):
            right = normalized[j]
            if len(right) < 24:
                continue
            if abs(len(left) - len(right)) / max(len(left), len(right)) > 0.12:
                continue
            similarity = SequenceMatcher(None, left, right, autojunk=False).ratio()
            if similarity >= similarity_threshold:
                flag(records[i], "possible_near_duplicate", f"Similar to {records[j].get('id')}: similarity {similarity:.2f}.")
                flag(records[j], "possible_near_duplicate", f"Similar to {records[i].get('id')}: similarity {similarity:.2f}.")

    counts = Counter(item["code"] for issues in flagged.values() for item in issues)
    return {
        "records_audited": len(records),
        "records_flagged": len(flagged),
        "records_without_flags": len(records) - len(flagged),
        "flag_counts": dict(sorted(counts.items())),
        "flagged_records": [
            {"id": record_id, "flags": issues} for record_id, issues in sorted(flagged.items())
        ],
        "disclaimer": "Heuristic review signals only. This audit does not establish semantic correctness, change labels, or approve records for training. Human review is required.",
    }


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    with path.open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, start=1):
            if not line.strip():
                continue
            try:
                value = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON on line {line_number}: {exc}") from exc
            if not isinstance(value, dict):
                raise ValueError(f"Line {line_number} must contain a JSON object.")
            records.append(value)
    return records


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a conservative semantic-review report for JSONL candidates.")
    parser.add_argument("--input", required=True, type=Path, help="Input JSONL file")
    parser.add_argument("--report", required=True, type=Path, help="Output JSON audit report")
    parser.add_argument("--review-queue", required=True, type=Path, help="Output JSONL containing flagged original records plus audit flags")
    args = parser.parse_args()

    records = read_jsonl(args.input)
    report = audit_records(records)
    by_id = {item["id"]: item["flags"] for item in report["flagged_records"]}
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.review_queue.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with args.review_queue.open("w", encoding="utf-8", newline="\n") as stream:
        for record in records:
            if str(record.get("id", "unknown")) in by_id:
                candidate = dict(record)
                candidate["audit_flags"] = by_id[str(record.get("id", "unknown"))]
                stream.write(json.dumps(candidate, ensure_ascii=False) + "\n")
    print(f"Audited {len(records)} records; {report['records_flagged']} require review.")
    print(f"Report: {args.report}")
    print(f"Review queue: {args.review_queue}")


if __name__ == "__main__":
    main()
