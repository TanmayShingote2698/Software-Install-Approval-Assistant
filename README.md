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

Open these URLs:

- Dashboard: http://localhost:8501
- API documentation: http://127.0.0.1:8000/docs
- Backend health: http://127.0.0.1:8000/health

Stop each service with `Ctrl+C` in its terminal.

## H. Screenshots or demo

The nine official scenarios can also be evaluated from the project directory:

```powershell
python evaluate.py
```

The generated report is saved to `reports/evaluation_results.json`.

### ScreenShots
1. Main Page
<img width="958" height="441" alt="image" src="https://github.com/user-attachments/assets/8dc08c4b-c55a-4d3d-8965-48a759113fd8" />
2. Recent Requests
<img width="955" height="443" alt="image" src="https://github.com/user-attachments/assets/1b6474cc-389c-432c-98b8-110412f32be6" />
3. Decision Distribution
<img width="950" height="437" alt="image" src="https://github.com/user-attachments/assets/f94d728e-d9d9-4de8-912d-a60d0647680f" />
4. Nine Official Scenarios
<img width="957" height="438" alt="image" src="https://github.com/user-attachments/assets/b4b82f88-ac7c-4c72-9725-be463c0360d2" />
<img width="956" height="445" alt="image" src="https://github.com/user-attachments/assets/3e2dfbc4-4453-48fd-a343-0e5d7e0a241c" />
6. New Software Installation Request
<img width="950" height="440" alt="image" src="https://github.com/user-attachments/assets/acd8eff7-79ea-4282-b7fd-5f56f8fcce4b" />
7. Software Install Approval
<img width="959" height="437" alt="image" src="https://github.com/user-attachments/assets/0138d9d7-9d4e-40c9-8a9e-a7babd0dbb5e" />

## Additional implementation information

### Assessment and policy

The deterministic risk engine calculates a 0-100 score using configurable weights for untrusted source, outdated version, risky capabilities, department mismatch, and suspicious or insufficient justification. Risk levels are LOW (0-24), MEDIUM (25-49), HIGH (50-74), and CRITICAL (75-100).

The policy engine makes the final decision independently of the score. Banned software is rejected, while unknown software and unverified sources require review. Employee justification is treated as untrusted input and cannot change the policy.

### Data and review workflow

SQLite stores software requests, assessments, audit entries, and reviewer overrides. Reviewers must provide an authorised demo token, reviewer ID, decision, and meaningful reason. Production deployments should replace the demo token with organisation SSO and role-based access control.

### External intelligence and limitations

This assessment build uses local policy metadata and does not claim live vendor, GitHub, Homebrew, or vulnerability-database verification. If critical information is not verified, the system follows its configured safe review path rather than assuming the software is safe. SQLite and the demo reviewer authentication are intended for local assessment use, not production-scale deployment.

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

The tests cover validation, risk and policy behaviour, API persistence, security controls, and the nine official scenarios.
