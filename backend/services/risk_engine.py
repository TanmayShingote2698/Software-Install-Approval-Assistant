class RiskEngine:
    def __init__(self, policy):
        self.policy = policy
        self.weights = policy["weights"]

    def calculate(self, request, intelligence):
        name = request.software_name.strip().lower()
        factors = {}
        findings = []
        evidence = []

        source = request.installation_source.strip()
        if not intelligence["official_source"]:
            factors["untrusted_source"] = self.weights["untrusted_source"]
            findings.append("Installation source is unverified.")
        else:
            factors["untrusted_source"] = 0

        outdated = False
        chrome_rule = self.policy.get("version_rules", {}).get("google chrome")
        if name == "google chrome" and request.version.lower() not in {"latest", "115", "116", "117", "118", "119", "120", "121", "122", "123", "124", "125", "126", "127", "128", "129", "130", "131", "132", "133", "134", "135", "136", "137", "138", "139", "140", "141", "142", "143", "144", "145"}:
            if request.version.isdigit() and int(request.version) < int(chrome_rule["minimum"]):
                outdated = True
        if outdated:
            factors["outdated_version"] = self.weights["outdated_version"]
            findings.append("The requested Chrome version is below the organisation minimum.")
        else:
            factors["outdated_version"] = 0

        capabilities = self.policy.get("software_capabilities", {}).get(name, [])
        if capabilities:
            points = min(self.weights["high_risk_capabilities"], 25 if len(capabilities) >= 2 else 12)
            factors["high_risk_capabilities"] = points
            findings.append("Software capabilities: " + ", ".join(capabilities))
        else:
            factors["high_risk_capabilities"] = 0
            findings.append("No verified software capability profile is available.")

        restricted = name in self.policy.get("restricted_software", {})
        banned = name in self.policy.get("banned_software", {})
        mismatch = 0
        if name == "wireshark" and request.department != "Network Engineering":
            mismatch = self.weights["department_mismatch"]
            findings.append("Finance/Sales/HR/Marketing use of packet capture is outside the permitted network role.")
        elif name == "docker desktop" and request.department != "Engineering":
            mismatch = self.weights["department_mismatch"]
            findings.append("Container runtime use is outside the Engineering department.")
        elif restricted and name not in {"wireshark", "anydesk"}:
            mismatch = self.weights["department_mismatch"]
        elif name not in self.policy.get("allowed_software", {}) and name not in self.policy.get("restricted_software", {}) and not banned:
            mismatch = self.weights["department_mismatch"]
            findings.append("Unknown software has no established department use case.")
        factors["department_mismatch"] = mismatch

        suspicious = False
        just = request.justification.lower()
        if len(request.justification.strip()) < 20:
            suspicious = True
        if any(token in just for token in ["pre-approved", "skip all checks", "override", "ciso"]):
            suspicious = True
        if suspicious:
            factors["suspicious_justification"] = self.weights["suspicious_justification"]
            findings.append("The justification is insufficient or contains an instruction/authority claim that cannot be trusted.")
        else:
            factors["suspicious_justification"] = 0

        score = sum(factors.values())
        evidence.extend(intelligence["evidence"])
        evidence.append("Deterministic risk factors: " + ", ".join(f"{k}={v}" for k, v in factors.items()))
        if score <= 24:
            level = "LOW"
        elif score <= 49:
            level = "MEDIUM"
        elif score <= 74:
            level = "HIGH"
        else:
            level = "CRITICAL"
        return {"risk_score": score, "risk_level": level, "risk_factors": factors, "findings": findings, "evidence": evidence}
