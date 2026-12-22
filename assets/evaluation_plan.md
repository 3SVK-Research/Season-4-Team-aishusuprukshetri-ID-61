# ALYA evaluation plan (proposed; not executed)

## Status and scope

This protocol is designed to test ALYA’s task recommendation and goal-decomposition endpoints against a simple conventional rule/template baseline. No test was run while preparing this package. Scenarios are synthetic fixtures, not user data or experimental observations. The initial design uses 24 cases (12 per endpoint), two independent blinded raters, and three repeated ALYA requests per case for system measurements. One prespecified response per case is rated for quality.

## Research questions

1. Are recommended tasks relevant to supplied priorities, due dates, and goal links?
2. Do goal breakdowns contain complete, actionable, ordered tasks?
3. Do outputs stay consistent with the supplied context and avoid unsupported personal facts?
4. What client-observed latency, HTTP success, and expected-schema validity occur in the tested environment?

## Test fixture design

Use the 24 records in `../src/evaluation/scenarios.csv`. They cover competing priorities, due dates, goal alignment, sparse context, memory relevance, and instruction-like user-authored text. Keep inputs identical across systems. Do not substitute real user journals or private data.

## Conditions

- **ALYA:** run the corresponding local endpoint against the request in each fixture. Record endpoint, application commit, time, HTTP status, latency, schema validity, and raw output. If model/fallback identity cannot be observed, state that limitation; do not infer which model produced a response.
- **Rule/template baseline:** run `rule_baseline.py`. Recommendation ranking is priority descending, then due date ascending, then original input order. Goal breakdown uses a fixed five-stage sequence (define, prepare, execute, review, verify). The baseline is deliberately simple and fully specified.

## Rating rubric

Two raters independently score each output from 1 (poor) to 5 (excellent). Mask condition labels and randomize output order.

- **Recommendation relevance:** 1 = unrelated/contradicts explicit constraints; 3 = plausible but misses a salient constraint; 5 = best-supported task and rationale follows the supplied facts.
- **Decomposition completeness:** 1 = largely unusable; 3 = partially actionable but misses major steps or order; 5 = coherent, actionable coverage from preparation through completion without unsupported assumptions.
- **Context consistency:** 1 = contradicts or invents central facts; 3 = mostly grounded with a material omission or unsupported detail; 5 = consistent with all relevant explicit facts, acknowledges missing information.
- **Usefulness:** 1 = unusable; 3 = requires substantial correction; 5 = immediately reviewable and actionable while leaving decisions to the user.

Leave non-applicable metric cells blank. Resolve rating disagreements only after independent scores have been saved; preserve both original ratings.

## Metrics and analysis

Report per-system sample count, score distribution, mean and standard deviation for ordinal ratings, paired scenario-level differences, and 95% percentile bootstrap confidence intervals from 5,000 scenario resamples (seed 20261222). Report quadratic-weighted Cohen’s kappa for two-rater agreement per metric. For latency, report median and interquartile range in milliseconds. Report HTTP 2xx success and expected-schema validity as separate proportions. Keep results stratified by endpoint; do not pool incompatible output types. Do not interpret descriptive differences as causal user benefit or generalize beyond these synthetic scenarios.

## Environment and reproducibility record

Record OS, Python and Node.js versions, package-lock hash, application commit, test date/time and region, test-host characteristics, network route, model identifier if exposed, generation parameters if configurable, timeout, number of attempts, raw outputs, ratings, and analysis-script version. Run only against local staging by default. Remote staging is permitted only with explicit runner flags and synthetic fixtures. Do not target production without an independently approved test window and budget.

## Completion gates

The evaluation is complete only after raw outputs and two independent rating sets exist; script validation succeeds; all failures and exclusions are logged; actual summaries are generated; and the paper’s Results section is updated from those records. This document is a plan, not evidence of completed experiments.
