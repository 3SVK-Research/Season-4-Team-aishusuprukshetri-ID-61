<<<<<<< HEAD
# ALYA research submission — Season 4, Team aishusuprukshetri (ID 61)

This folder is a **source-audited research draft and evaluation package**, not a completed empirical submission. The paper preserves the approved title, author order, and affiliations. It describes only features found in the pinned application source and marks the evaluation as pending.

## Package contents

- `paper.md` — complete IEEE-style research manuscript. Empirical findings are not claimed; references are tied to retrieved academic records and source records.
- `src/reproducibility/source_manifest.json` — identifies the exact upstream code snapshot audited. The entire application is not copied here.
- `src/evaluation/scenarios.csv` — 24 explicitly synthetic test fixtures: 12 recommendation and 12 goal-decomposition cases.
- `src/evaluation/run_alya.py` — local-staging API runner; captures response content, HTTP status, schema validity, and client-observed latency.
- `src/evaluation/rule_baseline.py` — transparent priority/deadline ranking and fixed five-stage decomposition baseline.
- `src/evaluation/summarize.py` — validates rater and run data and computes descriptive, paired-bootstrap, and weighted-agreement summaries.
- `src/evaluation/test_evaluation.py` — unit tests for the evaluation utilities; these do not test ALYA.
- `src/evaluation/ratings_template.csv` — empty rating schema; it contains no fabricated observations.
- `src/evaluation/README.md` — setup, execution, rating rubric, and analysis details.
- `assets/architecture.mmd`, `assets/workflow.mmd`, `assets/data_flow.mmd` — Mermaid diagrams corresponding to the manuscript’s verified architecture and proposed evaluation workflow.
- `assets/evaluation_plan.md` — preregistration-style protocol and remaining tasks.
- `QUALITY_AUDIT.md` — verified items, issues, and completion gates.

## Upstream project and audit scope

The source snapshot is [`Raghu2424/ALYA-Personal-AI`](https://github.com/Raghu2424/ALYA-Personal-AI) at commit `8eef3902a3247282bf6c5681f07cb088fd734a67` (snapshot dated 2026-12-22). The audited implementation includes React/TypeScript, Firebase Authentication, Cloud Firestore, Express, and `@google/genai`; its inspected server/API entry is configured for Vercel-style deployment. The repository has a Vercel API rewrite/build configuration and the public app URL is <https://alya-personal-ai.vercel.app>. The source and public landing page were inspected, but the original repository was not cloned or executed; build, deployed backend, authenticated flows, and runtime behavior remain unverified.

The master prompt’s proposed repository `3SVK-Research/Season-4-Team-aishusuprukshetri-ID-61` was not available at the supplied URL when checked (HTTP 404). No ALYA source archive was attached in this chat; the code inspection therefore used the public upstream repository. The package does not duplicate the full application. It preserves the audited revision and supplies new, self-contained evaluation/reproducibility code.

## Reproduce the proposed evaluation

1. Obtain the upstream application at the commit in `src/reproducibility/source_manifest.json`; install its dependencies and configure its Gemini key locally using its documented procedure. Do not commit credentials.
2. Run its lint/build checks, then start it locally. These checks were **not** run in this preparation.
3. From `src/evaluation/`, run the rule baseline:

   ```bash
   python rule_baseline.py --scenarios scenarios.csv --out baseline_responses.jsonl
   ```

4. Run the application endpoints only against a local staging instance, using synthetic fixtures:

   ```bash
   python run_alya.py --base-url http://127.0.0.1:3000 --scenarios scenarios.csv --out-dir run-1 --repetitions 3
   ```

   The runner refuses remote hosts by default. A remote staging host requires both `--allow-remote --confirm-remote`; never use real personal data in these test requests. API calls may consume provider quota or incur charges.
5. Two independent raters, blinded to the system label, score one prespecified output per scenario and condition using the rating rubric in `src/evaluation/README.md`. Save scores as `ratings.csv` with the supplied header. Keep raw outputs, run logs, ratings, and environment metadata with the resulting report.
6. Summarize only after actual ratings and run logs are collected:

   ```bash
   python summarize.py --ratings ratings.csv --runs run-1/system_runs.csv --out-dir results
   ```

No rater rows, endpoint outputs, latency values, reliability percentages, or benchmark results have been manufactured in this package. The 24 scenario fixtures and rule baseline are protocol materials, not observations.

## Current submission status

The manuscript is not ready to be represented as a completed empirical study. Before submission, the team should execute the protocol, report actual measurements and uncertainty, independently verify the build and live deployment, resolve the API authentication gap noted in the paper, check that deletion covers every relevant collection, and confirm any challenge-specific formatting rules against the official submission instructions.
=======
# 🚀 3SVK Season 4 Workspace — Team aishusuprukshetri

Welcome to the official project repository for Team aishusuprukshetri in the 3SVK National Research & Cloud Innovation Challenge Season 4.

- **Team Roster & Details**
  - **Team Name / ID:** aishusuprukshetri (ID: 61)
  - **Team Leader:** Aishwarya (Shetty Institute of Technology (SIT), Gulbarga, Karnataka)
  - **Team Member:** Raghavendra (Shetty Institute of Technology (SIT), Gulbarga, Karnataka) — [GitHub Profile](https://github.com/Raghu2424)

## 📦 Repository Structure & Submission Requirements

All project components must be committed inside this repository:

- `paper.md` — Technical Write-up / Research Paper submission
- `/src/` — Source Code, Jupyter Notebooks, and Implementation Scripts
- `/assets/` — Diagrams, Documentation, and Media Assets
>>>>>>> origin/main
