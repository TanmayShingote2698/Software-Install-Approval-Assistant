import os
import html
import streamlit as st
import requests

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")
st.set_page_config(
    page_title="Software Install Approval",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
html, body, [class*="css"] { font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; }
.stApp { background: var(--background-color, #ffffff); color: var(--text-color, #2d333a); }
[data-testid="stSidebar"] {
    background: var(--secondary-background-color, #f7f7f8);
}
[data-testid="stSidebar"] * { color: var(--text-color, #2d333a); }
[data-testid="stSidebar"] > div:first-child {
    padding-top: 1rem;
}
.sidebar-brand {
    padding: 10px 10px 16px;
    margin-bottom: 12px;
    border-bottom: 1px solid rgba(127, 127, 127, 0.2);
}
.brand-caption {
    font-size: 15px;
    font-weight: 700;
    letter-spacing: -0.01em;
}
.sidebar-section-label {
    margin: 0 0 6px 10px;
    font-size: 11px;
    font-weight: 600;
    opacity: 0.6;
}
[data-testid="stSidebar"] [role="radiogroup"] label {
    background: transparent;
    border-radius: 7px;
    padding: 8px 10px;
    margin: 2px 0;
    border: 1px solid transparent;
    transition: background-color 140ms ease, border-color 140ms ease;
}
[data-testid="stSidebar"] [role="radiogroup"] label p {
    font-size: 13px;
    font-weight: 500;
}
[data-testid="stSidebar"] [role="radiogroup"] input[type="radio"] {
    accent-color: var(--primary-color, #10a37f);
}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: rgba(127, 127, 127, 0.08);
    background: color-mix(in srgb, var(--text-color, #2d333a) 5%, var(--secondary-background-color, #f7f7f8));
}
[data-testid="stSidebar"] [role="radiogroup"] label:focus-within {
    outline: 2px solid var(--primary-color, #10a37f);
    outline-offset: 2px;
}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
    background: rgba(127, 127, 127, 0.12);
    background: color-mix(in srgb, var(--text-color, #2d333a) 8%, var(--secondary-background-color, #f7f7f8));
    border-color: rgba(127, 127, 127, 0.18);
}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked):hover {
    background: color-mix(in srgb, var(--text-color, #2d333a) 11%, var(--secondary-background-color, #f7f7f8));
}
.block-container { max-width: 1120px; padding-top: 1.6rem; }
h1, h2, h3 { color: var(--text-color, #2d333a); letter-spacing: -0.02em; }
.topbar {
    color: var(--text-color, #1f2937);
    padding: 4px 0 14px;
    margin-bottom: 18px;
    border-bottom: 1px solid rgba(127, 127, 127, 0.2);
}
.topbar p { color: var(--text-color, #2d333a); opacity: 0.65; margin: 4px 0 0 0; font-size: 14px; }
[data-testid="stMetric"] {
    background: transparent;
    color: var(--text-color, #1f2937);
    border: 1px solid rgba(127, 127, 127, 0.2);
    border-radius: 8px;
    padding: 12px 14px;
}
[data-testid="stDataFrame"] {
    background: var(--background-color, #ffffff);
    border: 1px solid rgba(127, 127, 127, 0.2);
    border-radius: 8px;
}
.stForm {
    background: transparent;
    color: var(--text-color, #1f2937);
    border: 1px solid rgba(127, 127, 127, 0.2);
    border-radius: 8px;
    padding: 18px;
}
.table-wrap {
    width: 100%;
    overflow-x: auto;
    border: 1px solid rgba(127, 127, 127, 0.2);
    border-radius: 8px;
    margin: 4px 0 14px;
}
.app-table {
    width: 100%;
    border-collapse: collapse;
    color: var(--text-color, #2d333a);
    background: var(--background-color, #ffffff);
    font-size: 13px;
}
.app-table th {
    text-align: left;
    font-size: 11px;
    font-weight: 600;
    opacity: 0.68;
    background: var(--secondary-background-color, #f7f7f8);
}
.app-table th, .app-table td {
    padding: 10px 12px;
    border-bottom: 1px solid rgba(127, 127, 127, 0.16);
    vertical-align: top;
    white-space: pre-wrap;
    overflow-wrap: anywhere;
}
.app-table tr:last-child td { border-bottom: 0; }
.app-table tbody tr:hover { background: rgba(127, 127, 127, 0.05); }
.status-approved { color: var(--text-color, #2d333a); background: rgba(34, 197, 94, 0.14); padding: 3px 8px; border-radius: 6px; font-size: 12px; font-weight: 600; }
.status-rejected { color: var(--text-color, #2d333a); background: rgba(239, 68, 68, 0.14); padding: 3px 8px; border-radius: 6px; font-size: 12px; font-weight: 600; }
.status-review { color: var(--text-color, #2d333a); background: rgba(245, 158, 11, 0.16); padding: 3px 8px; border-radius: 6px; font-size: 12px; font-weight: 600; }
.panel {
    background: var(--secondary-background-color, #ffffff);
    color: var(--text-color, #1f2937);
    border: 1px solid rgba(127, 127, 127, 0.2);
    border-radius: 8px;
    padding: 16px;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="topbar">
  <h1 style="margin:0;font-size:26px;">Software Install Approval</h1>
  <p>Security review and managed software requests</p>
</div>
""", unsafe_allow_html=True)

st.sidebar.markdown("""
<div class="sidebar-brand">
  <div class="brand-caption">Software approval</div>
</div>
<div class="sidebar-section-label">Workspace</div>
""", unsafe_allow_html=True)

def api(method, path, **kwargs):
    try:
        response = requests.request(method, f"{API_URL}{path}", timeout=5, **kwargs)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as exc:
        st.error(f"Cannot communicate with the backend: {exc.__class__.__name__}")
        return None

def decision_label(decision):
    if decision == "APPROVED":
        return '<span class="status-approved">APPROVED</span>'
    if decision == "REJECTED":
        return '<span class="status-rejected">REJECTED</span>'
    if decision == "MANUAL_REVIEW":
        return '<span class="status-review">MANUAL REVIEW</span>'
    return "NOT ASSESSED"

def request_table(rows):
    if not rows:
        st.info("No requests match the selected filters.")
        return
    data = []
    for row in rows:
        assessment = row.get("assessment") or {}
        data.append({
            "Request ID": row["id"],
            "Employee": row["employee_name"],
            "Department": row["department"],
            "Software": row["software_name"],
            "Version": row["version"],
            "Source": row["installation_source"],
            "Decision": assessment.get("decision", "NOT ASSESSED"),
            "Risk": assessment.get("risk_score"),
        })
    render_table(data)

def render_table(rows):
    if not rows:
        return
    headers = list(rows[0].keys())
    header_html = "".join(f"<th>{html.escape(str(header))}</th>" for header in headers)
    row_html = []
    for row in rows:
        cell_html = []
        for header in headers:
            value = row.get(header)
            if header == "Decision" and value in {"APPROVED", "REJECTED", "MANUAL_REVIEW"}:
                rendered = decision_label(value)
            else:
                rendered = html.escape("—" if value is None or value == "" else str(value))
            cell_html.append(f"<td>{rendered}</td>")
        row_html.append("<tr>" + "".join(cell_html) + "</tr>")
    table_html = (
        '<div class="table-wrap"><table class="app-table">'
        f"<thead><tr>{header_html}</tr></thead>"
        f"<tbody>{''.join(row_html)}</tbody>"
        "</table></div>"
    )
    st.markdown(table_html, unsafe_allow_html=True)

def render_list(title, items):
    values = items or []
    render_table([
        {"#": index, title: item}
        for index, item in enumerate(values, start=1)
    ] or [{"#": "—", title: "No entries"}])

page_icons = {
    "Overview Dashboard": "⌂  Overview Dashboard",
    "New Software Request": "＋  New Software Request",
    "All Requests": "≡  All Requests",
    "Pending Reviews": "◷  Pending Reviews",
    "Request Details": "▤  Request Details",
    "Evaluation Results": "✓  Evaluation Results",
}
page = st.sidebar.radio(
    "Navigation",
    list(page_icons),
    format_func=lambda value: page_icons[value],
    label_visibility="collapsed",
)

if page == "Overview Dashboard":
    data = api("GET", "/api/dashboard/summary")
    if data:
        st.subheader("Security overview")
        st.caption("Current request volumes and assessment outcomes from the request database.")
        render_table([
            {"Metric": "Total requests", "Value": data["total_requests"], "Definition": "All requests stored in the database."},
            {"Metric": "Approved", "Value": data["approved"], "Definition": "Requests with an approved decision."},
            {"Metric": "Rejected", "Value": data["rejected"], "Definition": "Requests with a rejected decision."},
            {"Metric": "Manual review", "Value": data["pending"], "Definition": "Requests awaiting reviewer decision."},
            {"Metric": "Average risk", "Value": data["average_risk_score"], "Definition": "Average risk score for assessed requests."},
        ])

        recent_tab, distribution_tab = st.tabs(["Recent requests", "Decision distribution"])
        with recent_tab:
            st.subheader("Recent requests")
            st.caption("Latest requests and their current assessment status.")
            recent = data["recent_requests"]
            if recent:
                render_table([{
                    "Request ID": row["id"],
                    "Software": row["software_name"],
                    "Department": row["department"],
                    "Decision": row["decision"] or "NOT ASSESSED",
                    "Risk": f"{row['risk_score']}/100" if row["risk_score"] is not None else "Pending",
                } for row in recent])
            else:
                st.info("No requests have been submitted yet.")

        with distribution_tab:
            st.subheader("Decision distribution")
            total_requests = data["total_requests"]
            assessed_count = data["approved"] + data["rejected"] + data["pending"]
            not_assessed = max(total_requests - assessed_count, 0)
            st.caption(f"{assessed_count} assessed · {not_assessed} awaiting assessment")

            if total_requests:
                distribution = [
                    ("Approved", data["approved"]),
                    ("Rejected", data["rejected"]),
                    ("Manual review", data["pending"]),
                    ("Not assessed", not_assessed),
                ]
                render_table([{
                    "Outcome": label,
                    "Requests": amount,
                    "Share": f"{amount / total_requests:.0%}",
                } for label, amount in distribution])
            else:
                st.info("Decision counts will appear after requests are submitted.")

elif page == "New Software Request":
    st.subheader("New software installation request")
    st.caption("Provide accurate software identity and business purpose. The security system does not treat employee text as approval evidence.")
    with st.form("request"):
        employee_col, department_col = st.columns(2)
        with employee_col:
            employee = st.text_input("Employee name or identifier", placeholder="Employee name or ID")
        with department_col:
            department = st.selectbox("Department", ["Engineering", "Finance", "Sales", "HR", "Network Engineering", "Marketing"])

        software_col, version_col = st.columns([2, 1])
        with software_col:
            software = st.text_input("Software name", placeholder="Example: Visual Studio Code")
        with version_col:
            version = st.text_input("Requested version", placeholder="Latest or specific version")

        source = st.text_input("Installation source", placeholder="Example: Homebrew or official vendor website")
        justification = st.text_area("Business justification", placeholder="Describe the approved business purpose and expected use.", height=120)
        submitted = st.form_submit_button("Submit request for assessment", use_container_width=True)
    if submitted:
        payload = {"employee_name": employee, "department": department, "software_name": software, "version": version, "installation_source": source, "justification": justification}
        created = api("POST", "/api/requests", json=payload)
        if created:
            assessed = api("POST", f"/api/requests/{created['id']}/assess")
            if assessed:
                assessment = assessed["assessment"]
                st.success(f"Request {created['id']} submitted and assessed")
                st.subheader("Assessment result")
                render_table([
                    {"Assessment field": "Decision", "Result": assessment["decision"]},
                    {"Assessment field": "Risk score", "Result": f"{assessment['risk_score']} / 100"},
                    {"Assessment field": "Risk level", "Result": assessment["risk_level"]},
                    {"Assessment field": "Recommendation", "Result": assessment["recommendation"]},
                ])
                with st.expander("View assessment evidence and policy findings"):
                    render_list("Policy rules", assessment["policy_rules_triggered"])
                    render_list("Findings", assessment["findings"])
                    render_list("Evidence", assessment["evidence"])

elif page == "All Requests":
    st.subheader("All software requests")
    search_col, department_col, decision_col = st.columns([2, 1, 1])
    with search_col:
        search = st.text_input("Search software")
    with department_col:
        department = st.selectbox("Department", ["", "Engineering", "Finance", "Sales", "HR", "Network Engineering", "Marketing"])
    with decision_col:
        decision = st.selectbox("Decision", ["", "APPROVED", "REJECTED", "MANUAL_REVIEW"])
    rows = api("GET", "/api/requests", params={
        "search": search,
        "department": department,
        "decision": decision,
        "page_size": 100,
    })
    request_table(rows)

elif page == "Pending Reviews":
    st.subheader("Pending security reviews")
    rows = api("GET", "/api/reviews/pending")
    if rows:
        st.caption(f"{len(rows)} request(s) require authorised human review.")
        for row in rows:
            assessment = row["assessment"]
            with st.expander(f"Request {row['id']}  |  {row['software_name']} {row['version']}  |  {row['department']}"):
                render_table([
                    {"Request field": "Employee", "Value": row["employee_name"]},
                    {"Request field": "Department", "Value": row["department"]},
                    {"Request field": "Software", "Value": row["software_name"]},
                    {"Request field": "Version", "Value": row["version"]},
                    {"Request field": "Installation source", "Value": row["installation_source"]},
                    {"Request field": "Business justification", "Value": row["justification"]},
                ])
                render_table([
                    {"Assessment field": "Decision", "Result": assessment["decision"]},
                    {"Assessment field": "Risk", "Result": f"{assessment['risk_score']} / 100 ({assessment['risk_level']})"},
                    {"Assessment field": "Recommendation", "Result": assessment["recommendation"]},
                ])
                render_list("Triggered policy rules", assessment["policy_rules_triggered"])
                render_list("Findings", assessment["reasons"])
                render_list("Evidence", assessment["evidence"])

                st.divider()
                choice_col, reviewer_col = st.columns(2)
                with choice_col:
                    choice = st.selectbox("Final decision", ["APPROVED", "REJECTED"], key=f"decision-{row['id']}")
                with reviewer_col:
                    reviewer = st.text_input("Reviewer ID", key=f"reviewer-{row['id']}")
                reason = st.text_area("Review justification", key=f"reason-{row['id']}", placeholder="Record the evidence and reason for this decision.")
                token = st.text_input("Reviewer authorisation token", type="password", key=f"token-{row['id']}")
                if st.button("Record authorised decision", key=f"submit-{row['id']}", use_container_width=True):
                    result = api("POST", f"/api/reviews/{row['id']}/decision", json={
                        "reviewer_id": reviewer,
                        "updated_decision": choice,
                        "override_reason": reason,
                        "reviewer_token": token,
                    })
                    if result:
                        st.success("Decision recorded and added to the audit trail.")
    else:
        st.info("No pending manual reviews.")

elif page == "Request Details":
    st.subheader("Request details")
    request_id = st.number_input("Request ID", min_value=1, step=1)
    if st.button("Load request", use_container_width=True):
        row = api("GET", f"/api/requests/{int(request_id)}")
        audit = api("GET", f"/api/requests/{int(request_id)}/audit")
        if row:
            assessment = row.get("assessment") or {}
            if assessment.get("decision") == "APPROVED":
                st.caption("Re-checking can change an approval if current vulnerability data has changed.")
                if st.button("Re-check approval against current threat data", use_container_width=True):
                    refreshed = api("POST", f"/api/requests/{int(request_id)}/assess")
                    if refreshed:
                        row = refreshed
                        assessment = row.get("assessment") or {}
                        audit = api("GET", f"/api/requests/{int(request_id)}/audit")
                        st.success(f"Request re-checked: {assessment['decision']}")
            st.markdown("### Software request")
            render_table([
                {"Request field": "Employee", "Value": row["employee_name"]},
                {"Request field": "Department", "Value": row["department"]},
                {"Request field": "Software", "Value": row["software_name"]},
                {"Request field": "Version", "Value": row["version"]},
                {"Request field": "Installation source", "Value": row["installation_source"]},
                {"Request field": "Business justification", "Value": row["justification"]},
                {"Request field": "Submitted", "Value": row["created_at"]},
            ])
            st.markdown("### Security assessment")
            if assessment:
                render_table([
                    {"Assessment field": "Decision", "Result": assessment["decision"]},
                    {"Assessment field": "Risk score", "Result": f"{assessment['risk_score']} / 100"},
                    {"Assessment field": "Risk level", "Result": assessment["risk_level"]},
                    {"Assessment field": "Recommendation", "Result": assessment["recommendation"]},
                ])
            else:
                st.info("This request has not been assessed yet.")
            if assessment:
                st.markdown("### Policy and evidence")
                render_list("Triggered policy rules", assessment["policy_rules_triggered"])
                render_list("Findings", assessment["findings"])
                render_list("Evidence", assessment["evidence"])
        if audit is not None:
            st.subheader("Audit trail")
            if audit:
                render_table([{
                    "Action": item["action"],
                    "Previous": item["previous_decision"] or "—",
                    "New": item["new_decision"],
                    "Actor": item["actor"],
                    "Reason": item["reason"] or "—",
                    "Timestamp": item["timestamp"],
                } for item in audit])
            else:
                st.info("No audit entries are recorded for this request.")

elif page == "Evaluation Results":
    st.subheader("Nine official scenarios")
    st.caption("Defensible policy outcomes generated from the application assessment engine.")
    report_path = os.path.join(os.path.dirname(__file__), "..", "reports", "evaluation_results.json")
    if os.path.exists(report_path):
        import json
        with open(report_path, "r", encoding="utf-8") as handle:
            report = json.load(handle)
        summary = report["summary"]
        render_table([
            {"Evaluation metric": "Scenarios", "Value": summary["total"]},
            {"Evaluation metric": "Passed", "Value": summary["passed"]},
            {"Evaluation metric": "Failed", "Value": summary["failed"]},
        ])
        rows = []
        for scenario in report["scenarios"]:
            rows.append({
                "Scenario": scenario["scenario"],
                "Software": scenario["input"]["software_name"],
                "Department": scenario["input"]["department"],
                "Decision": scenario["final_decision"],
                "Expected": scenario["expected_outcome"],
                "Risk": scenario["risk_score"],
                "Level": scenario["risk_level"],
                "Result": scenario["pass_fail"],
            })
        render_table(rows)
        for scenario in report["scenarios"]:
            with st.expander(f"{scenario['scenario']}: {scenario['input']['software_name']}"):
                render_table([
                    {"Input field": "Department", "Value": scenario["input"]["department"]},
                    {"Input field": "Software", "Value": scenario["input"]["software_name"]},
                    {"Input field": "Version", "Value": scenario["input"]["version"]},
                    {"Input field": "Source", "Value": scenario["input"]["installation_source"]},
                    {"Input field": "Justification", "Value": scenario["input"]["justification"]},
                ])
                render_table([
                    {"Assessment field": "Risk", "Value": f"{scenario['risk_score']} / 100 ({scenario['risk_level']})"},
                    {"Assessment field": "Decision", "Value": scenario["final_decision"]},
                    {"Assessment field": "Expected", "Value": scenario["expected_outcome"]},
                    {"Assessment field": "Result", "Value": scenario["pass_fail"]},
                    {"Assessment field": "Explanation", "Value": scenario["decision_explanation"]},
                ])
                render_list("Policy findings", scenario["policy_findings"])
                render_list("Evidence", scenario["evidence"])
    else:
        st.warning("Run evaluation script to generate reports/evaluation_results.json.")
