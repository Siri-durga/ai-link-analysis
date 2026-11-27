from __future__ import annotations

import asyncio
import pytest
from httpx import AsyncClient, ASGITransport

from app.main import app
from app.utils.validators import (
    validate_url_ssrf,
    SSRFValidationError,
    InvalidURLError,
    is_ip_blocked
)
import ipaddress
from app.services.website_extractor import website_extractor, ExtractionError
from app.services.competitor_service import competitor_service
from app.services.analysis_service import analysis_service
from app.schemas import LinkAnalysisResponse


# ==============================================================================
# 1. SSRF & Validator Tests
# ==============================================================================

def test_blocked_ips():
    """Verify that private, loopback, link-local, and cloud metadata IPs are identified."""
    blocked = [
        "127.0.0.1",
        "127.0.0.2",
        "10.0.0.1",
        "10.255.255.255",
        "172.16.0.1",
        "172.31.255.255",
        "192.168.0.1",
        "192.168.1.100",
        "169.254.169.254",  # AWS/GCP metadata
        "0.0.0.0",
        "::1",              # IPv6 loopback
        "fc00::1",          # IPv6 ULA
        "fe80::1",          # IPv6 link-local
        "::ffff:127.0.0.1", # IPv4-mapped IPv6 loopback
        "::ffff:169.254.169.254", # IPv4-mapped metadata
        "::ffff:10.0.0.1",
    ]
    for ip_str in blocked:
        ip_obj = ipaddress.ip_address(ip_str)
        assert is_ip_blocked(ip_obj) is True, f"Expected {ip_str} to be blocked"

    # Public IP should not be blocked
    public_ips = ["8.8.8.8", "1.1.1.1", "93.184.216.34", "2606:4700:4700::1111"]
    for ip_str in public_ips:
        ip_obj = ipaddress.ip_address(ip_str)
        assert is_ip_blocked(ip_obj) is False, f"Expected {ip_str} to be allowed"


def test_ssrf_rejects_disallowed_schemes():
    """Verify non-http/https schemes are rejected."""
    bad_schemes = [
        "ftp://example.com/file.txt",
        "file:///etc/passwd",
        "gopher://example.com",
        "javascript:alert(1)",
        "data:text/html,<b>hi</b>",
    ]
    for url in bad_schemes:
        with pytest.raises(InvalidURLError):
            validate_url_ssrf(url)


def test_ssrf_rejects_credentials_in_url():
    """Verify credentials embedded in URLs are blocked."""
    with pytest.raises(SSRFValidationError):
        validate_url_ssrf("https://admin:password@example.com")


def test_ssrf_rejects_internal_hostnames():
    """Verify localhost and cloud metadata domain names are blocked."""
    internal_hosts = [
        "http://localhost",
        "http://localhost:8080",
        "http://metadata.google.internal",
        "http://instance-data",
        "http://test.local",
        "http://server.internal",
    ]
    for url in internal_hosts:
        with pytest.raises((SSRFValidationError, InvalidURLError)):
            validate_url_ssrf(url)


def test_ssrf_rejects_direct_private_ips():
    """Verify direct IP addresses in URLs targeting private ranges are rejected."""
    private_urls = [
        "http://127.0.0.1",
        "http://127.0.0.1:4000",
        "http://10.0.0.1",
        "http://192.168.1.1",
        "http://169.254.169.254/latest/meta-data/",
        "http://[::1]",
        "http://[::ffff:127.0.0.1]",
        "http://[::ffff:169.254.169.254]",
    ]
    for url in private_urls:
        with pytest.raises(SSRFValidationError):
            validate_url_ssrf(url)


def test_ssrf_rejects_weird_ports():
    """Verify unusual ports (e.g. 22 SSH, 25 SMTP, 3306 MySQL) are rejected."""
    weird_ports = [
        "http://example.com:22",
        "http://example.com:25",
        "http://example.com:3306",
        "http://example.com:6379",
    ]
    for url in weird_ports:
        with pytest.raises(SSRFValidationError):
            validate_url_ssrf(url)


# ==============================================================================
# 2. Extractor & Parsing Tests
# ==============================================================================

def test_html_parsing_extracts_structured_data():
    sample_html = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <title>Acme Cloud Services - Scalable Enterprise Solutions</title>
        <meta name="description" content="Acme Cloud provides mission-critical cloud infrastructure and managed services.">
        <meta name="keywords" content="cloud, enterprise, devops, kubernetes">
        <meta property="og:title" content="Acme Cloud Services">
        <meta property="og:description" content="Mission-critical cloud solutions.">
        <script type="application/ld+json">
        {
            "@context": "https://schema.org",
            "@type": "Organization",
            "name": "Acme Cloud",
            "url": "https://acmecloud.com"
        }
        </script>
    </head>
    <body>
        <header>
            <nav>
                <a href="/about">About Us</a>
                <a href="/services">Services</a>
                <a href="/pricing">Pricing</a>
            </nav>
        </header>
        <main>
            <h1>Modern Cloud Infrastructure</h1>
            <h2>Automated DevOps Tooling</h2>
            <p>Deploy your workloads globally with 99.999% uptime SLAs and zero manual configuration.</p>
            <div class="service-card">
                <h3>Managed Kubernetes</h3>
                <p>Fully automated multi-region Kubernetes clusters with instant provisioning and autoscaling.</p>
            </div>
        </main>
        <footer>
            <p>&copy; 2026 Acme Cloud, Inc. All rights reserved.</p>
        </footer>
    </body>
    </html>
    """
    parsed = website_extractor.parse_html_content(sample_html, "https://acmecloud.com")

    assert "Acme Cloud" in parsed["title"]
    assert "mission-critical" in parsed["meta_description"].lower()
    assert len(parsed["headings"]) >= 2
    assert any(h["text"] == "Modern Cloud Infrastructure" for h in parsed["headings"])
    assert len(parsed["json_ld"]) == 1
    assert parsed["json_ld"][0]["name"] == "Acme Cloud"
    assert len(parsed["nav_links"]) >= 2
    assert "Deploy your workloads" in parsed["body_text"]


def test_html_parsing_rejects_empty_page():
    empty_html = "<html><body>   </body></html>"
    with pytest.raises(ExtractionError) as exc_info:
        website_extractor.parse_html_content(empty_html, "https://empty-example.com")
    assert exc_info.value.code == "EMPTY_OR_JS_ONLY_PAGE"


# ==============================================================================
# 3. Competitor Service & Normalization Tests
# ==============================================================================

def test_competitor_service_normalizes_counts():
    raw_input = {
        "analysis": {
            "competitor_analysis": {
                "competitors": [
                    {"name": "Comp 1", "website": "https://c1.com", "main_service": "Cloud", "target_market": "SMB", "key_strength": "Fast", "opportunity": "Better UI"}
                ]
            },
            "target_search_queries": [
                {"query": "best cloud tools", "platforms": ["Google", "InvalidPlatform"], "intent": "Commercial"}
            ],
            "top_services": [
                {"name": "S1", "description": "Cloud hosting", "target_industry": "Tech", "target_customer": "CTO", "main_benefit": "Speed"}
            ]
        }
    }
    normalized = competitor_service.sanitize_and_normalize(raw_input, "TestBrand", "Technology")

    analysis = normalized["analysis"]
    # Check minimum 3 competitors, all marked as ai_generated_suggestion
    assert len(analysis["competitor_analysis"]["competitors"]) >= 3
    for c in analysis["competitor_analysis"]["competitors"]:
        assert c["source"] == "ai_generated_suggestion"

    # Check exactly 5 target search queries
    assert len(analysis["target_search_queries"]) == 5
    for q in analysis["target_search_queries"]:
        assert "InvalidPlatform" not in q["platforms"]
        assert all(p in {"Google", "Facebook", "Instagram", "LinkedIn", "X"} for p in q["platforms"])

    # Check exactly 5 top services
    assert len(analysis["top_services"]) == 5
    for s in analysis["top_services"]:
        assert s["source"] in ("from_website", "inferred")


# ==============================================================================
# 4. FastAPI Integration Tests
# ==============================================================================

@pytest.mark.asyncio
async def test_health_endpoint():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/health")
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "healthy"
        assert "primary_model" in data


@pytest.mark.asyncio
async def test_root_endpoint():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/")
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "online"
        assert "/docs" in data["docs"]


@pytest.mark.asyncio
async def test_link_analysis_rejects_ssrf():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Request with private IP
        resp = await client.post("/link-analysis", json={"url": "http://127.0.0.1:8080"})
        assert resp.status_code == 400
        data = resp.json()
        assert data["success"] is False
        assert data["error"]["code"] == "SSRF_BLOCKED"


@pytest.mark.asyncio
async def test_link_analysis_rejects_invalid_url():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post("/link-analysis", json={"url": "not-a-url"})
        assert resp.status_code == 422
        data = resp.json()
        assert data["success"] is False
        assert data["error"]["code"] == "VALIDATION_ERROR"


@pytest.mark.asyncio
async def test_link_analysis_happy_path_and_cache(monkeypatch):
    """
    Mock website extraction to return controlled HTML and verify complete
    end-to-end response generation, Pydantic validation, and caching.
    """
    mock_extracted = {
        "normalized_url": "https://testbrand.example.com",
        "raw_title": "TestBrand AI Analytics",
        "raw_description": "Next generation AI analytics platform.",
        "summary_document": (
            "URL: https://testbrand.example.com\n"
            "Title: TestBrand AI Analytics\n"
            "Meta Description: Next generation AI analytics platform.\n"
            "Headings:\n- [H1] Enterprise AI Intelligence\n- [H2] Real-time Metrics\n"
            "Main Body Text: TestBrand provides deep predictive intelligence for modern SaaS teams."
        ),
        "token_estimate": 150,
    }

    async def mock_extract(url):
        return mock_extracted

    monkeypatch.setattr(website_extractor, "extract", mock_extract)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. First call (Uncached)
        resp1 = await client.post("/link-analysis", json={"url": "https://testbrand.example.com"})
        assert resp1.status_code == 200
        data1 = resp1.json()

        assert data1["success"] is True
        assert data1["website"] == "https://testbrand.example.com"
        assert "brand" in data1
        assert "analysis" in data1
        assert "meta" in data1
        assert data1["meta"]["cached"] is False

        # Validate five sections
        analysis = data1["analysis"]
        assert "competitor_analysis" in analysis
        assert "target_search_queries" in analysis
        assert "seo_improvements" in analysis
        assert "top_services" in analysis
        assert "target_audience" in analysis

        # Competitors rule check
        competitors = analysis["competitor_analysis"]["competitors"]
        assert len(competitors) >= 3
        for c in competitors:
            assert c["source"] == "ai_generated_suggestion"

        # Search queries rule check
        queries = analysis["target_search_queries"]
        assert len(queries) == 5

        # Top services rule check
        services = analysis["top_services"]
        assert len(services) == 5

        # Validate with Pydantic model directly
        validated_obj = LinkAnalysisResponse.model_validate(data1)
        assert validated_obj.success is True

        # 2. Second call (Should hit cache)
        resp2 = await client.post("/link-analysis", json={"url": "https://testbrand.example.com"})
        assert resp2.status_code == 200
        data2 = resp2.json()
        assert data2["meta"]["cached"] is True
