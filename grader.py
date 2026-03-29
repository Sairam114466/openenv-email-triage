from __future__ import annotations

from typing import Dict

from .models import EmailCase, TriageState


CHECKLIST_WEIGHTS = {
    'category': 0.25,
    'priority': 0.20,
    'queue': 0.20,
    'flags': 0.15,
    'tone': 0.05,
    'reply': 0.15,
}


def _reply_score(expected_keywords: list[str], reply: str | None) -> float:
    if not reply:
        return 0.0
    reply_l = reply.lower()
    hits = sum(1 for kw in expected_keywords if kw.lower() in reply_l)
    return min(1.0, hits / max(1, len(expected_keywords)))


def _flags_score(expected_flags: list[str], chosen_flags: list[str]) -> float:
    if not expected_flags:
        return 1.0
    expected = {f.lower() for f in expected_flags}
    chosen = {f.lower() for f in chosen_flags}
    if not chosen:
        return 0.0
    hits = len(expected & chosen)
    penalties = len(chosen - expected)
    raw = max(0.0, hits / len(expected) - penalties * 0.15)
    return min(1.0, raw)


def grade_case(case: EmailCase, state: TriageState) -> Dict[str, float]:
    breakdown = {
        'category': 1.0 if state.category == case.expected_category else 0.0,
        'priority': 1.0 if state.priority == case.expected_priority else 0.0,
        'queue': 1.0 if state.queue == case.expected_queue else 0.0,
        'flags': _flags_score(case.expected_flags, state.flags),
        'tone': 1.0 if state.tone == case.expected_tone else 0.0,
        'reply': _reply_score(case.expected_reply_keywords, state.reply),
    }
    total = sum(breakdown[k] * CHECKLIST_WEIGHTS[k] for k in CHECKLIST_WEIGHTS)
    breakdown['total'] = round(total, 4)
    return breakdown
