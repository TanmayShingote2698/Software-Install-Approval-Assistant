import os
import httpx
import time
from datetime import datetime, timezone

class SoftwareIntelligence:
    def __init__(self, policy):
        self.policy = policy
        self.timeout = float(os.getenv("INTELLIGENCE_TIMEOUT_SECONDS", "2"))
        self.cache_ttl = float(os.getenv("INTELLIGENCE_CACHE_TTL_SECONDS", "900"))
        self._cache = {}

    def _cpe_matches_product(self, cve, cpe_product):
        vendor, product = cpe_product.split(":", 1)

        def matches_node(node):
            for item in node.get("cpeMatch", []):
                fields = item.get("criteria", "").lower().split(":")
                if len(fields) > 4 and fields[3] == vendor and fields[4] == product:
                    return True
            return any(matches_node(child) for child in node.get("children", []))

        return any(
            matches_node(node)
            for configuration in cve.get("configurations", [])
            for node in configuration.get("nodes", [])
        )

    def _lookup_vulnerabilities(self, software_name: str, cpe_product: str):
        query = software_name.strip()
        cache_key = f"{query.lower()}:{cpe_product}"
        cached = self._cache.get(cache_key)
        if cached and cached[0] > time.monotonic():
            return cached[1]

        headers = {}
        api_key = os.getenv("NVD_API_KEY")
        if api_key:
            headers["apiKey"] = api_key
        response = httpx.get(
            "https://services.nvd.nist.gov/rest/json/cves/2.0",
            params={"keywordSearch": query, "resultsPerPage": 2000},
            headers=headers,
            timeout=self.timeout,
        )
        response.raise_for_status()
        payload = response.json()
        vulnerabilities = []
        for item in payload.get("vulnerabilities", []):
            cve = item.get("cve", {})
            if not self._cpe_matches_product(cve, cpe_product):
                continue
            scores = []
            metrics = cve.get("metrics", {})
            for metric_name in ("cvssMetricV40", "cvssMetricV31", "cvssMetricV30", "cvssMetricV2"):
                for metric in metrics.get(metric_name, []):
                    score = metric.get("cvssData", {}).get("baseScore")
                    if isinstance(score, (int, float)):
                        scores.append(float(score))
            descriptions = cve.get("descriptions", [])
            description = next(
                (entry.get("value", "") for entry in descriptions if entry.get("lang") == "en"),
                "",
            )
            vulnerabilities.append({
                "id": cve.get("id", "Unknown CVE"),
                "cvss": max(scores) if scores else None,
                "last_modified": cve.get("lastModified"),
                "description": description[:500],
            })
        vulnerabilities.sort(
            key=lambda item: (item["cvss"] or 0, item["last_modified"] or ""),
            reverse=True,
        )
        result = {
            "status": (
                "AVAILABLE"
                if payload.get("totalResults", len(payload.get("vulnerabilities", [])))
                <= len(payload.get("vulnerabilities", []))
                else "INCOMPLETE"
            ),
            "vulnerabilities": vulnerabilities,
            "queried_at": datetime.now(timezone.utc).isoformat(),
        }
        if result["status"] == "INCOMPLETE":
            result["error"] = "NVD keyword results exceeded the per-request result limit"
        self._cache[cache_key] = (time.monotonic() + self.cache_ttl, result)
        return result

    def verify(self, software_name: str, source: str, version: str = "Latest"):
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

        registered_name = next((
            registered
            for registry in (
                self.policy.get("allowed_software", {}),
                self.policy.get("restricted_software", {}),
                self.policy.get("banned_software", {}),
            )
            for registered in registry
            if registered == name
        ), None)
        cpe_product = self.policy.get("nvd_products", {}).get(name)
        if registered_name is None or cpe_product is None:
            vulnerability_data = {
                "status": "NOT_CONFIGURED",
                "vulnerabilities": [],
                "queried_at": datetime.now(timezone.utc).isoformat(),
            }
            evidence.append(
                "NVD lookup was skipped because this software has no verified local CPE product mapping."
            )
        else:
            try:
                vulnerability_data = self._lookup_vulnerabilities(registered_name, cpe_product)
            except (httpx.HTTPError, ValueError, TypeError, KeyError) as exc:
                vulnerability_data = {
                    "status": "UNAVAILABLE",
                    "vulnerabilities": [],
                    "queried_at": datetime.now(timezone.utc).isoformat(),
                    "error": exc.__class__.__name__,
                }

        if vulnerability_data["status"] == "AVAILABLE":
            matches = vulnerability_data["vulnerabilities"]
            if matches:
                evidence.append(
                    f"NVD returned {len(matches)} CPE-matched keyword candidate(s) for "
                    f"'{registered_name}' as of {vulnerability_data['queried_at']}. "
                    "Candidates do not confirm package or version applicability."
                )
                for item in matches[:5]:
                    score = f", CVSS {item['cvss']:.1f}" if item["cvss"] is not None else ""
                    modified = f", modified {item['last_modified']}" if item["last_modified"] else ""
                    evidence.append(f"{item['id']}{score}{modified}")
            else:
                evidence.append(
                    f"NVD returned no CVE keyword candidates for '{registered_name}' "
                    "at assessment time; this does not prove the software is vulnerability-free."
                )
        elif vulnerability_data["status"] != "NOT_CONFIGURED":
            evidence.append(
                f"Current NVD vulnerability intelligence is unavailable "
                f"({vulnerability_data.get('error', 'unknown error')})."
            )

        return {
            "status": status,
            "official_source": exact_source,
            "evidence": evidence,
            "verified_at": datetime.now(timezone.utc).isoformat(),
            "provider": "Local policy metadata and NVD CVE API",
            "vulnerability_status": vulnerability_data["status"],
            "vulnerabilities": vulnerability_data["vulnerabilities"],
            "vulnerability_queried_at": vulnerability_data["queried_at"],
        }
