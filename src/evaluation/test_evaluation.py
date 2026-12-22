#!/usr/bin/env python3
"""Small unit tests for the evaluation utilities; these are not ALYA experiments."""
import unittest

from rule_baseline import baseline_output
from summarize import bootstrap_mean_ci, summarize_ratings, weighted_kappa


class EvaluationUtilityTests(unittest.TestCase):
    def test_rule_baseline_priority_then_due_date(self):
        payload = {
            "tasks": [
                {"id": "late", "title": "Later high task", "priority": "high", "dueDate": "2099-05-10", "completed": False},
                {"id": "early", "title": "Earlier high task", "priority": "high", "dueDate": "2099-05-01", "completed": False},
                {"id": "done", "title": "Completed urgent task", "priority": "high", "dueDate": "2099-04-01", "completed": True},
            ]
        }
        result = baseline_output("/api/recommend-task", payload)["recommendation"]
        self.assertEqual(result["taskId"], "early")

    def test_goal_template_has_five_ordered_stages(self):
        result = baseline_output("/api/break-goal", {"goalTitle": "Synthetic goal"})["tasks"]
        self.assertEqual(len(result), 5)
        self.assertIn("Define success", result[0]["title"])
        self.assertIn("Verify completion", result[-1]["title"])

    def test_bootstrap_is_reproducible(self):
        first = bootstrap_mean_ci([1.0, 2.0, 4.0], reps=100, seed=17)
        second = bootstrap_mean_ci([1.0, 2.0, 4.0], reps=100, seed=17)
        self.assertEqual(first, second)

    def test_quadratic_weighted_kappa_perfect_agreement(self):
        self.assertEqual(weighted_kappa([(1, 1), (3, 3), (5, 5)]), 1.0)

    def test_paired_summary_uses_matched_scenario_ratings(self):
        rows = []
        for system, offset in (("ALYA", 1), ("rule_based", 0)):
            for rater_id in ("r1", "r2"):
                rows.append({
                    "scenario_id": "case01",
                    "system": system,
                    "rater_id": rater_id,
                    "relevance": 4 + offset,
                    "decomposition_completeness": 3 + offset,
                    "context_consistency": 4,
                    "usefulness": 4,
                })
        _, paired, _ = summarize_ratings(rows, seed=7)
        relevance = next(item for item in paired if item["metric"] == "relevance")
        self.assertEqual(relevance["n_paired_scenarios"], 1)
        self.assertEqual(relevance["mean_delta_ALYA_minus_rule"], 1.0)


if __name__ == "__main__":
    unittest.main()
