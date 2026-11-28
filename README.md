# Software Install Approval Assistant

## What this project does

This is a local web application for reviewing software installation requests for managed company devices. An employee supplies a name, department, software, version, installation source, and business justification. The backend assesses the request and returns one of:

- `APPROVED`
- `REJECTED`
- `MANUAL_REVIEW`

Risk scoring and policy decisions are separate. A low score does not override a prohibition. Requests, current assessments, reviewer overrides, and audit entries are stored in SQLite.

## Start the application

### Requirements

- Windows, PowerShell, and Python 3.11 or newer in `PATH`
- Dependencies installed from `requirements.txt`

From the project directory:

```powershell
python -m pip install -r requirements.txt
$env:REVIEWER_TOKEN = "choose-a-private-local-token"
.\run.ps1
```

Setting `REVIEWER_TOKEN` is needed only if you want to test reviewer overrides. Without it, review submissions are denied. `run.ps1` starts FastAPI and Streamlit in separate windows, waits for both to respond, and opens the dashboard.

The project does not automatically load `.env.example`; environment variables must be set in PowerShell before starting the services. `NVD_API_KEY` is optional. See [Configuration](#configuration) for the other variables.

Open:

- Dashboard: <http://localhost:8501>
- FastAPI documentation: <http://127.0.0.1:8000/docs>
- Health endpoint: <http://127.0.0.1:8000/health>

The health endpoint currently returns a simple liveness response; it does not check the database or NVD availability. Stop each service with `Ctrl+C` in its terminal.

To start services manually instead, run these commands in two PowerShell windows from the project directory:

```powershell
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
python -m streamlit run frontend/app.py --server.headless true --server.port 8501
```

## Main page navigation

All Streamlit pages are implemented in `frontend/app.py`; `frontend/pages/` and `frontend/components/` are currently empty directories.

| Sidebar page | What you can do |
|---|---|
| **Overview Dashboard** | View request totals, decisions, average risk, recent requests, and decision distribution. |
| **New Software Request** | Submit a request. The app creates it, asks the API to assess it, then displays the decision, reasons, findings, and evidence. |
| **All Requests** | Search and filter requests by software, department, and decision. |
| **Pending Reviews** | Review `MANUAL_REVIEW` requests. Submit an authorised decision with a reviewer ID and reason. |
| **Request Details** | Load a request by ID, inspect the assessment and audit trail, and re-check an approved request. |
| **Evaluation Results** | View the saved scenario report from `reports/evaluation_results.json`. This file can be stale until `evaluate.py` is run. |

## How a request moves through the system

1. **The UI collects input.** `frontend/app.py` sends the form values to FastAPI using the `API_URL` setting.
2. **The API validates and stores the request.** `backend/schemas.py` validates input; `backend/api/requests.py` normalizes fields and inserts a `SoftwareRequest` row.
3. **The UI asks for assessment.** After a successful create, it calls `POST /api/requests/{id}/assess`.
4. **Assessment orchestration begins.** `backend/services/assessment_service.py` calls the intelligence, risk, and policy services in order.
5. **Software intelligence checks available data.** `backend/services/software_intelligence.py` checks the source label against the local trusted-source list. For registered software with an NVD CPE mapping, it queries the NVD CVE API by registered product name, filters results to the configured CPE vendor/product, and extracts CVSS data. The request's version and justification are not sent to NVD. Results are cached in process memory for 15 minutes by default.
6. **The risk engine calculates a score.** `backend/services/risk_engine.py` combines source trust, Chrome version, configured capabilities, department mismatch, suspicious justification, vulnerability candidates, and intelligence availability. The result is capped at 100 and accompanied by findings and evidence.
7. **The policy engine makes the decision.** `backend/services/policy_engine.py` applies mandatory rules separately from the numeric score. See [Decision behavior](#decision-behavior).
8. **The result is persisted and audited.** The active `SecurityAssessment` row is written, and an `ASSESSMENT_CREATED` or `ASSESSMENT_REFRESHED` event is recorded. Re-checking replaces the active assessment; prior decisions remain represented in the audit log.
9. **A reviewer may resolve a manual review.** `backend/api/reviews.py` verifies `REVIEWER_TOKEN`, stores a `ReviewerOverride`, updates the active decision, and writes a `REVIEWER_OVERRIDE` audit entry with the reviewer and reason.
10. **The dashboard reads stored state.** Dashboard, request-history, pending-review, and request-detail pages call their corresponding API endpoints; they do not independently calculate decisions.

## Decision behavior

### Risk score

`config/security_policy.json` supplies weights for these factors:

| Factor | Configured maximum contribution |
|---|---:|
| Untrusted source | 30 |
| Outdated version | 25 |
| High-risk capabilities | 25 |
| Department mismatch | 10 |
| Suspicious justification | 10 |
| NVD vulnerability candidate | 40 |
| External intelligence unavailable | 10 |

The total is capped at 100. Risk bands are LOW (0–24), MEDIUM (25–49), HIGH (50–74), and CRITICAL (75–100). The NVD factor uses the highest CVSS score among returned product-level candidates; any candidate causes manual review regardless of its score.

### Policy decision

The current policy logic has product-specific rules in `backend/services/policy_engine.py` as well as policy data in JSON:

- Banned software is rejected.
- Chrome versions below the code's minimum are rejected.
- Docker outside Engineering is rejected; Docker in Engineering still requires review.
- Wireshark and AnyDesk require review.
- Unknown software, untrusted source labels, NVD candidates, or unavailable/unconfigured intelligence require review.
- Otherwise, scores of 50 or more require review; lower scores can be approved if no other rule applies.

The policy JSON contains registries, source labels, risk weights, and NVD CPE mappings. Some decision rules are implemented directly in Python rather than being interpreted from every JSON policy section. Department validation is currently a hard-coded list in `backend/schemas.py`; keep it aligned with the policy file when changing departments.

## API endpoints

| Method and path | Purpose |
|---|---|
| `GET /health` | Basic liveness response. |
| `GET /api/dashboard/summary` | Dashboard counts and recent requests. |
| `POST /api/requests` | Validate and create a request. |
| `GET /api/requests` | List/search/filter requests. |
| `GET /api/requests/{id}` | Get a request and its current assessment. |
| `POST /api/requests/{id}/assess` | Assess or re-assess a request. |
| `GET /api/requests/{id}/audit` | Get audit events for one request. |
| `GET /api/reviews/pending` | List requests currently awaiting review. |
| `POST /api/reviews/{id}/decision` | Record an authorised reviewer override. |

The override body contains `reviewer_id`, `updated_decision` (`APPROVED` or `REJECTED`), `override_reason`, and `reviewer_token`.

## Where project behavior lives

### Application and configuration

| File | Responsibility |
|---|---|
| `backend/main.py` | Loads and validates the JSON policy, creates the assessment service and database tables, configures FastAPI/CORS, and registers API routers. |
| `backend/database.py` | Creates the SQLAlchemy engine/session. `DATABASE_URL` defaults to the local `software_install.db` SQLite file. |
| `backend/models.py` | Defines `SoftwareRequest`, its one-to-one active `SecurityAssessment`, `AuditLog`, and `ReviewerOverride` database tables and relationships. |
| `backend/schemas.py` | Validates request and reviewer payloads; includes the supported department list and decision constraints. |
| `config/security_policy.json` | Software allow/restrict/ban registries, trusted source labels, risk weights, capabilities, version rules, and NVD CPE mappings. |
| `.env.example` | Names the environment variables used by the app; it is a template and is not loaded automatically. |
| `requirements.txt` | Python runtime and test dependencies. |
| `.streamlit/config.toml` | Streamlit theme and server presentation settings. |
| `.gitignore` | Ignores local secrets, databases, Python caches, and virtual environments. |

### API routes

| File | Responsibility |
|---|---|
| `backend/api/requests.py` | Create/list/get requests, trigger assessment or re-assessment, serialize responses, and return audit history. |
| `backend/api/reviews.py` | List pending reviews and accept authenticated reviewer decisions. |
| `backend/api/dashboard.py` | Aggregate request and assessment totals for the dashboard. |
| `backend/api/health.py` | Exposes the simple `/health` endpoint. |

### Assessment services and utilities

| File | Responsibility |
|---|---|
| `backend/services/assessment_service.py` | Calls software intelligence, risk scoring, and policy decision in sequence. |
| `backend/services/software_intelligence.py` | Checks local source labels, queries NVD for configured products, filters NVD results by CPE vendor/product, caches responses, and reports unavailable data. |
| `backend/services/risk_engine.py` | Calculates the bounded numeric score, risk band, factor findings, and evidence. |
| `backend/services/policy_engine.py` | Produces the final decision, triggered rules, and recommendation independently of the score. |
| `backend/services/audit_service.py` | Adds audit events to the database session. |
| `backend/utils/security.py` | Compares the supplied reviewer token with `REVIEWER_TOKEN`; if it is unset, authentication fails closed. |
| `backend/utils/validators.py` | Normalizes repeated whitespace in request text fields. |

### Frontend, evaluation, and support files

| File | Responsibility |
|---|---|
| `frontend/app.py` | Contains all six Streamlit pages, the API helper, and HTML table rendering. |
| `run.ps1` | Starts backend and frontend windows, checks readiness, and opens the dashboard. |
| `evaluate.py` | Submits and assesses the nine official scenarios, prints outcomes, and overwrites the evaluation JSON report. It uses the configured backend assessment service, including live NVD lookups. |
| `reports/evaluation_results.json` | Saved evaluation output displayed by the Evaluation Results page; it may not reflect the latest run. |
| `software_install.db` | Default local SQLite database. Preserve it if you want to retain its request and audit data. |
| `AI_LOG.md` | Development log of implementation themes and engineering decisions; it is not read by the application. |

### Tests

| File | Coverage |
|---|---|
| `tests/test_api.py` | Request creation, dashboard visibility, reviewer override, persistence, and re-assessment audit history. |
| `tests/test_scenarios.py` | All nine expected scenarios, with external intelligence mocked for deterministic outcomes; also checks persistence and audit entries. |
| `tests/test_software_intelligence.py` | NVD CVSS extraction, CPE filtering, unavailable-feed behavior, and protection against sending unregistered software names externally. |
| `tests/test_risk_engine.py` | Risk contributions for outdated Chrome and untrusted sources. |
| `tests/test_policy_engine.py` | Mandatory rejection and unknown-software review behavior. |
| `tests/test_security.py` | Input validation, reviewer-token behavior, override-reason validation, and policy-file failure handling. |

Run tests from the project directory:

```powershell
python -m pytest -q
```

The API/scenario tests mock external intelligence so expected decisions remain deterministic. `evaluate.py` uses live intelligence and can produce different outcomes, or encounter NVD rate limits/network failures. It also writes requests to the configured database and replaces `reports/evaluation_results.json`; use an isolated `DATABASE_URL` if you do not want it to add rows to `software_install.db`.

## Configuration

| Variable | Default or behavior |
|---|---|
| `DATABASE_URL` | `sqlite:///./software_install.db` |
| `SECURITY_POLICY_PATH` | `config/security_policy.json` |
| `API_URL` | Frontend target; defaults to `http://127.0.0.1:8000`. |
| `REVIEWER_TOKEN` | Unset by default; reviewer overrides fail with 403 until configured. |
| `INTELLIGENCE_TIMEOUT_SECONDS` | `2` seconds per NVD request. |
| `INTELLIGENCE_CACHE_TTL_SECONDS` | `900` seconds (15 minutes), held in process memory. |
| `NVD_API_KEY` | Optional; can raise NVD request limits. |

## Important limitations

- NVD search uses a registered product name and CPE product mapping, not the employee's requested version. A CPE match is only a possible product-level match; it does not establish that the specific requested or installed version is affected. Matches therefore go to human review. No returned match is not proof of safety.
- The source check compares the entered source label to `trusted_sources`. It does not fetch or verify a vendor URL, installer hash, or digital signature. `official_domains` is present in the JSON file but is not currently used for URL verification.
- Re-assessment is initiated by a user; there is no scheduled continuous monitoring. It may use the in-memory NVD cache until its TTL expires.
- The audit log is application-level history, not tamper-proof storage. Re-assessment replaces the active assessment row; earlier decisions are retained in audit events rather than as separate assessment versions.
- The local shared reviewer token is not SSO or role-based access control. SQLite, local HTTP, and the current health endpoint are intended for local evaluation, not a production deployment.
- The app does not yet verify installer artifacts or connect to a company device-management/self-service platform. Production deployment needs SSO/RBAC, TLS, managed persistence, monitoring, and an approved endpoint-management integration.
