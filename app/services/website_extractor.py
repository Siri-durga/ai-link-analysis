from __future__ import annotations

import asyncio
import json
import re
from typing import Dict, Any, List, Optional
from urllib.parse import urljoin, urlparse

import httpx
from bs4 import BeautifulSoup

from app.config import settings
from app.utils.validators import validate_url_ssrf, SSRFValidationError, InvalidURLError


class ExtractionError(Exception):
    def __init__(self, code: str, message: str, status_code: int = 400, details: Any = None):
        super().__init__(message)
        self.code = code
        self.message = message
        self.status_code = status_code
        self.details = details


USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/124.0.0.0 Safari/537.36 (compatible; AILinkAnalysisBot/1.0)"
)

DEFAULT_HEADERS = {
    "User-Agent": USER_AGENT,
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept-Encoding": "gzip, deflate",
    "DNT": "1",
    "Connection": "keep-alive",
}


def clean_text(text: str) -> str:
    """Collapses consecutive whitespace and trims string."""
    if not text:
        return ""
    return re.sub(r"\s+", " ", text).strip()


def estimate_tokens(text: str) -> int:
    """Rough estimation of token count (~4 characters per token)."""
    return len(text) // 4


class WebsiteExtractor:
    def __init__(self):
        self.timeout = settings.REQUEST_TIMEOUT_SECONDS
        self.max_bytes = settings.MAX_CONTENT_LENGTH_BYTES
        self.max_redirects = settings.MAX_REDIRECT_HOPS
        self.max_extra_pages = settings.MAX_EXTRA_PAGES
        self.token_budget = settings.TOKEN_BUDGET

    async def fetch_url_html(self, target_url: str) -> tuple[str, str]:
        """
        Fetches HTML from URL with manual hop-by-hop redirect following and SSRF validation.
        Returns:
            tuple[final_url, html_content]
        """
        current_url = target_url
        redirect_count = 0

        async with httpx.AsyncClient(
            verify=True,
            timeout=self.timeout,
            follow_redirects=False,
            headers=DEFAULT_HEADERS
        ) as client:
            while True:
                # Validate current hop against SSRF
                try:
                    current_url, _ = validate_url_ssrf(current_url)
                except SSRFValidationError as e:
                    raise ExtractionError("SSRF_BLOCKED", f"SSRF protection blocked URL: {e}", status_code=400)
                except InvalidURLError as e:
                    raise ExtractionError("INVALID_URL", f"Invalid target URL: {e}", status_code=422)

                try:
                    response = await client.get(current_url)
                except httpx.TimeoutException:
                    raise ExtractionError("FETCH_TIMEOUT", f"Request timed out connecting to {current_url}", status_code=504)
                except httpx.ConnectError as e:
                    raise ExtractionError("DNS_OR_CONNECT_FAILURE", f"Failed to connect to host: {e}", status_code=502)
                except httpx.RequestError as e:
                    raise ExtractionError("FETCH_FAILED", f"Network request error: {e}", status_code=502)

                # Check for redirects
                if response.status_code in (301, 302, 303, 307, 308):
                    redirect_count += 1
                    if redirect_count > self.max_redirects:
                        raise ExtractionError("TOO_MANY_REDIRECTS", f"Exceeded maximum redirects ({self.max_redirects})", status_code=400)

                    location = response.headers.get("location")
                    if not location:
                        raise ExtractionError("INVALID_REDIRECT", "Redirect response missing Location header", status_code=502)

                    current_url = urljoin(str(response.url), location)
                    continue

                # Check status code
                if response.status_code == 401 or response.status_code == 403:
                    raise ExtractionError(
                        "BOT_BLOCKED_OR_FORBIDDEN",
                        f"Website returned HTTP {response.status_code}. Access is forbidden or bot-protected (Cloudflare/Akamai).",
                        status_code=403
                    )
                elif response.status_code == 404:
                    raise ExtractionError("NOT_FOUND", f"Website page not found (HTTP 404).", status_code=404)
                elif response.status_code >= 500:
                    raise ExtractionError("UPSTREAM_SERVER_ERROR", f"Target server returned HTTP {response.status_code}.", status_code=502)
                elif response.status_code >= 400:
                    raise ExtractionError("CLIENT_ERROR", f"Target server returned HTTP {response.status_code}.", status_code=400)

                # Verify Content-Type
                content_type = response.headers.get("content-type", "").lower()
                if "text/html" not in content_type and "application/xhtml+xml" not in content_type:
                    raise ExtractionError(
                        "NON_HTML_CONTENT",
                        f"Target URL returned non-HTML content type: '{content_type}'",
                        status_code=422
                    )

                # Check response body size
                content_bytes = response.content
                if len(content_bytes) > self.max_bytes:
                    raise ExtractionError(
                        "CONTENT_TOO_LARGE",
                        f"Response content size ({len(content_bytes)} bytes) exceeds limit ({self.max_bytes} bytes).",
                        status_code=413
                    )

                # Decode HTML with fallback
                try:
                    html_text = response.text
                except Exception:
                    html_text = content_bytes.decode("utf-8", errors="replace")

                return str(response.url), html_text

    def parse_html_content(self, html: str, base_url: str) -> Dict[str, Any]:
        """
        Extracts structured semantic content from the raw HTML.
        Strips script, style, svg, noscript, and iframe tags.
        """
        try:
            soup = BeautifulSoup(html, "lxml")
        except Exception:
            soup = BeautifulSoup(html, "html.parser")

        # 1. Extract JSON-LD metadata before stripping scripts
        json_ld_data: List[Any] = []
        for script_tag in soup.find_all("script", type="application/ld+json"):
            try:
                if script_tag.string:
                    data = json.loads(script_tag.string.strip())
                    json_ld_data.append(data)
            except Exception:
                continue

        # 2. Extract meta tags
        title = ""
        if soup.title and soup.title.string:
            title = clean_text(soup.title.string)

        meta_description = ""
        meta_desc_tag = soup.find("meta", attrs={"name": re.compile(r"^description$", re.I)}) or \
                        soup.find("meta", attrs={"property": re.compile(r"^og:description$", re.I)})
        if meta_desc_tag and meta_desc_tag.get("content"):
            meta_description = clean_text(meta_desc_tag["content"])

        meta_keywords = ""
        keywords_tag = soup.find("meta", attrs={"name": re.compile(r"^keywords$", re.I)})
        if keywords_tag and keywords_tag.get("content"):
            meta_keywords = clean_text(keywords_tag["content"])

        og_tags: Dict[str, str] = {}
        for tag in soup.find_all("meta", attrs={"property": re.compile(r"^og:", re.I)}):
            prop = tag.get("property", "").lower()
            val = tag.get("content", "")
            if prop and val:
                og_tags[prop] = clean_text(val)

        # 3. Extract navigation links
        nav_links: List[Dict[str, str]] = []
        base_domain = urlparse(base_url).netloc.lower()
        subpage_candidates: List[str] = []

        for nav in soup.find_all(["nav", "header"]):
            for a in nav.find_all("a", href=True):
                anchor_text = clean_text(a.get_text())
                raw_href = a["href"].strip()
                if not raw_href or raw_href.startswith("#") or raw_href.startswith("javascript:"):
                    continue
                full_href = urljoin(base_url, raw_href)
                parsed_href = urlparse(full_href)

                if anchor_text and len(anchor_text) < 50:
                    nav_links.append({"text": anchor_text, "url": full_href})

                # Check if it might be an About or Services page on same domain
                if parsed_href.netloc.lower() == base_domain:
                    path_lower = parsed_href.path.lower()
                    if any(key in path_lower for key in ("about", "service", "product", "solution", "feature", "pricing")):
                        if full_href not in subpage_candidates and full_href != base_url:
                            subpage_candidates.append(full_href)

        # 4. Extract Headings (H1, H2, H3)
        headings: List[Dict[str, str]] = []
        for level in ("h1", "h2", "h3"):
            for h in soup.find_all(level):
                text = clean_text(h.get_text())
                if text and len(text) > 2:
                    headings.append({"level": level.upper(), "text": text})

        # 5. Extract Services / Products-like sections
        service_sections: List[str] = []
        for section in soup.find_all(["section", "div"], attrs={"class": re.compile(r"(service|product|feature|solution|pricing|offer)", re.I)}):
            text = clean_text(section.get_text(separator=" "))
            if 30 < len(text) < 1500:
                service_sections.append(text)

        # 6. Extract Footer text
        footer_text = ""
        footer = soup.find("footer")
        if footer:
            footer_text = clean_text(footer.get_text(separator=" "))

        # 7. Strip unwanted tags to isolate clean body text
        for tag in soup(["script", "style", "svg", "noscript", "iframe", "nav", "header", "footer"]):
            tag.decompose()

        main_element = soup.find("main") or soup.find("article") or soup.find("body")
        raw_body_text = main_element.get_text(separator=" ") if main_element else ""
        body_text = clean_text(raw_body_text)

        # Deduplicate headings & sections
        unique_headings = []
        seen_headings = set()
        for h in headings:
            h_key = f"{h['level']}:{h['text'].lower()}"
            if h_key not in seen_headings:
                seen_headings.add(h_key)
                unique_headings.append(h)

        unique_services = list(dict.fromkeys(service_sections))[:6]
        unique_nav = list({item['text'].lower(): item for item in nav_links}.values())[:15]

        # Check for empty / JS-only page
        if len(body_text) < 40 and not unique_headings and not title:
            raise ExtractionError(
                "EMPTY_OR_JS_ONLY_PAGE",
                "Website returned minimal text. It may require JavaScript rendering or is blocked by an anti-bot challenge.",
                status_code=422
            )

        return {
            "title": title,
            "meta_description": meta_description,
            "meta_keywords": meta_keywords,
            "og_tags": og_tags,
            "headings": unique_headings[:25],
            "nav_links": unique_nav,
            "body_text": body_text,
            "footer_text": footer_text[:1000],
            "service_sections": unique_services,
            "json_ld": json_ld_data[:3],
            "subpage_candidates": subpage_candidates[:self.max_extra_pages],
        }

    async def fetch_extra_page_text(self, url: str) -> Optional[str]:
        """Optionally fetches text from 1-2 key subpages (about/services) with safety checks."""
        try:
            _, html = await self.fetch_url_html(url)
            soup = BeautifulSoup(html, "lxml" if "lxml" in html else "html.parser")
            for tag in soup(["script", "style", "svg", "noscript", "nav", "header", "footer"]):
                tag.decompose()
            text = clean_text(soup.get_text(separator=" "))
            return text[:2000] if len(text) > 50 else None
        except Exception:
            return None

    async def extract(self, url: str) -> Dict[str, Any]:
        """
        Full extraction pipeline:
        1. Fetch primary HTML with SSRF & safety checks.
        2. Parse structured data.
        3. Optionally crawl 1-2 subpages.
        4. Truncate to token budget (~6-8k tokens).
        """
        final_url, html = await self.fetch_url_html(url)
        parsed = self.parse_html_content(html, final_url)

        # Optionally fetch extra same-domain subpages (about / services)
        extra_content = []
        if parsed.get("subpage_candidates"):
            tasks = [self.fetch_extra_page_text(sub_url) for sub_url in parsed["subpage_candidates"]]
            results = await asyncio.gather(*tasks, return_exceptions=True)
            for sub_url, res in zip(parsed["subpage_candidates"], results):
                if isinstance(res, str) and res:
                    extra_content.append(f"--- Subpage: {sub_url} ---\n{res}")

        # Construct structured content document for LLM
        headings_formatted = "\n".join([f"- [{h['level']}] {h['text']}" for h in parsed["headings"]])
        nav_formatted = ", ".join([f"{item['text']} ({item['url']})" for item in parsed["nav_links"]])
        services_formatted = "\n".join([f"* {s}" for s in parsed["service_sections"]])
        json_ld_str = json.dumps(parsed["json_ld"], ensure_ascii=False) if parsed["json_ld"] else ""
        subpages_str = "\n\n".join(extra_content)

        summary_document = (
            f"URL: {final_url}\n"
            f"Title: {parsed['title']}\n"
            f"Meta Description: {parsed['meta_description']}\n"
            f"Meta Keywords: {parsed['meta_keywords']}\n"
            f"OG Tags: {json.dumps(parsed['og_tags'])}\n\n"
            f"Headings:\n{headings_formatted}\n\n"
            f"Navigation Links:\n{nav_formatted}\n\n"
            f"Identified Service/Feature Sections:\n{services_formatted}\n\n"
            f"JSON-LD Structured Data:\n{json_ld_str}\n\n"
            f"Subpages Content:\n{subpages_str}\n\n"
            f"Main Body Text:\n{parsed['body_text']}\n\n"
            f"Footer Text:\n{parsed['footer_text']}"
        )

        # Token budget enforcement: ~4 chars per token -> ~28,000 chars for 7,000 tokens
        max_chars = self.token_budget * 4
        if len(summary_document) > max_chars:
            summary_document = summary_document[:max_chars] + "\n...[truncated for token budget]..."

        return {
            "normalized_url": final_url,
            "raw_title": parsed["title"],
            "raw_description": parsed["meta_description"],
            "summary_document": summary_document,
            "token_estimate": estimate_tokens(summary_document),
        }


# Singleton instance
website_extractor = WebsiteExtractor()
