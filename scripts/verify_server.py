"""
Integration Verification Script
Calls the running FastAPI server on http://localhost:4000 to test:
1. GET /health
2. POST /link-analysis (SSRF block)
3. POST /link-analysis (Invalid URL)
4. POST /link-analysis (Real / live website analysis)
Saves outputs directly to docs/ for submission proof.
"""
from __future__ import annotations

import json
import os
import time
import httpx

DOCS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "docs"))
os.makedirs(DOCS_DIR, exist_ok=True)

BASE_URL = "http://127.0.0.1:4000"


def run_checks():
    print(f"Connecting to {BASE_URL}...")
    with httpx.Client(base_url=BASE_URL, timeout=30.0) as client:
        # 1. Health check
        r_health = client.get("/health")
        print(f"1. GET /health -> Status {r_health.status_code}")
        health_data = r_health.json()
        print(json.dumps(health_data, indent=2))
        with open(os.path.join(DOCS_DIR, "health_response.json"), "w", encoding="utf-8") as f:
            json.dump(health_data, f, indent=2)

        # 2. SSRF Attack Check
        r_ssrf = client.post("/link-analysis", json={"url": "http://169.254.169.254/latest/meta-data/"})
        print(f"\n2. POST /link-analysis (SSRF 169.254.169.254) -> Status {r_ssrf.status_code}")
        ssrf_data = r_ssrf.json()
        print(json.dumps(ssrf_data, indent=2))
        with open(os.path.join(DOCS_DIR, "error_response_ssrf.json"), "w", encoding="utf-8") as f:
            json.dump(ssrf_data, f, indent=2)

        # 3. Invalid URL Check
        r_invalid = client.post("/link-analysis", json={"url": "not-valid-url"})
        print(f"\n3. POST /link-analysis (Invalid URL) -> Status {r_invalid.status_code}")
        invalid_data = r_invalid.json()
        print(json.dumps(invalid_data, indent=2))
        with open(os.path.join(DOCS_DIR, "error_response_invalid.json"), "w", encoding="utf-8") as f:
            json.dump(invalid_data, f, indent=2)

        # 4. Successful Analysis on Website 1
        r_success1 = client.post("/link-analysis", json={"url": "https://fastapi.tiangolo.com"})
        print(f"\n4. POST /link-analysis (https://fastapi.tiangolo.com) -> Status {r_success1.status_code}")
        success1_data = r_success1.json()
        with open(os.path.join(DOCS_DIR, "sample_response_fastapi.json"), "w", encoding="utf-8") as f:
            json.dump(success1_data, f, indent=2)
        print("FastAPI Analysis Brand:", success1_data.get("brand", {}).get("name"))
        print("Competitors count:", len(success1_data.get("analysis", {}).get("competitor_analysis", {}).get("competitors", [])))
        print("Search queries count:", len(success1_data.get("analysis", {}).get("target_search_queries", [])))
        print("Top services count:", len(success1_data.get("analysis", {}).get("top_services", [])))
        print("Cached:", success1_data.get("meta", {}).get("cached"))

        # 5. Cache hit verification (second call for same URL)
        r_cached = client.post("/link-analysis", json={"url": "https://fastapi.tiangolo.com"})
        print(f"\n5. POST /link-analysis (Cache Hit check) -> Status {r_cached.status_code}")
        cached_data = r_cached.json()
        print("Cached:", cached_data.get("meta", {}).get("cached"))
        print("Total Latency ms:", cached_data.get("meta", {}).get("total_latency_ms"))

        # 6. Successful Analysis on Website 2
        r_success2 = client.post("/link-analysis", json={"url": "https://example.com"})
        print(f"\n6. POST /link-analysis (https://example.com) -> Status {r_success2.status_code}")
        success2_data = r_success2.json()
        with open(os.path.join(DOCS_DIR, "sample_response_example.json"), "w", encoding="utf-8") as f:
            json.dump(success2_data, f, indent=2)
        print("Example.com Analysis Brand:", success2_data.get("brand", {}).get("name"))


if __name__ == "__main__":
    run_checks()
