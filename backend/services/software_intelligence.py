import os
import httpx
from datetime import datetime, timezone

class SoftwareIntelligence:
    def __init__(self, policy):
        self.policy = policy
        self.timeout = float(os.getenv("INTELLIGENCE_TIMEOUT_SECONDS", "2"))

    def verify(self, software_name: str, source: str):
        name = software_name.strip().lower()
        source_name = source.strip().lower()
        official_names = [s.lower() for s in self.policy.get("trusted_sources", [])]
        exact_source = source_name in official_names
        evidence = []
        status = "VERIFIED" if exact_source else "UNVERIFIED"

        if name in self.policy.get("allowed_software", {}) or name in self.policy.get("restricted_software", {}) or name in self.policy.get("banned_software", {}):
            evidence.append(f"Software identity matches the organisation policy registry: {software_name}")
        else:
            evidence.append(f"Unknown software in the organisation registry: {software_name}")

        if exact_source:
            evidence.append(f"Installation source '{source}' is explicitly trusted by policy.")
        else:
            evidence.append(f"Installation source '{source}' is not an allowlisted official source.")

        return {
            "status": status,
            "official_source": exact_source,
            "evidence": evidence,
            "verified_at": datetime.now(timezone.utc).isoformat(),
            "provider": "Local policy metadata (no external claim)",
        }
