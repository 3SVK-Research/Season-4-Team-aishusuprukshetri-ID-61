#!/usr/bin/env python3
"""Summarize real ALYA and rule-baseline ratings/run logs using only stdlib."""
from __future__ import annotations

import argparse
import csv
import json
import math
import random
import statistics
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

METRICS = ["relevance", "decomposition_completeness", "context_consistency", "usefulness"]
SYSTEMS = {"ALYA", "rule_based"}


def read_ratings(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        required = {"scenario_id", "system", "rater_id", *METRICS}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f"Ratings CSV must include: {', '.join(sorted(required))}")
        for line, row in enumerate(reader, start=2):
            if row["system"] not in SYSTEMS:
                raise ValueError(f"Line {line}: system must be ALYA or rule_based")
            item: dict[str, Any] = {k: row[k].strip() for k in ("scenario_id", "system", "rater_id")}
            for metric in METRICS:
                raw = row[metric].strip()
                if not raw:
                    item[metric] = None
                else:
                    try:
                        value = int(raw)
                    except ValueError as exc:
                        raise ValueError(f"Line {line}: {metric} must be an integer 1-5 or blank") from exc
                    if value < 1 or value > 5:
                        raise ValueError(f"Line {line}: {metric} outside 1-5")
                    item[metric] = value
            rows.append(item)
    if not rows:
        raise ValueError("Ratings file has a header but no observations; do not interpret an empty template as results")
    # Require two consistent independent raters for every case and condition.
    by_case_condition: dict[tuple[str, str], set[str]] = defaultdict(set)
    for row in rows:
        by_case_condition[(row["scenario_id"], row["system"])].add(row["rater_id"])
    case_ids = {row["scenario_id"] for row in rows}
    for case_id in case_ids:
        alya = by_case_condition.get((case_id, "ALYA"), set())
        baseline = by_case_condition.get((case_id, "rule_based"), set())
        if len(alya) != 2 or len(baseline) != 2 or alya != baseline:
            raise ValueError(f"Scenario {case_id} must have the same two raters for ALYA and rule_based")
    return rows


def read_runs(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        required = {"scenario_id", "system", "attempt", "latency_ms", "http_success", "schema_valid"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f"Run CSV must include: {', '.join(sorted(required))}")
        for line, row in enumerate(reader, start=2):
            if row["system"] not in SYSTEMS:
                raise ValueError(f"Line {line}: unexpected system {row['system']!r}")
            try:
                latency = float(row["latency_ms"])
                http_ok = int(row["http_success"])
                schema_ok = int(row["schema_valid"])
            except ValueError as exc:
                raise ValueError(f"Line {line}: invalid latency or binary status") from exc
            if latency < 0 or http_ok not in (0, 1) or schema_ok not in (0, 1):
                raise ValueError(f"Line {line}: invalid latency or binary status")
            rows.append({"scenario_id": row["scenario_id"], "system": row["system"], "latency_ms": latency, "http_success": http_ok, "schema_valid": schema_ok})
    if not rows:
        raise ValueError("Run log contains no observations")
    return rows


def percentile(values: list[float], p: float) -> float:
    if not values:
        return math.nan
    ordered = sorted(values)
    position = (len(ordered) - 1) * p
    low = math.floor(position)
    high = math.ceil(position)
    if low == high:
        return ordered[low]
    return ordered[low] + (ordered[high] - ordered[low]) * (position - low)


def bootstrap_mean_ci(values: list[float], *, reps: int = 5000, seed: int = 20261222) -> tuple[float, float, float]:
    if not values:
        return math.nan, math.nan, math.nan
    rng = random.Random(seed)
    n = len(values)
    means = [statistics.mean(rng.choices(values, k=n)) for _ in range(reps)]
    return statistics.mean(values), percentile(means, 0.025), percentile(means, 0.975)


def weighted_kappa(pairs: list[tuple[int, int]], max_score: int = 5) -> float | None:
    if not pairs:
        return None
    n = len(pairs)
    disagreement = sum(((a - b) / (max_score - 1)) ** 2 for a, b in pairs) / n
    marg_a = Counter(a for a, _ in pairs)
    marg_b = Counter(b for _, b in pairs)
    expected = 0.0
    for a in range(1, max_score + 1):
        for b in range(1, max_score + 1):
            expected += (marg_a[a] / n) * (marg_b[b] / n) * ((a - b) / (max_score - 1)) ** 2
    if expected == 0:
        return 1.0 if disagreement == 0 else None
    return 1.0 - disagreement / expected


def summarize_ratings(rows: list[dict[str, Any]], seed: int = 20261222) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    grouped: dict[tuple[str, str, str], list[int]] = defaultdict(list)
    raters_by_pair: dict[tuple[str, str], set[str]] = defaultdict(set)
    for row in rows:
        raters_by_pair[(row["scenario_id"], row["system"])].add(row["rater_id"])
        for metric in METRICS:
            if row[metric] is not None:
                grouped[(row["scenario_id"], row["system"], metric)].append(row[metric])
    for key, vals in grouped.items():
        if len(vals) != 2:
            raise ValueError(f"Expected exactly two rater scores for scenario/system/metric: {key}")
    # Rater-level duplicates are not valid; one row per scenario/system/rater.
    seen = set()
    for row in rows:
        key = (row["scenario_id"], row["system"], row["rater_id"])
        if key in seen:
            raise ValueError(f"Duplicate rating row: {key}")
        seen.add(key)

    per_system: list[dict[str, Any]] = []
    paired: list[dict[str, Any]] = []
    for system in sorted(SYSTEMS):
        for metric in METRICS:
            vals = [statistics.mean(v) for (sc, sy, m), v in grouped.items() if sy == system and m == metric]
            mean, lo, hi = bootstrap_mean_ci(vals, seed=seed)
            per_system.append({"system": system, "metric": metric, "n_scenarios": len(vals), "mean": mean, "sd": statistics.stdev(vals) if len(vals) > 1 else None, "bootstrap95_low": lo, "bootstrap95_high": hi})

    for metric in METRICS:
        cases = sorted({sc for sc, sy, m in grouped if m == metric and sy in SYSTEMS})
        diffs = []
        for sc in cases:
            a = grouped.get((sc, "ALYA", metric))
            b = grouped.get((sc, "rule_based", metric))
            if a and b:
                diffs.append(statistics.mean(a) - statistics.mean(b))
        mean, lo, hi = bootstrap_mean_ci(diffs, seed=seed)
        paired.append({"metric": metric, "n_paired_scenarios": len(diffs), "mean_delta_ALYA_minus_rule": mean, "bootstrap95_low": lo, "bootstrap95_high": hi})

    agreement: list[dict[str, Any]] = []
    for metric in METRICS:
        for system in sorted(SYSTEMS):
            by_case: dict[tuple[str, str], dict[str, int]] = defaultdict(dict)
            for row in rows:
                if row["system"] == system and row[metric] is not None:
                    by_case[(row["scenario_id"], system)][row["rater_id"]] = row[metric]
            pairs = []
            for ratings in by_case.values():
                if len(ratings) == 2:
                    rater_ids = sorted(ratings)
                    pairs.append((ratings[rater_ids[0]], ratings[rater_ids[1]]))
            agreement.append({"system": system, "metric": metric, "n_double_rated": len(pairs), "quadratic_weighted_kappa": weighted_kappa(pairs)})
    return per_system, paired, agreement


def summarize_runs(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    summaries = []
    for system in sorted({r["system"] for r in rows}):
        subset = [r for r in rows if r["system"] == system]
        latencies = [r["latency_ms"] for r in subset]
        summaries.append({
            "system": system,
            "n_requests": len(subset),
            "http_success_rate_percent": 100.0 * statistics.mean(r["http_success"] for r in subset),
            "valid_schema_rate_percent": 100.0 * statistics.mean(r["schema_valid"] for r in subset),
            "latency_median_ms": statistics.median(latencies),
            "latency_p25_ms": percentile(latencies, 0.25),
            "latency_p75_ms": percentile(latencies, 0.75),
        })
    return summaries


def write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        return
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ratings", required=True)
    parser.add_argument("--runs", required=True)
    parser.add_argument("--out-dir", default="results")
    parser.add_argument("--seed", type=int, default=20261222)
    args = parser.parse_args()
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    try:
        ratings = read_ratings(Path(args.ratings))
        runs = read_runs(Path(args.runs))
        rating_summary, paired_differences, agreement = summarize_ratings(ratings, args.seed)
        run_summary = summarize_runs(runs)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    write_csv(out / "rating_summary.csv", rating_summary)
    write_csv(out / "paired_differences.csv", paired_differences)
    write_csv(out / "rater_agreement.csv", agreement)
    write_csv(out / "run_summary.csv", run_summary)
    (out / "summary.json").write_text(json.dumps({"rating_summary": rating_summary, "paired_differences": paired_differences, "rater_agreement": agreement, "run_summary": run_summary, "bootstrap_replicates": 5000, "seed": args.seed}, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(f"Summaries written to {out}. These are computed only from the supplied rating and run files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
