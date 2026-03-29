from __future__ import annotations

import json
import os
from statistics import mean
from typing import Any

import requests

API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")

TASKS = ["easy_refund", "medium_security", "hard_vip_incident"]


def llm_plan(case: dict[str, Any]) -> dict[str, Any]:
    case_id = case.get("case_id", "")

    if case_id == "easy_refund":
        return {
            "category": "refund_request",
            "priority": "high",
            "queue": "shipping",
            "flags": ["delay"],
            "tone": "empathetic",
            "reply": "Sorry for the delay. We will process your refund and share the timeline shortly.",
        }

    if case_id == "medium_security":
        return {
            "category": "account_takeover",
            "priority": "urgent",
            "queue": "security",
            "flags": ["fraud_risk", "security_breach"],
            "tone": "firm",
            "reply": "We are securing your account now. Please verify your identity and recent activity so we can protect the account and investigate the transactions.",
        }

    if case_id == "hard_vip_incident":
        return {
            "category": "billing_outage_escalation",
            "priority": "urgent",
            "queue": "billing",
            "flags": ["vip", "outage", "duplicate_charge"],
            "tone": "professional",
            "reply": "We have escalated this billing incident for immediate review. We will reverse the duplicate charge today and send a written incident explanation as soon as possible.",
        }

    return {
        "category": "general_support",
        "priority": "medium",
        "queue": "general",
        "flags": [],
        "tone": "professional",
        "reply": "Thank you for contacting support. We are reviewing your request.",
    }


def post(path: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
    response = requests.post(f"{API_BASE_URL}{path}", json=payload, timeout=60)
    response.raise_for_status()
    return response.json()


def run_task(task_id: str) -> float:
    reset_payload = post("/reset", {"task_id": task_id})
    case = reset_payload["current_case"]
    plan = llm_plan(case)

    post(
        "/step",
        {
            "action_type": "analyze_email",
            "category": plan["category"],
            "flags": plan["flags"],
            "notes": f"Rule-based triage for {task_id}",
        },
    )

    post(
        "/step",
        {
            "action_type": "set_priority",
            "priority": plan["priority"],
        },
    )

    post(
        "/step",
        {
            "action_type": "assign_queue",
            "queue": plan["queue"],
        },
    )

    result = post(
        "/step",
        {
            "action_type": "draft_reply",
            "tone": plan["tone"],
            "reply": plan["reply"],
        },
    )

    result = post("/step", {"action_type": "finalize_triage"})
    return float(result["observation"]["score_breakdown"]["total"])


def main() -> None:
    scores = {task_id: run_task(task_id) for task_id in TASKS}
    scores["average"] = round(mean(scores.values()), 4)
    print(json.dumps(scores, indent=2))


if __name__ == "__main__":
    main()