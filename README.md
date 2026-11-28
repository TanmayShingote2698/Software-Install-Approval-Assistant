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

The deterministic risk engine calculates a 0-100 score using configurable weights for untrusted source, outdated version, risky capabilities, department mismatch, and suspicious or insufficient justification. Risk levels are LOW (0-24), MEDIUM (25-49), HIGH (50-74), and CRITICAL (75-100).

The policy engine makes the final decision independently of the score. Banned software is rejected, while unknown software and unverified sources require review. Employee justification is treated as untrusted input and cannot change the policy.

### Data and review workflow

SQLite stores software requests, assessments, audit entries, and reviewer overrides. Reviewers must provide an authorised demo token, reviewer ID, decision, and meaningful reason. Production deployments should replace the demo token with organisation SSO and role-based access control.

### External intelligence and limitations

This assessment build uses local policy metadata and does not claim live vendor, GitHub, Homebrew, or vulnerability-database verification. If critical information is not verified, the system follows its configured safe review path rather than assuming the software is safe. SQLite and the demo reviewer authentication are intended for local assessment use, not production-scale deployment.

### Tests

Run the automated test suite:

```powershell
python -m pytest -q
```

The tests cover validation, risk and policy behaviour, API persistence, security controls, and the nine official scenarios.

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




 
