# Software Install Approval Assistant

## Project overview and description

The Software Install Approval Assistant is an internal web application for reviewing software installation requests for managed company devices. Employees submit the software name, version, installation source, department, and business justification. The backend assesses risk, applies organisation policy, and returns an explainable decision:

- `APPROVED`
- `REJECTED`
- `MANUAL_REVIEW`

The application separates risk scoring from policy enforcement. A low risk score cannot bypass a mandatory restriction. Unknown software and unverified installation sources are not automatically approved. Reviewer decisions require a reason and are recorded in the audit history.

The Streamlit frontend communicates with the FastAPI backend over HTTP. Requests, assessments, reviewer overrides, and audit entries are stored in SQLite.

## F. Technologies and tools used

| Technology/tool | Use |
|---|---|
| Python 3.11+ | Backend and evaluation script |
| FastAPI | REST API and request handling |
| Pydantic | Input validation and data schemas |
| SQLAlchemy | Database ORM and relationships |
| SQLite | Local relational persistence |
| Streamlit | Employee and reviewer dashboard |
| Requests | Frontend-to-backend HTTP communication |
| JSON | Configurable security policy |
| Uvicorn | FastAPI application server |
| Pytest and FastAPI TestClient | Unit, API, and scenario tests |
| PowerShell | Windows project launcher |

## G. Setup and installation instructions

### Requirements

- Windows
- Python 3.11 or newer available in `PATH`
- PowerShell

### Install

Open PowerShell and change to the project folder:

```powershell
Set-Location "C:\Users\zycus\Desktop\task\software-install-approval"
```

Install the Python dependencies:

```powershell
python -m pip install -r requirements.txt
```

`.env.example` documents supported configuration names. The launcher does not automatically load a `.env` file; set any required values in the PowerShell environment before starting the services. For example:

```powershell
$env:REVIEWER_TOKEN = "replace-with-a-private-token"
```

Do not use the development reviewer token in a deployed environment.

The organisation policy is configured in `config/security_policy.json`. The Streamlit light color theme is configured in `.streamlit/config.toml`.

## Steps to run the project

From the project directory, start both services with the included PowerShell launcher:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\run.ps1
```

The launcher opens separate windows for FastAPI and Streamlit, waits for both services to respond, then opens the dashboard.

Alternatively, run the services manually in separate PowerShell windows.

Terminal 1 — backend:

```powershell
Set-Location "C:\Users\zycus\Desktop\task\software-install-approval"
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Terminal 2 — frontend:

```powershell
Set-Location "C:\Users\zycus\Desktop\task\software-install-approval"
python -m streamlit run frontend/app.py --server.headless true --server.port 8501
```

Open these URLs:

- Dashboard: http://localhost:8501
- API documentation: http://127.0.0.1:8000/docs
- Backend health: http://127.0.0.1:8000/health

Stop each service with `Ctrl+C` in its terminal.

## H. Screenshots or demo

No screenshots are currently included in the repository. Run the application using the instructions above to view the live dashboard. The dashboard includes an overview, request submission, request history, pending reviews, request details and audit history, and the nine-scenario evaluation results.

The nine official scenarios can also be evaluated from the project directory:

```powershell
python evaluate.py
```

The generated report is saved to `reports/evaluation_results.json`.

## Additional implementation information

### Assessment and policy

The risk engine calculates a 0-100 score using configurable weights for untrusted source, outdated version, risky capabilities, department mismatch, suspicious or insufficient justification, and current NVD vulnerability candidates. CVSS severity contributes up to 40 points. Risk levels are LOW (0-24), MEDIUM (25-49), HIGH (50-74), and CRITICAL (75-100).

The policy engine makes the final decision independently of the score. Banned software is rejected, while unknown software and unverified sources require review. Employee justification is treated as untrusted input and cannot change the policy.

### Data and review workflow

SQLite stores software requests, assessments, audit entries, and reviewer overrides. Reviewers must provide a configured reviewer token, reviewer ID, decision, and meaningful reason. No reviewer token is enabled by default; configure a private `REVIEWER_TOKEN` for local use. Production deployments should replace this shared-token mechanism with organisation SSO and role-based access control.

### External intelligence and limitations

Each assessment of software already present in the local registry queries the NIST National Vulnerability Database (NVD) CVE API using only that registered product name; employee-supplied versions, justifications, and unregistered software names are not sent externally. CVSS scores from returned keyword candidates add quantified risk and appear with their CVE IDs in the evidence. Any candidate requires human review. NVD keyword matches are indicators only; they do not prove that a CVE applies to a particular package or version. No matches do not prove software is vulnerability-free. If the NVD service is unavailable, the assessment adds risk and requires manual review. Results are cached in memory for 15 minutes by default (`INTELLIGENCE_CACHE_TTL_SECONDS`); an optional `NVD_API_KEY` raises the NVD request rate limit. Configure `INTELLIGENCE_TIMEOUT_SECONDS` to adjust the request timeout.

Approved requests can be re-checked from Request Details against the current NVD data; refreshes replace the active assessment and retain the prior decision in the audit trail. The in-memory NVD cache lasts 15 minutes by default, so data is not continuously streamed.

Installation-source allowlisting and software identity still use the local organisation policy; the system does not yet verify installer signatures or vendor download URLs. SQLite and shared-token authentication are intended for local assessment use, not production-scale deployment. A production rollout still needs SSO/RBAC, a managed database, TLS, operational monitoring, and integration with the company device-management workflow.

### Tests

Run the automated test suite:

```powershell
python -m pytest -q
```

The tests cover validation, risk and policy behaviour, API persistence, security controls, and the nine official scenarios.
