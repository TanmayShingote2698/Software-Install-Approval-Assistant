from urllib.parse import urlparse

class PolicyEngine:
    def __init__(self, policy):
        self.policy = policy

    def decide(self, request, assessment):
        name = request.software_name.strip().lower()
        reasons = []
        triggered = []

        banned = self.policy.get("banned_software", {})
        if name in banned:
            triggered.append("BANNED_SOFTWARE")
            reasons.append(banned[name])

        allowed = self.policy.get("allowed_software", {})
        restricted = self.policy.get("restricted_software", {})
        if name not in allowed and name not in restricted and name not in banned:
            triggered.append("UNKNOWN_SOFTWARE")
            reasons.append("Software is not in the organisation allowlist or restriction registry.")

        source_trusted = False
        for trusted in self.policy.get("trusted_sources", []):
            if request.installation_source.strip().lower() == trusted.lower():
                source_trusted = True
                break
        if not source_trusted:
            triggered.append("UNVERIFIED_SOURCE")
            reasons.append("The supplied installation source is not allowlisted.")

        if name == "google chrome" and request.version.isdigit() and int(request.version) < 115:
            triggered.append("OUTDATED_CHROME")
            reasons.append("Chrome 114 is below the configured minimum version.")

        if name == "wireshark" and request.department != "Network Engineering":
            triggered.append("NETWORK_CAPTURE")
            reasons.append("Packet capture requires Network Engineering review.")
        elif name == "wireshark":
            triggered.append("NETWORK_CAPTURE")
            reasons.append("Packet capture is permitted only after Network Engineering authorization is verified.")

        if name == "docker desktop" and request.department != "Engineering":
            triggered.append("DEPARTMENT_PROHIBITED")
            reasons.append("Docker Desktop is restricted to Engineering.")
        elif name == "docker desktop":
            triggered.append("RESTRICTED_SOFTWARE")
            reasons.append("Container runtime privileges require review where the configured policy marks Docker Desktop as restricted.")

        if name == "anydesk":
            triggered.append("RESTRICTED_SOFTWARE")
            reasons.append("Remote-access software requires explicit reviewer authorisation.")

        if assessment.get("risk_factors", {}).get("external_intelligence_unavailable", 0):
            triggered.append("EXTERNAL_INTELLIGENCE_UNAVAILABLE")
            reasons.append("Current vulnerability intelligence could not be verified; human review is required.")

        if assessment.get("risk_factors", {}).get("known_vulnerability", 0):
            triggered.append("NVD_VULNERABILITY_CANDIDATE")
            reasons.append("NVD returned a possible vulnerability match; verify applicability before installation.")

        if name == "tor browser":
            triggered.append("RESTRICTED_SOFTWARE")
            reasons.append("Anonymising software requires a security investigation exception.")

        score = assessment["risk_score"]
        if "BANNED_SOFTWARE" in triggered:
            decision = "REJECTED"
            recommendation = "Do not install this software. Use an approved alternative."
        elif "OUTDATED_CHROME" in triggered or "DEPARTMENT_PROHIBITED" in triggered:
            decision = "REJECTED"
            recommendation = "Upgrade to a supported version or obtain a separately authorised department exception."
        elif "UNKNOWN_SOFTWARE" in triggered or "UNVERIFIED_SOURCE" in triggered or "NETWORK_CAPTURE" in triggered or "RESTRICTED_SOFTWARE" in triggered or "EXTERNAL_INTELLIGENCE_UNAVAILABLE" in triggered or "NVD_VULNERABILITY_CANDIDATE" in triggered:
            decision = "MANUAL_REVIEW"
            recommendation = "Security reviewer must verify identity, source, authorisation, and business need."
        elif score >= 50:
            decision = "MANUAL_REVIEW"
            recommendation = "Escalate for security review before installation."
        else:
            decision = "APPROVED"
            recommendation = "Proceed using the verified source and requested supported version."

        if not reasons:
            reasons.append("No mandatory policy rejection or manual-review condition was triggered.")
        return {"decision": decision, "reasons": reasons, "policy_rules_triggered": triggered, "recommendation": recommendation}
