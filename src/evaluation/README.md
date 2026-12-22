# ALYA evaluation harness

All fixtures are synthetic. Nothing in this directory is a measured ALYA result. The initial pilot uses 24 cases (12 recommendation and 12 decomposition), two independent blinded raters, and three ALYA endpoint runs per scenario for latency/reliability. The intended quality rating is based on the first run per scenario and condition.

## Files

- `scenarios.csv`: scenario definitions, JSON payloads, expected constraints, and explicit `synthetic=true` provenance.
- `run_alya.py`: standard-library HTTP runner for `/api/recommend-task` and `/api/break-goal`.
- `rule_baseline.py`: deterministic priority/deadline task selection and a fixed five-stage goal-decomposition template.
- `ratings_template.csv`: empty rating schema. Each scenario/condition must have one row per rater. Blank values mark metrics that do not apply.
- `summarize.py`: input validation, per-condition rating summaries, paired scenario bootstrap intervals, quadratic-weighted Cohen's kappa, HTTP success/schema validity, and latency summaries.

## Run locally

Use the upstream ALYA code at the pinned commit in `../reproducibility/source_manifest.json`. Configure a Gemini key only in your local environment according to that repository’s own instructions; never place it in this evaluation package. Start the application locally and then, from this directory:

```bash
python -m unittest -v test_evaluation.py
python rule_baseline.py --scenarios scenarios.csv --out baseline_responses.jsonl
python run_alya.py --base-url http://127.0.0.1:3000 --scenarios scenarios.csv --out-dir run-1 --repetitions 3
```

The runner permits loopback hosts by default and refuses remote hosts. An explicitly authorized remote staging run requires both `--allow-remote --confirm-remote`; use synthetic fixtures only and account for model-provider costs. Do not point this script at production as an unapproved load test. The API does not currently evidence server-side Firebase-token verification, so the harness is deliberately limited to non-sensitive synthetic data until that issue is fixed.

Make one rating row for each `(scenario_id, system, rater_id)` in `ratings.csv`. Conditions must be `ALYA` or `rule_based`; scores must be integers 1–5, with non-applicable fields blank. Preserve the raw independent ratings; do not replace them with consensus ratings. Raters should see anonymized, randomized outputs and use the rubric in `../../assets/evaluation_plan.md`.

Summarize only after collecting actual rows:

```bash
python summarize.py --ratings ratings.csv --runs run-1/system_runs.csv --out-dir results
```

`rating_summary.csv` reports condition-level means, standard deviations, sample counts, and percentile bootstrap intervals. `paired_differences.csv` reports matched-scenario deltas (`ALYA` minus `rule_based`) with percentile bootstrap intervals. `rater_agreement.csv` reports quadratic-weighted Cohen’s kappa. `run_summary.csv` reports HTTP success, schema-valid response rates, and median/IQR latency. Bootstrap uncertainty is resampled over matched scenario-level differences (5,000 draws; default seed 20261222). A bootstrap interval is descriptive and does not make the scenario set representative of users or establish causal benefit.

## Output and exclusions

Keep `responses.jsonl`, `system_runs.csv`, `baseline_responses.jsonl`, `ratings.csv`, generated result files, application revision, and environment details together. Record every timeout, invalid response, excluded case, and change to the protocol. Do not delete failed attempts from the denominator. If a fixture fails to test its stated constraint, document and correct it before rerunning all compared systems. No summary should be placed in the paper until its input files are populated by actual evaluation runs.
