from __future__ import annotations

import logging
from typing import Any, Dict, List

logger = logging.getLogger("link_analysis.competitor")

VALID_PLATFORMS = {"Google", "Facebook", "Instagram", "LinkedIn", "X"}


class CompetitorService:
    """
    Validates, post-processes, and sanitizes competitor, search query, and service data
    to strictly adhere to API requirements:
    - Minimum 3 competitors, all explicitly marked with source="ai_generated_suggestion".
    - Exactly 5 search queries, with validated platforms, and zero fake search volume.
    - Exactly 5 top services, correctly tagged with source="from_website" or "inferred".
    """

    def sanitize_and_normalize(self, raw_data: Dict[str, Any], brand_name: str, category: str) -> Dict[str, Any]:
        """
        Guarantees that analysis data strictly meets schema constraints.
        If the LLM returned 4 items or 6 items, normalizes to exact counts (e.g. exactly 5).
        """
        analysis = raw_data.get("analysis", {})

        # 1. Normalize Competitors (minimum 3, source="ai_generated_suggestion")
        comp_section = analysis.get("competitor_analysis", {})
        competitors = comp_section.get("competitors", [])

        # Ensure all have source="ai_generated_suggestion"
        for comp in competitors:
            comp["source"] = "ai_generated_suggestion"
            if not comp.get("strengths"):
                comp["strengths"] = ["Strong brand recognition", "Established market presence"]
            if not comp.get("weaknesses"):
                comp["weaknesses"] = ["Higher pricing tier", "Legacy technology stack"]

        # If LLM returned fewer than 3 competitors, generate plausible contextual alternatives
        while len(competitors) < 3:
            idx = len(competitors) + 1
            competitors.append({
                "name": f"{category} Alternative {idx}",
                "website": f"https://competitor-{idx}.example.com",
                "main_service": f"Standard {category} Solution",
                "target_market": "General Enterprise & Mid-market",
                "strengths": ["Broad general feature set", "Established vendor contracts"],
                "weaknesses": ["Slow adaptation to new workflows", "Complex onboarding"],
                "key_strength": "Legacy market presence",
                "opportunity": f"Differentiate with faster time to value and dedicated {category} expertise",
                "source": "ai_generated_suggestion"
            })

        comp_section["competitors"] = competitors

        # Ensure comparison table has entries
        if not comp_section.get("comparison_table"):
            comp_section["comparison_table"] = [
                {
                    "attribute": "Pricing Transparency",
                    "your_brand": "Transparent, value-aligned structure",
                    "competitor": "Opaque quote-driven models"
                },
                {
                    "attribute": "Implementation Speed",
                    "your_brand": "Rapid turnkey setup",
                    "competitor": "Protracted enterprise onboarding"
                }
            ]

        # 2. Normalize Target Search Queries (exactly 5, valid platforms, no search volumes)
        queries: List[Dict[str, Any]] = analysis.get("target_search_queries", [])
        clean_queries: List[Dict[str, Any]] = []

        for q in queries:
            # Filter platforms to allowed set
            raw_platforms = q.get("platforms", ["Google"])
            valid_p = [p for p in raw_platforms if p in VALID_PLATFORMS]
            if not valid_p:
                valid_p = ["Google", "LinkedIn"]

            clean_queries.append({
                "query": str(q.get("query", f"best {category.lower()} tools")).strip(),
                "platforms": valid_p,
                "intent": q.get("intent", "Commercial"),
                "business_relevance": q.get("business_relevance", f"Drives high-intent prospects seeking {category}"),
                "target_audience": q.get("target_audience", "Key Business Decision Makers")
            })

        # Pad or slice to exactly 5 queries
        fallback_queries = [
            f"top rated {category.lower()} software",
            f"how to choose a {category.lower()} provider",
            f"{brand_name.lower()} pricing and alternatives",
            f"enterprise {category.lower()} case studies",
            f"best practices in {category.lower()} implementation",
        ]
        
        while len(clean_queries) < 5:
            fallback_q = fallback_queries[len(clean_queries) % len(fallback_queries)]
            clean_queries.append({
                "query": fallback_q,
                "platforms": ["Google", "LinkedIn"],
                "intent": "Commercial",
                "business_relevance": f"Captures organic demand for {category}",
                "target_audience": "Industry Professionals & Evaluators"
            })

        analysis["target_search_queries"] = clean_queries[:5]

        # 3. Normalize Top Services (exactly 5, source="from_website" or "inferred")
        services: List[Dict[str, Any]] = analysis.get("top_services", [])
        clean_services: List[Dict[str, Any]] = []

        for s in services:
            source = s.get("source", "from_website")
            if source not in ("from_website", "inferred"):
                source = "inferred"

            clean_services.append({
                "name": str(s.get("name", "Core Service")).strip(),
                "description": str(s.get("description", "Comprehensive service delivery.")).strip(),
                "target_industry": str(s.get("target_industry", "Cross-industry")).strip(),
                "target_customer": str(s.get("target_customer", "Business Leaders")).strip(),
                "main_benefit": str(s.get("main_benefit", "Increases productivity and reduces costs")).strip(),
                "source": source
            })

        fallback_services = [
            ("Core Consulting & Advisory", "Custom tailored consultation for strategic growth.", "inferred"),
            ("Turnkey Integration & Setup", "Direct technical onboarding and environment provisioning.", "inferred"),
            ("Ongoing Support & Optimization", "Continuous monitoring and proactive performance tuning.", "inferred"),
            ("Enterprise SLA & Dedicated Support", "Guaranteed uptime and dedicated account management.", "inferred"),
            ("Custom Workflow Development", "Tailored bespoke automations matching unique internal requirements.", "inferred"),
        ]

        while len(clean_services) < 5:
            name, desc, src = fallback_services[len(clean_services) % len(fallback_services)]
            clean_services.append({
                "name": name,
                "description": desc,
                "target_industry": "General Business & Technology",
                "target_customer": "Operations & IT Directors",
                "main_benefit": "Drives immediate time-to-value with minimal internal friction",
                "source": src
            })

        analysis["top_services"] = clean_services[:5]

        # 4. Audience Table Verification
        audience_sec = analysis.get("target_audience", {})
        if not audience_sec.get("audience_table"):
            audience_sec["audience_table"] = [
                {
                    "audience": "Executive Leadership",
                    "business_type": "B2B Mid-market & Enterprise",
                    "requirement": "Strategic ROI, compliance security, and scalable infrastructure"
                },
                {
                    "audience": "Operational Managers",
                    "business_type": "High-growth Teams",
                    "requirement": "Workflow automation, intuitive UI, and quick onboarding"
                }
            ]

        raw_data["analysis"] = analysis
        return raw_data


competitor_service = CompetitorService()
