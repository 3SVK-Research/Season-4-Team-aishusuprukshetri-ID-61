#!/usr/bin/env python3
"""Replay synthetic evaluation scenarios against a local ALYA API.

The runner refuses non-loopback hosts unless --allow-remote and
--confirm-remote are both supplied. Use synthetic fixtures only; requests may
invoke paid model APIs when pointed at a remote or credentialed service.
"""
from __future__ import annotations

import argparse
import csv
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any


def is_loopback(host: str) -> bool:
    return host.lower() in {"localhost", "127.0.0.1", "::1"}


def valid_response(endpoint: str, payload: Any) -> bool:
    if not isinstance(payload, dict):
        return False
    if endpoint.endswith("/api/recommend-task"):
        rec = payload.get("recommendation")
        return rec is None or (isinstance(rec, dict) and isinstance(rec.get("taskTitle"), str))
    if endpoint.endswith("/api/break-goal"):
        tasks = payload.get("tasks")
        return isinstance(tasks, list) and all(isinstance(t, dict) and isinstance(t.get("title"), str) for t in tasks)
    return False


def post_json(url: str, body: Any, timeout: float) -> tuple[int | None, float, Any, str | None]:
    data = json.dumps(body, ensure_ascii=False).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        method="POST",
    )
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            status = response.status
            raw = response.read()
        elapsed_ms = (time.perf_counter() - start) * 1000.0
        try:
            parsed = json.loads(raw.decode("utf-8"))
            return status, elapsed_ms, parsed, None
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            return status, elapsed_ms, None, f"invalid JSON response: {exc}"
    except urllib.error.HTTPError as exc:
        elapsed_ms = (time.perf_counter() - start) * 1000.0
        raw = exc.read()
        try:
            parsed = json.loads(raw.decode("utf-8"))
        except Exception:
            parsed = None
        return exc.code, elapsed_ms, parsed, f"HTTP {exc.code}"
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        elapsed_ms = (time.perf_counter() - start) * 1000.0
        return None, elapsed_ms, None, str(exc)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", required=True, help="e.g. http://127.0.0.1:3000")
    parser.add_argument("--scenarios", default="scenarios.csv")
    parser.add_argument("--out-dir", default="run-output")
    parser.add_argument("--repetitions", type=int, default=3)
    parser.add_argument("--timeout", type=float, default=45.0)
    parser.add_argument("--pause", type=float, default=0.5, help="seconds between requests")
    parser.add_argument("--allow-remote", action="store_true", help="permit a non-loopback host")
    parser.add_argument("--confirm-remote", action="store_true", help="confirm synthetic test calls to remote staging")
    args = parser.parse_args()

    parsed = urllib.parse.urlparse(args.base_url)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        parser.error("--base-url must be an http(s) URL with a hostname")
    if not is_loopback(parsed.hostname) and not (args.allow_remote and args.confirm_remote):
        parser.error("Remote host refused. Use local staging, or both --allow-remote and --confirm-remote with synthetic fixtures only.")
    if args.repetitions < 1 or args.repetitions > 10:
        parser.error("--repetitions must be between 1 and 10")

    scenarios_path = Path(args.scenarios)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    rows: list[dict[str, str]] = []
    with scenarios_path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        required = {"case_id", "endpoint", "payload_json", "synthetic"}
        if not required.issubset(reader.fieldnames or []):
            parser.error(f"Scenario CSV must include columns: {', '.join(sorted(required))}")
        rows = list(reader)
    if not rows:
        parser.error("Scenario file is empty")
    if any(r.get("synthetic", "").lower() != "true" for r in rows):
        parser.error("Runner accepts only rows explicitly marked synthetic=true")

    base = args.base_url.rstrip("/")
    print(f"Target: {base}; scenarios: {len(rows)}; repetitions: {args.repetitions}")
    if not is_loopback(parsed.hostname):
        print("REMOTE STAGING WARNING: only synthetic fixtures are permitted; verify authorization and cost before continuing.")

    run_path = out_dir / "system_runs.csv"
    responses_path = out_dir / "responses.jsonl"
    with run_path.open("w", encoding="utf-8", newline="") as run_file, responses_path.open("w", encoding="utf-8") as response_file:
        fields = ["scenario_id", "system", "attempt", "endpoint", "http_status", "latency_ms", "http_success", "schema_valid", "error"]
        writer = csv.DictWriter(run_file, fieldnames=fields)
        writer.writeheader()
        for attempt in range(1, args.repetitions + 1):
            for row in rows:
                try:
                    body = json.loads(row["payload_json"])
                except json.JSONDecodeError as exc:
                    parser.error(f"Invalid payload_json in {row['case_id']}: {exc}")
                endpoint = "/" + row["endpoint"].lstrip("/")
                status, elapsed, output, error = post_json(base + endpoint, body, args.timeout)
                ok = status is not None and 200 <= status < 300
                schema = ok and valid_response(endpoint, output)
                writer.writerow({
                    "scenario_id": row["case_id"],
                    "system": "ALYA",
                    "attempt": attempt,
                    "endpoint": endpoint,
                    "http_status": "" if status is None else status,
                    "latency_ms": f"{elapsed:.3f}",
                    "http_success": int(ok),
                    "schema_valid": int(schema),
                    "error": error or ("response schema invalid" if ok and not schema else ""),
                })
                response_file.write(json.dumps({
                    "scenario_id": row["case_id"],
                    "system": "ALYA",
                    "attempt": attempt,
                    "endpoint": endpoint,
                    "response": output,
                }, ensure_ascii=False) + "\n")
                print(f"{row['case_id']} attempt={attempt}: status={status} latency_ms={elapsed:.1f} schema_valid={schema}")
                if args.pause > 0:
                    time.sleep(args.pause)
    print(f"Wrote {run_path} and {responses_path}. These files contain observations only when generated by an actual run.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
