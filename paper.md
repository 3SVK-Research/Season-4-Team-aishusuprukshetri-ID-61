# ALYA: A Context-Aware Personal AI Agent Framework for Intelligent Goal Management and Adaptive Task Planning

**3SVK National Research & Cloud Innovation Challenge – Season 4**  
**Organization:** 3SVK Research Organization  
**Team:** aishusuprukshetri · **Team ID:** 61

**Aishwarya**¹ (Team Leader)  
**Raghavendra Kshetri**¹ (Research and Project Development Team Member)  
**Supriya Kshetri**² (Research Team Member; corresponding author: [supriyakshetri25@gmail.com](mailto:supriyakshetri25@gmail.com))

¹ Shetty Institute of Technology, Gulbarga, Karnataka, India  
² Visvesvaraya Technological University, Gulbarga, Karnataka, India

**Research status:** Source-code audit completed against the public repository snapshot identified in Section 5. Empirical evaluation has **not** been executed; measured outcomes are pending. This manuscript is therefore a complete research draft, not yet a submission-ready empirical paper.

## Abstract

Personal productivity systems commonly separate persistent personal context from task execution, while conversational AI can produce plans without demonstrating that suggestions remain grounded in a user’s goals, tasks, and preferences. This paper examines ALYA, a cloud-backed personal assistant, as an implemented software framework for linking those information types to goal decomposition, task planning, recommendations, journal analysis, and conversational assistance. A source-level audit of the public ALYA repository found a React/TypeScript client, Firebase Authentication, Cloud Firestore, an Express API, and Google’s Gemini SDK. The client reads user-scoped records and sends selected context to server endpoints; the backend generates structured plans and recommendations and has deterministic fallbacks for several AI operations. The implementation is a context-enriched generative workflow rather than a demonstrated adaptive-learning algorithm: it does not expose model-selection telemetry, a learned user-preference model, or an experimentally validated replanning loop. We specify a reproducible evaluation protocol comparing ALYA’s recommendation and goal-decomposition endpoints with a transparent rule/template baseline using 24 synthetic scenarios, two independent raters, task relevance, decomposition completeness, context consistency, usefulness, response validity, and latency. No benchmark, user-study, or reliability measurements were available at audit time, so no comparative performance result is claimed. The paper’s contribution is an evidence-bounded implementation description and an executable evaluation harness; security hardening and empirical testing remain prerequisites for a defensible submission.

**Keywords—** Context-aware AI, personal AI agent, goal management, adaptive task planning, generative AI, personalized recommendations, cloud computing, human–AI interaction.

## 1. Introduction

People pursuing new goals can struggle to determine what actions to take [citation_3ayaph]. Prior personal-agent research treats goal representation, task sequencing, user context, and adaptation as connected design concerns rather than interchangeable features. MobiGoal, for example, models personal goals as alternative task sequences and investigates adaptive scheduling in a mobile-agent framework [citation_3f54uh]. A separate context-aware task-sequencing study describes task/context operations, dynamic priority, and adaptation of task-matching rules [citation_3f54tq]. These systems establish relevant architectural precedents; they do not, by themselves, establish that a generative assistant improves goal attainment.

Recent human–AI planning systems make the contextual issue explicit. JumpStarter, a 2024 arXiv preprint, studies task-structured context curation and reports higher plan ratings than a ChatGPT comparison in a within-subject study, alongside simulation results; its abstract does not provide the numeric effect sizes needed for direct quantitative comparison [citation_3f54tz]. A CHI 2024 extended abstract describes a proactive goal chatbot using user profiles and contextual signals, and reports encouraging early pilot reactions [citation_310rno]. A subsequent conversational-UI study deployed a context-aware chatbot with 14 participants for two to four weeks and reports high initial action adoption and goal progress, while noting that user needs changed over time [citation_3ayaph]. The studies use different systems, populations, and evaluation designs; their findings motivate context-sensitive evaluation but cannot be transferred to ALYA.

This paper examines what the current ALYA code actually implements and specifies how its planning claims could be tested. The approved research question is: **How can a context-aware personal AI agent use personal goals, tasks, journal information, and conversational context to generate relevant recommendations and adaptive task plans compared with conventional rule-based task-management approaches?** The paper treats “context-aware” narrowly as conditioning selected AI requests on persisted user-context records. It does not use the term to imply sensor-derived real-time awareness, proactive intervention, online learning, or autonomous task execution.

The contributions are: (1) a version-pinned source audit of ALYA’s implemented components and request paths; (2) a distinction between actual behavior, the repository’s descriptive claims, and proposed functionality; and (3) a reproducible, preregisterable pilot protocol and evaluation code. These are engineering and evaluation contributions, not a new planning algorithm or evidence of user benefit.

## 2. Problem Statement and Research Questions

A personal assistant that produces plans from persistent information must solve at least three linked problems: represent goals and tasks in a form the user can manage; select relevant context for each AI request; and return outputs that are actionable, grounded, and reviewable. Platys describes personal-agent context elicitation and acquisition, including sensor acquisition through middleware [citation_3f54tr]. A separate planning study describes task/context operations, dynamic task priority, and adaptation of matching rules [citation_3f54tq]. ALYA stores memories and goals in Firestore subcollections under the current user UID [citation_3f57pq]. Its client also listens to user-scoped task and journal collections [citation_3f57pr], and to the user-scoped conversation collection [citation_3f57ps]. In chat, the client sends message history and selected memories, goals, tasks, and journal entries in the request payload [citation_3f581l].

The implementation does not establish that its recommendations are better than rules, that generated subtasks are complete, or that persisted context improves output quality. The evaluation therefore asks:

- **RQ1:** Do ALYA recommendations select tasks that independent raters judge relevant to the supplied priorities, deadlines, and goals, compared with a deterministic priority-and-deadline rule?
- **RQ2:** Do ALYA-generated goal breakdowns cover actionable, ordered steps more completely than a fixed five-stage template?
- **RQ3:** Do outputs remain consistent with the supplied context, including sparse, conflicting, or deliberately instruction-like synthetic inputs?
- **RQ4:** What end-to-end latency, response validity, and HTTP success are observed under a documented test environment?

The first three questions concern output quality; RQ4 concerns system behavior. None is answered empirically in this manuscript because the proposed tests have not been run.

## 3. Related Work and Literature Review

### 3.1 Context and personal agents

Context-aware personal-agent frameworks distinguish context elicitation and acquisition from the reasoning components that use context. Platys describes a reusable agent-oriented framework and middleware for end-user context elicitation and sensor context acquisition [citation_3f54tr]. ALYA’s client listens to UID-scoped memory and goal collections [citation_3f57pq], and separately listens to task and journal collections [citation_3f57pr]. The chat view packages those selected records with the current message and history before calling the API [citation_3f581l]. This implementation supports persistent user-managed context, but does not evidence ambient sensing or automatic detection of real-world context.

### 3.2 Goal management and task planning

MobiGoal connects personal goal models with alternative task sequences, user preferences, and adaptive scheduling; its abstract reports an Android implementation and an empirical study, without exposing the study’s numerical results in the available record [citation_3f54uh]. Botchkaryov’s context-aware task-sequence planner defines task/context operations and dynamic priority based on static priority and contextual relevance [citation_3f54tq]. That paper also describes adapting task-matching rules with a contextual multi-armed-bandit procedure [citation_3f54tq]. ALYA’s recommendation prompt asks the model to consider urgency, priority, and goal alignment [citation_3f57vw]. Its deterministic fallback sorts the supplied task list by priority and then due date [citation_3f57vp] [citation_3f57vw]; this is not the learned contextual-bandit mechanism described in the prior work.

### 3.3 Generative planning and human–AI interaction

LLM-based personal planning research highlights context selection and feedback as important design problems. JumpStarter proposes task-structured context curation, while its reported user and simulation comparisons are specific to that system and should not be treated as evidence for ALYA [citation_3f54tz]. The CHI 2024 extended abstract reports an early pilot of a proactive assistant that draws on a user profile and phone-derived context [citation_310rno]. A 2025 conversational-UI study used a 14-participant, two-to-four-week technology probe and observed that needs changed over time, underscoring the need for longitudinal rather than one-shot evaluation [citation_3ayaph]. These systems include contextual approaches that are not present in the audited ALYA source, such as real-time phone context and proactive recommendations.

Human–AI interaction guidelines provide an evaluation frame beyond response quality. The 18 guidelines proposed by Amershi et al. were evaluated by 49 design practitioners against 20 AI-infused products [citation_2ojlvo]. For ALYA, the relevant research questions concern whether suggestions are legible, correctable, and appropriately bounded. In the goal interface, generated candidates can be selected, and their titles and descriptions can be edited before saving [citation_3f57wk] [citation_3f57wl] [citation_3f57wm]. The task-planning view likewise exposes candidate editing and a separate confirmation action [citation_3f57y9] [citation_3f57yb].

### 3.4 Comparison of relevant approaches

**Table 1. Selected work and its relevance to ALYA**

| Work | Method or system described | Reported evidence in the available abstract | Relevance and boundary |
|---|---|---|---|
| Platys (2014) | Framework for context-aware personal agents; middleware supports context elicitation and acquisition [citation_3f54tr] | Framework description | Architectural precedent; not an evaluation of ALYA. |
| MobiGoal (2016) | Runtime goal model and agent framework for alternative task sequences and adaptive scheduling [citation_3f54uh] | Android implementation and empirical study; quantitative details unavailable in abstract | Goal-management precedent; differs from ALYA’s LLM-mediated generation. |
| Context-aware task sequencing (2022) | Context vector, dynamic priority, and contextual-bandit adaptation [citation_3f54tq] | Proposed module and prototype algorithm | Shows that “adaptive” can mean learned rule adaptation; ALYA’s source does not implement that mechanism. |
| JumpStarter (2024, preprint) | Task-structured context elicitation, selection, and reuse [citation_3f54tz] | User study and simulation comparison; effect sizes not available in abstract | Supports context-curation motivation; preliminary publication status and system-specific results limit transfer. |
| Proactive goal chatbot (2024) | LLM chatbot conditioned on profile and phone-derived context [citation_310rno] | Early pilot reported in a CHI extended abstract | Closely related application; sensors and proactive prompting are not evidenced in ALYA. |
| Goal chatbot probe (2025) | Context-aware conversational goal support [citation_3ayaph] | 14 participants over 2–4 weeks; initial adoption and progress described qualitatively | Motivates longitudinal testing; not a comparator for ALYA. |
| Human–AI guidelines (2019) | 18 design guidelines evaluated by practitioners across AI products [citation_2ojlvo] | 49 practitioners and 20 products | Informs transparency, user control, and error-recovery measures. |

The search was a narrative evidence scan of Semantic Scholar, OpenAlex, and PubMed through 22 December 2026, using queries on context-aware personal agents, goal decomposition, task planning, LLM planning, and human–AI interaction. It was not a systematic review. The paper-level findings above are based on indexed abstracts; full texts were not retrieved in this workflow. The cited preprint is labelled as such, and no benchmark result from another system is used as an ALYA result.

## 4. Proposed Methodology

### 4.1 Implementation-audit method

The public landing page was reachable, but that does not verify authenticated flows or live API operation [citation_3f55ex]. The source audit used GitHub commit `8eef3902a3247282bf6c5681f07cb088fd734a67` [citation_3f58c2]. It examined the package manifest, server/API implementation, Firestore rules, and client authentication, data, API, and type files. The code was read but not cloned, built, linted, deployed, or executed in this audit.

### 4.2 Implemented context and planning workflow

The authentication context observes Firebase authentication state and synchronizes a profile for the current user [citation_3f57pd]. The data context listens to memory and goal subcollections under `/users/{uid}` [citation_3f57pq], and to task and journal subcollections under the same UID [citation_3f57pr]. It also listens to the user-scoped conversations collection [citation_3f57ps]. The chat view calls `chatWithAlya` with message history and current memories, goals, tasks, journal excerpts, and the display name [citation_3f581l]. The API wrapper sends these fields as a JSON `context` object to `/api/chat` [citation_3f57q9]. The server reads `message`, `history`, and `context` from the request body [citation_3f57tm] and formats supplied memory, task, and journal fields [citation_3f57tn] [citation_3f57tp] [citation_3f57tq]. It later calls `generateContentWithFallback` with the system instruction and conversation contents [citation_3f57tx].

The goal view calls the goal-breakdown client function with the title, description, deadline, and user memories [citation_3f57w8]. The Express route `/api/break-goal` accepts those fields [citation_3f57ul]. Its candidates can be selected and edited [citation_3f57wk] [citation_3f57wl]; the confirmation handler writes selected tasks with a parent-goal link [citation_3f57w9] [citation_3f57wm]. The task view passes an objective, optional goal/deadline, memories, and existing tasks to the plan client [citation_3f57xp]. The Express route `/api/create-plan` receives the corresponding fields [citation_3f57vr]. Candidate plan entries can be edited and selected [citation_3f57y9] [citation_3f57ya], then saved through a distinct confirmation handler [citation_3f57yb]. The recommendation prompt names urgency, priority, and goal alignment as selection criteria [citation_3f57vw]; the handler parses and returns a recommendation [citation_3f57vy].

The journal view sends an entry to the analysis client function and persists the returned analysis [citation_3f57x3]; the corresponding server route is `/api/analyze-journal` [citation_3f57uz]. The insights client passes goals, tasks, memories, and journal entries [citation_3f57qe] to `/api/ai-insights` [citation_3f57ve]. Goal decomposition has a domain-specific task-template fallback [citation_3f57uf] [citation_3f57up]. The source also contains fallback plan text with preset time blocks [citation_3f57ut]. Journal analysis and dashboard insights each return fallback content after a caught generation error [citation_3f57v4] [citation_3f57vk]. Chat contains context-based fallback branches [citation_3f57ty]. A successful response therefore does not, by itself, prove that Gemini generated it.

### 4.3 Evaluation protocol (proposed; not run)

The pilot uses **24 synthetic scenarios**: 12 task-recommendation cases and 12 goal-decomposition cases, balanced across rich versus sparse context, deadline pressure, goal alignment, competing priorities, and instruction-like user text. The test scenarios contain no actual user records. Each scenario is submitted to ALYA’s corresponding endpoint and to a rule/template baseline. ALYA calls are repeated three times per case for latency and response-validity summaries; the first recorded output from each case is used for quality ratings. Two independent raters, blinded to condition after output anonymization, score each output. This is a proposed protocol, not a claim that these cases or raters have already been run.

The task-recommendation baseline selects the incomplete task with highest priority (`high > medium > low`), then earliest available due date, then input order as a stable tie-break. The decomposition baseline returns a fixed five-stage checklist—define the goal and success criteria; prepare resources; execute core work; review and refine; verify completion—with no personalization. Both rules and their parameters are published in `src/evaluation/rule_baseline.py`.

Raters score task relevance, goal-decomposition completeness, context consistency, and usefulness on a 1–5 ordinal scale where higher is better. A metric not applicable to a case is left blank. Context consistency is judged against explicit facts in the synthetic fixture, not inferred user traits. The protocol reports per-condition means, medians where applicable, exact rating distributions, paired scenario-level differences with bootstrap 95% confidence intervals, and quadratic-weighted inter-rater agreement. Latency is client-observed end-to-end milliseconds; response validity is assessed against the endpoint’s expected JSON shape; HTTP success means only a 2xx response. A delivered fallback response counts as endpoint success but must be labelled as fallback if that is observable in staging logs. The current response schema does not expose successful model/fallback identity, limiting model-specific attribution.

For metric $m$, let $s_{i,c,r,m}$ be rater $r$’s score for scenario $i$ and condition $c$. The scenario-level condition score is

$$\bar{s}_{i,c,m}=\frac{1}{R_{i,c,m}}\sum_{r=1}^{R_{i,c,m}}s_{i,c,r,m}.$$

The paired contrast is $\Delta_{i,m}=\bar{s}_{i,\mathrm{ALYA},m}-\bar{s}_{i,\mathrm{baseline},m}$. Confidence intervals are obtained by resampling matched scenarios with replacement (5,000 bootstrap draws; seed 20261222). Endpoint success rate is $100\times n_{2xx}/n_{requests}$; valid-response rate is reported separately. These formulas define the protocol only; no values are available to substitute into them.

**Table 2. Evaluation objectives, measures, and current status**

| Objective | Measure | Unit / range | Evidence status |
|---|---|---|---|
| Recommendation relevance | Two-rater ordinal score on chosen-task fit | 1–5 | Not measured; 12 proposed cases. |
| Decomposition quality | Two-rater ordinal score on coverage, actionability, ordering, and feasibility | 1–5 | Not measured; 12 proposed cases. |
| Context grounding | Two-rater consistency score against fixture facts | 1–5 | Not measured; 24 proposed cases. |
| Usefulness | Two-rater user-independent usefulness rating | 1–5 | Not measured; 24 proposed cases. |
| Reliability | 2xx rate and valid-JSON/schema rate | % of attempts | Not measured; three runs per ALYA case proposed. |
| Latency | Client-observed endpoint round-trip time | ms; median and IQR | Not measured; three runs per ALYA case proposed. |

## 5. System Architecture

### 5.1 Verified architecture

The package manifest declares React, Firebase, Express, and `@google/genai`, and its build script bundles `server.ts` into `api/index.js` [citation_3f57n1]. The server’s export and environment branch include a Vercel-specific path [citation_3f58c7] [citation_3f57w0]. The repository metadata names `https://alya-personal-ai.vercel.app` as its homepage [citation_3f55j4], and that public landing page was reachable [citation_3f55ex]. The Gemini client reads `GEMINI_API_KEY` from server process configuration [citation_3f57tg]. The repository README describes Cloud Run and Secret Manager [citation_3f55j4], but the audited source/configuration does not establish an active Cloud Run deployment or a Secret Manager integration.

The Firestore rules compare the authenticated UID with the `{userId}` path parameter for reads and writes [citation_3f57pi]. The chat handler reads `context` from the JSON request body [citation_3f57tm]. The recommendation route reads the request’s task and goal arrays [citation_3f57vv] [citation_3f57vw]. No Firebase ID-token verification appears in the inspected AI route handlers; this is a source-audit limitation requiring an explicit server-side authorization test before sensitive context is sent through the API.

**Figure 1. Source-audited ALYA architecture.** The client retrieves user-scoped Firestore records and sends selected context to the API; the dashed security note marks an unresolved backend-authentication boundary.

```mermaid
flowchart LR
  U[User] --> UI[React and TypeScript client]
  UI --> AUTH[Firebase Authentication<br/>Google sign-in]
  UI <-->|scoped CRUD and listeners| DB[(Cloud Firestore<br/>/users/{uid}/...)]
  AUTH --> UI
  UI -->|JSON context and request| API[Express API<br/>Vercel function entry]
  API -->|prompt and content request| GEM[Gemini via @google/genai]
  GEM --> API
  API -->|JSON plan / recommendation / analysis| UI
  UI -->|persist selected records| DB
  NOTE[Audit limitation:<br/>API token verification not evidenced] -.-> API
```

The diagrams are source files under `assets/` and are also embedded here for readability. Their arrows describe the inspected application paths, not a deployed-cloud topology or a security guarantee.

### 5.2 Endpoint and data-flow inventory

**Table 3. Implemented API routes in the audited source**

| Route | Implemented request/output role |
|---|---|
| `GET /api/health` | Returns JSON with service status and a Boolean indicating whether the Gemini key is configured [citation_3f57tl]. |
| `POST /api/chat` | Reads message, history, and context from the posted body [citation_3f57tm]; formats memory, task, and journal fields [citation_3f57tn] [citation_3f57tp] [citation_3f57tq]. |
| `POST /api/break-goal` | Accepts goal title, description, deadline, and memories [citation_3f57ul]; its prompt requests sequential structured tasks [citation_3f57uo]. |
| `POST /api/plan-tasks` | Accepts task, goal, and memory arrays for day/week planning [citation_3f57uq]. |
| `POST /api/analyze-journal` | Accepts journal text, mood, and tags and requests structured reflection analysis [citation_3f57uz] [citation_3f57v1]. |
| `POST /api/ai-insights` | Accepts goals, tasks, memories, and journal entries and requests four insight categories [citation_3f57ve] [citation_3f57vh]. |
| `POST /api/create-plan` | Accepts an objective, optional goal/deadline, memories, and existing tasks [citation_3f57vr]; it requests 4–7 structured tasks [citation_3f57vu]. |
| `POST /api/recommend-task` | Reads task and goal arrays and prompts for one task based on urgency, priority, and goal alignment [citation_3f57vv] [citation_3f57vw]; it parses and returns a proposed recommendation [citation_3f57vy]. |

The paths in Table 3 are transcribed from the Express route declarations in the audited source; the table separates those declared paths from the descriptive labels used in project documentation.

**Figure 2. Implemented interaction workflow.**

```mermaid
flowchart TD
  A[Sign in with Google] --> B[Read user-scoped Firestore records]
  B --> C[Choose operation: chat, break goal, plan, recommend, journal, insights]
  C --> D[Client builds JSON request with selected context]
  D --> E[Express endpoint validates and bounds selected fields]
  E --> F[Gemini generation attempt]
  F --> G{Valid non-empty output?}
  G -->|yes| H[Return generated response]
  G -->|error or parse failure| I[Endpoint-specific deterministic fallback]
  I --> J[Return fallback response]
  H --> K[User reviews, edits, selects, or saves where supported]
  J --> K
  K --> L[Client persists approved changes to Firestore]
```

**Figure 3. Data flow for a context-bearing request.** The client reads user-scoped Firestore records [citation_3f57pq] and posts message/history/context fields to `/api/chat` [citation_3f57q9] [citation_3f581l].

```mermaid
sequenceDiagram
  actor User
  participant UI as React client
  participant Auth as Firebase Authentication
  participant DB as Cloud Firestore
  participant API as Express API
  participant AI as Gemini service
  User->>UI: Sign in and request assistance
  UI->>Auth: Google sign-in / observe auth state
  Auth-->>UI: Authenticated user UID
  UI->>DB: Read records under users/{uid}
  DB-->>UI: Goals, tasks, memories, journal and conversation records
  UI->>API: POST message/history/context JSON
  Note over API: Route handlers accept request-body context; server ID-token verification is not evidenced
  API->>AI: Generation request with formatted context
  AI-->>API: Generated response or generation error
  API-->>UI: JSON/text response or endpoint fallback
  UI-->>User: Present output for review
  User->>UI: Confirm selected task changes
  UI->>DB: Persist approved changes under user UID
```

## 6. Implementation Details

### 6.1 Client, identity, and persistence

The package manifest declares React, TypeScript, Vite, Express, Firebase, and `@google/genai`; its build script bundles `server.ts` into `api/index.js` [citation_3f57n1]. The authentication context imports Google sign-in and authentication-state functions [citation_3f57pa], observes login state [citation_3f57pd], and synchronizes user profiles [citation_3f57pc]. The data context subscribes to user-scoped memory and goal collections [citation_3f57pq], task and journal collections [citation_3f57pr], and conversation history [citation_3f57ps]. The data-context interface lists memory mutation operations [citation_3f57pm], and the implementation defines add/edit/delete methods for memories [citation_3f57pt]. Goal methods include add, edit, progress update, and delete [citation_3f57pn] [citation_3f57pu]. Task methods include add, batch add, edit, completion toggle, and delete [citation_3f57pn] [citation_3f57px]. Journal methods include add, edit, delete, and analysis persistence [citation_3f57po] [citation_3f57pz].

Goal records include title, description, progress, deadline, and status; task records include priority, completion status, due date, and optional parent-goal linkage [citation_3f57q6] [citation_3f57q7]. The goal view supports progress edits and invokes breakdown using the selected goal and memories [citation_3f57w7] [citation_3f57w8]. Candidate task titles/descriptions are editable [citation_3f57wk] [citation_3f57wl], and selected tasks are batch-saved with a parent-goal link after confirmation [citation_3f57w9] [citation_3f57wm]. The task view implements task creation/editing [citation_3f57xn], and presents plan candidates for selection and editing before a separate save action [citation_3f57y9] [citation_3f57ya] [citation_3f57yb]. Its interface describes the recommendation as guidance rather than automatic task completion [citation_3f57yd].

### 6.2 AI request handling

The server initializes the Gemini SDK from `GEMINI_API_KEY` [citation_3f57tg] and iterates through a configured model list before making a final retry of the primary model [citation_3f57th] [citation_3f57tk]. The Express app sets a 5 MB JSON request-body limit [citation_3f57tl]. Chat and goal-breakdown handlers also truncate selected text and context arrays [citation_3f57tm] [citation_3f57ul]. The goal-breakdown prompt asks for a structured JSON task array [citation_3f57uo], and the handler parses returned text as JSON [citation_3f57up]. On this route’s failure path, the code calls the domain-specific `generateFallbackTasks` helper [citation_3f57ul] [citation_3f57up] [citation_3f57uf]. The plan-creation prompt specifies a task-array schema [citation_3f57vu]. Its error handler calls `generateFallbackPlanTasks` and returns the resulting candidates [citation_3f57vr] [citation_3f57vv]. The existence of a fallback strategy does not demonstrate that every configured model identifier is currently available, or establish an uptime percentage.

The memory, goal, task, and journal structures form persistent user context, but the audited source does not show a learned preference model, embeddings-based memory retrieval, task completion feedback used to update a model, calendar integration, or background/proactive planning. The app supplies context to the model at request time and permits human review; “adaptive” in this study is therefore a research label for context-conditioned outputs, not an observed online adaptation mechanism.

### 6.3 Implemented versus proposed capabilities

**Table 4. Boundary between current source behavior and future work**

| Capability | Status in audited source |
|---|---|
| Google sign-in | The client imports Google sign-in and observes Firebase authentication state [citation_3f57pa] [citation_3f57pd]. |
| UID-scoped database access | Firestore rules compare the authenticated UID with the user path [citation_3f57pi]; the data context sets `uid` from the current signed-in user before subscribing to collections [citation_3f57pp] [citation_3f57pq]. |
| Persistent productivity records | Typed goal and task structures are declared in the application [citation_3f57q7]; listeners cover memories, goals, tasks, journals, and conversations [citation_3f57pq] [citation_3f57pr] [citation_3f57ps]. |
| Goal breakdown and plan preview | Goal suggestions use goal context and can be edited/selected before confirmation [citation_3f57w8] [citation_3f57wk] [citation_3f57wm]; plan candidates likewise have user edit/confirm controls [citation_3f57y9] [citation_3f57yb]. |
| Chat, task recommendation, journal analysis, and insights | Each operation has an API client or server handler in the inspected source [citation_3f57q9] [citation_3f57qc] [citation_3f57qd] [citation_3f57qe]. |
| Online learning from user ratings or task outcomes | Not evidenced in audited code. |
| Sensor-derived context, proactive triggers, calendar synchronization, offline AI | Not evidenced in audited code; proposed future work only. |
| Backend Firebase token verification for AI routes | Not evidenced in inspected handlers; security remediation required. |
| Verified Cloud Run deployment or Secret Manager integration | Not established by inspected source/configuration. |

## 7. Experimental Evaluation

### 7.1 Experimental status

No evaluation has been run for this manuscript. The available project materials contain no populated benchmark outputs, latency logs, independent rater scores, participant records, or repeatability report. Accordingly, the paper reports no accuracy, relevance, precision, recall, F1, response-time, reliability, satisfaction, or improvement figure. The source audit establishes code paths, not runtime behavior or user outcomes.

### 7.2 Reproduction procedure

The bundled evaluation scripts accept the fixed synthetic scenarios and are designed to run against a local staging instance. First install the original application dependencies and configure the Gemini key locally without committing it; run the application's build/lint checks and local server. Next run `run_alya.py` against `http://127.0.0.1:3000` to capture API response JSON and client-side latency; `rule_baseline.py` generates the matching transparent rule/template baseline. The scripts do not call a hosted service by default. Any remote target requires explicit flags and must use synthetic fixtures only. The harness records outputs but does not claim the system ran during this audit.

Two blinded raters score outputs using the rubric in `src/evaluation/README.md`. The `summarize.py` program validates the rating schema, calculates condition-level descriptive statistics, paired scenario bootstrap intervals, and quadratic-weighted agreement, and exports machine-readable CSV/JSON summaries. The repository records the case fixtures, baseline code, runner, analysis code, and exact source commit. To support reproduction, an eventual report must add the Node/npm/Python versions, OS and hardware, region/network path, date/time, app commit, model ID if observed, temperature and other generation settings if available, number of runs, and raw output/ratings artifacts.

For a fair comparison, the same synthetic records and scenario order are used for both conditions, while system labels are masked during rating. The task recommendation baseline is deterministic and does not use personal memory; the decomposition baseline is intentionally a generic fixed checklist. Thus the comparison tests context-sensitive personalization against a simple conventional workflow; it does not compare ALYA against every production task manager. Results should be reported separately by endpoint and scenario stratum. Since the current endpoint does not return which fallback/model produced a successful answer, any reported quality contrast is for the endpoint as deployed in the test environment, not for a specific underlying model.

## 8. Results and Discussion

### 8.1 Source-audit findings

The code inspection found persistent Firebase data paths and user-invoked planning and reflection endpoints [citation_3f57pq] [citation_3f57tm] [citation_3f57ul] [citation_3f57uz]. The source also contains fallback paths for chat, goal breakdown, and task recommendation [citation_3f57ty] [citation_3f57uf] [citation_3f57vp]. The goal and task views require user selection and confirmation before generated tasks are saved [citation_3f57w8] [citation_3f57wm] [citation_3f57yb]. These are implementation observations, not user or benchmark outcomes.

The central empirical finding is **not yet known**: there are no executed ALYA-versus-baseline scores, latency measurements, or user evaluations to interpret. Therefore, it is not possible to conclude that context improves recommendation relevance, that decomposition is complete, that users find the system useful, or that the API meets a reliability target. Fallback responses may be served after generation failures, and the application does not expose a per-response model/fallback field in the API response schema inspected; future reporting must distinguish endpoint behavior from model-specific performance [citation_3f57tk] [citation_3f57vv] [citation_3f57vz].

The implementation is best characterized as a practical context-enriched personal productivity application. Its engineering value lies in linking persistent goal/task/journal records to user-invoked AI workflows and a review-before-save interface. The source does not justify describing ALYA as an empirically validated adaptive planner, a learning agent, or a system proven superior to rule-based alternatives. The proposed evaluation operationalizes those unverified claims without converting them into results.

## 9. Security, Privacy, and Ethical Considerations

The Firestore rules require the authenticated UID to match the `/users/{userId}` path [citation_3f57pi]. The data context assigns `uid` from the current signed-in user before constructing the collection references [citation_3f57pp] [citation_3f57pq]. The server initializes the Gemini SDK from `GEMINI_API_KEY` in process configuration [citation_3f57tg]. These observed controls do not establish a comprehensive security review, encryption configuration, provider-retention policy, legal compliance, or protection against all forms of data exposure.

A specific weakness is the API boundary: the chat handler obtains context from `req.body` [citation_3f57tm], and the task recommendation route obtains task and goal arrays from the request body [citation_3f57vv] [citation_3f57vw]. The inspected route code contains no Firebase ID-token verification step. Firestore rules govern Firestore requests; they do not independently validate JSON posted to the Express API. Before processing personal journals or memories, the service should verify ID tokens server-side, bind request context to the verified UID, enforce authorization and rate limits, and test unauthorized and cross-user requests. Data-minimization and explicit consent for sending journal or memory content to the model provider should also be documented.

The client includes a wipe routine for memories, goals, tasks, journal entries, and conversations [citation_3f57q2]. The Firestore rules separately define a user-scoped `interactions` subcollection [citation_3f57pl]. Since the wipe loop does not name that collection, this routine alone does not substantiate total erasure across every collection defined in the rules [citation_3f57q2]. The journal-analysis prompt instructs the model not to make medical or psychological diagnoses [citation_3f57v0]. The interface labels generated reflections as non-medical and non-psychological advice [citation_3f57xb]. These safeguards do not validate the accuracy or psychological safety of generated interpretations. Users should retain control over storage, editing, deletion, and whether sensitive content is included in requests.

## 10. Limitations

First, the audit is source-based and pinned to one public commit; the running service, Firebase project configuration, deployment settings, and authenticated flows were not independently tested. Second, the paper’s literature synthesis relies on indexed abstracts, so source-specific methodological details and numerical results not stated in those abstracts remain unverified. Third, no experimental run or participant study was available. Fourth, model IDs, quotas, and service availability are external dependencies and were not validated against the provider at runtime. Fifth, API responses do not identify the model/fallback selected, hindering attribution and debugging. Sixth, output generation remains vulnerable to model variability, incomplete context, and user-provided prompt content despite bounded inputs and prompt delimiters. Finally, the observed backend authentication gap is material: privacy claims should not extend from Firestore rules to the AI API until server-side authorization is added and tested.

## 11. Future Scope

The immediate next step is security hardening and verification: authenticate every API request with Firebase ID-token verification, derive the user identity on the server, and fetch authorized context server-side or verify ownership of submitted records. Add structured telemetry that logs route, timing, schema validity, and model/fallback identity without logging raw private prompts by default. Test the wipe function against all collections and define retention/deletion behavior with the model provider.

After those steps, execute the proposed paired evaluation and report scenario-level scores, uncertainty, rating agreement, output validity, latency, and failures. A subsequent longitudinal study could examine goal attainment and user trust; any design involving real journals or health-related details requires informed consent and privacy review. Longer-term context management, preference learning, explainable recommendations, calendar integration, privacy-preserving or local inference, and multi-agent coordination remain proposed extensions, not current ALYA functions.

## 12. Conclusion

ALYA is an implemented React/Firebase/Express/Gemini application that stores personal productivity records and uses selected context to support chat, goal decomposition, task planning, task recommendation, journal reflection, and dashboard insights. The inspected source also includes deterministic fallback behaviors and human review before task insertion. These features support a credible engineering description of a context-enriched personal assistant, but do not establish online adaptation, superior planning quality, reliable deployment, or user benefit. No experimental results were available, and the paper makes no performance claim. A 24-scenario, two-rater evaluation protocol and reproducibility harness are supplied to enable a transparent comparison with a simple rule/template baseline. The manuscript should not be submitted as a completed empirical study until that protocol has been executed, its results reported, the API authentication boundary fixed and tested, and the source/deployment details confirmed against the intended challenge repository.

