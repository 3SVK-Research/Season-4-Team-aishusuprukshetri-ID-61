#!/usr/bin/env python3
"""Generate outputs from the preregistered deterministic comparison baseline."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any

PRIORITY = {"high": 3, "medium": 2, "low": 1}


def recommend(payload: dict[str, Any]) -> dict[str, Any] | None:
    tasks = [t for t in payload.get("tasks", []) if isinstance(t, dict) and not t.get("completed", False)]
    if not tasks:
        return None
    ranked = sorted(
        enumerate(tasks),
        key=lambda pair: (
            -PRIORITY.get(str(pair[1].get("priority", "medium")).lower(), 2),
            str(pair[1].get("dueDate") or "9999-12-31"),
            pair[0],
        ),
    )
    task = ranked[0][1]
    return {
        "taskId": task.get("id", ""),
        "taskTitle": task.get("title", ""),
        "reason": "Selected by the fixed baseline: highest priority, then earliest available due date.",
        "suggestedApproach": "Start with the next concrete action already recorded for this task.",
        "urgencyLabel": "High Impact" if str(task.get("priority", "")).lower() == "high" else "Due Soon" if task.get("dueDate") else "Foundation Step",
    }


def decompose(payload: dict[str, Any]) -> list[dict[str, str]]:
    goal = str(payload.get("goalTitle") or "the stated goal").strip()
    description = str(payload.get("goalDescription") or "").strip()
    deadline = str(payload.get("deadline") or "").strip()
    detail = f"Use the supplied goal description as the completion criterion: {description[:180]}" if description else "Write down observable completion criteria before starting."
    return [
        {"title": f"Define success for {goal}", "description": detail, "priority": "high", "dueDate": "Step 1"},
        {"title": f"Prepare resources for {goal}", "description": "List required resources, constraints, and dependencies.", "priority": "high", "dueDate": "Step 2"},
        {"title": f"Complete the main work for {goal}", "description": "Carry out the central actions in manageable increments.", "priority": "high", "dueDate": "Step 3"},
        {"title": f"Review progress toward {goal}", "description": "Compare completed work with the stated success criteria and refine gaps.", "priority": "medium", "dueDate": "Step 4"},
        {"title": f"Verify completion of {goal}", "description": "Check all required criteria and record any remaining work.", "priority": "medium", "dueDate": deadline or "Step 5"},
    ]


def baseline_output(endpoint: str, payload: dict[str, Any]) -> dict[str, Any]:
    if endpoint.endswith("/api/recommend-task"):
        return {"recommendation": recommend(payload)}
    if endpoint.endswith("/api/break-goal"):
        return {"tasks": decompose(payload)}
    raise ValueError(f"No baseline specified for endpoint: {endpoint}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenarios", default="scenarios.csv")
    parser.add_argument("--out", default="baseline_responses.jsonl")
    args = parser.parse_args()
    source = Path(args.scenarios)
    out = Path(args.out)
    count = 0
    with source.open(encoding="utf-8", newline="") as f, out.open("w", encoding="utf-8") as target:
        reader = csv.DictReader(f)
        required = {"case_id", "endpoint", "payload_json", "synthetic"}
        if not required.issubset(reader.fieldnames or []):
            parser.error(f"Scenario CSV must include columns: {', '.join(sorted(required))}")
        for row in reader:
            if row.get("synthetic", "").lower() != "true":
                parser.error(f"Refusing non-synthetic row: {row.get('case_id')}")
            try:
                payload = json.loads(row["payload_json"])
                response = baseline_output(row["endpoint"], payload)
            except (json.JSONDecodeError, ValueError) as exc:
                parser.error(f"Invalid scenario {row.get('case_id')}: {exc}")
            target.write(json.dumps({"scenario_id": row["case_id"], "system": "rule_based", "response": response}, ensure_ascii=False) + "\n")
            count += 1
    print(f"Generated {count} synthetic baseline outputs in {out}. These are protocol artifacts, not measured results.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
