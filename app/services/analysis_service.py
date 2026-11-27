from __future__ import annotations

import json
import logging
import time
from typing import Any, Dict, Optional, Tuple

from app.config import settings
from app.schemas import (
    LinkAnalysisResponse,
    BrandInfo,
    AnalysisContent,
    MetaInfo,
)
from app.services.website_extractor import website_extractor, ExtractionError
from app.services.llm_service import llm_service, LLMError
from app.services.competitor_service import competitor_service

logger = logging.getLogger("link_analysis.analysis")


SYSTEM_PROMPT = """You are a Senior Strategic Market Intelligence & Technical SEO Director.
Your task is to analyze the provided extracted website content and produce an exhaustive, high-fidelity competitive intelligence report and SEO audit.

CRITICAL INSTRUCTIONS:
1. Ground your analysis strictly in the provided website content (services, text, headings, meta tags, and structured data). NEVER generate generic placeholder responses.
2. In the competitor analysis, identify at least 3 genuine direct or category competitors. ALL competitors MUST have "source": "ai_generated_suggestion".
3. For target_search_queries, provide EXACTLY 5 high-intent search queries. NEVER invent search volume numbers or fake ranking numbers. Focus on query, platforms, intent, and business relevance.
4. For top_services, provide EXACTLY 5 services. Categorize each service's source as "from_website" (if explicitly stated) or "inferred" (if deduced from context/positioning).
5. Output MUST be valid, parseable JSON conforming strictly to the requested schema with no markdown wrapping outside."""


class SimpleTTLCache:
    """Lightweight in-memory TTL cache keyed by normalized URL."""
    def __init__(self, ttl_seconds: int = 3600):
        self.ttl = ttl_seconds
        self._store: Dict[str, Tuple[float, Dict[str, Any]]] = {}

    def get(self, key: str) -> Optional[Dict[str, Any]]:
        if key in self._store:
            timestamp, data = self._store[key]
            if time.time() - timestamp < self.ttl:
                return data
            else:
                del self._store[key]
        return None

    def set(self, key: str, value: Dict[str, Any]):
        self._store[key] = (time.time(), value)

    def clear(self):
        self._store.clear()


class AnalysisService:
    def __init__(self):
        self.cache = SimpleTTLCache(ttl_seconds=settings.CACHE_TTL_SECONDS)

    def _build_prompt(self, extracted: Dict[str, Any]) -> str:
        url = extracted["normalized_url"]
        content = extracted["summary_document"]

        prompt = f"""Analyze the following website and return a single valid JSON object.

TARGET WEBSITE DETAILS:
{content}

OUTPUT JSON SCHEMA:
{{
  "brand": {{
    "name": "Identified brand name",
    "category": "Primary business category / sector",
    "summary": "1-2 sentence executive brand summary"
  }},
  "analysis": {{
    "competitor_analysis": {{
      "brand_overview": "Comprehensive overview of brand positioning",
      "business_category": "Primary category",
      "main_products_services": ["Service 1", "Service 2"],
      "competitors": [
        {{
          "name": "Competitor Name",
          "website": "https://competitor.com",
          "main_service": "Core competitor offering",
          "target_market": "Target demographic/market",
          "strengths": ["Strength 1", "Strength 2"],
          "weaknesses": ["Weakness 1", "Weakness 2"],
          "key_strength": "Standout capability",
          "opportunity": "Actionable opening to outcompete",
          "source": "ai_generated_suggestion"
        }}
      ],
      "comparison_table": [
        {{
          "attribute": "Pricing / Technology / Time to Value",
          "your_brand": "Brand's stance",
          "competitor": "Competitor standard"
        }}
      ],
      "brand_competitive_advantages": ["Advantage 1", "Advantage 2"],
      "positioning_opportunities": ["Opportunity 1", "Opportunity 2"],
      "strengths": ["Strength 1"],
      "opportunities": ["Opportunity 1"]
    }},
    "target_search_queries": [
      {{
        "query": "exact search query without invented volumes",
        "platforms": ["Google", "LinkedIn"],
        "intent": "Informational / Commercial / Transactional",
        "business_relevance": "Why this matters",
        "target_audience": "Audience persona"
      }}
    ],
    "seo_improvements": {{
      "primary_keyword": "single target keyword",
      "secondary_keywords": ["keyword 1", "keyword 2"],
      "long_tail_keywords": ["long tail 1", "long tail 2"],
      "business_keywords": ["business keyword 1"],
      "recommended_title": "Optimized Page Title Tag",
      "title_structure_notes": "Rationale for keyword placement",
      "meta_description": "Compelling meta description under 160 characters",
      "supporting_content": [
        {{
          "type": "service landing page",
          "title": "Content Title",
          "reason": "Strategic SEO reason"
        }}
      ]
    }},
    "top_services": [
      {{
        "name": "Service Name",
        "description": "Clear service description",
        "target_industry": "Target Industry",
        "target_customer": "Ideal Customer Persona",
        "main_benefit": "Key customer outcome",
        "source": "from_website"
      }}
    ],
    "target_audience": {{
      "primary_audience": ["Persona 1"],
      "secondary_audience": ["Persona 2"],
      "industries": ["Industry 1", "Industry 2"],
      "business_types": ["B2B SaaS", "Enterprise"],
      "customer_profiles": ["Profile description"],
      "geographic_focus": "Target regions",
      "customer_needs": ["Core pain point 1"],
      "customer_interests": ["Affinity 1"],
      "recommended_marketing_segments": ["Segment 1"],
      "audience_table": [
        {{
          "audience": "Segment",
          "business_type": "Company Type",
          "requirement": "Core expectation"
        }}
      ]
    }}
  }}
}}

Remember: exactly 5 target_search_queries (NO invented search volumes), minimum 3 competitors (all marked 'ai_generated_suggestion'), and exactly 5 top_services (marked 'from_website' or 'inferred')."""
        return prompt

    async def analyze_url(self, raw_url: str) -> LinkAnalysisResponse:
        start_time = time.perf_counter()

        # Step 1: Website Extraction & SSRF Validation
        extracted = await website_extractor.extract(raw_url)
        normalized_url = extracted["normalized_url"]

        # Step 2: Cache Check
        cached_result = self.cache.get(normalized_url)
        if cached_result:
            logger.info("Serving analysis from cache for: %s", normalized_url)
            total_latency = int((time.perf_counter() - start_time) * 1000)
            cached_result["meta"]["cached"] = True
            cached_result["meta"]["total_latency_ms"] = total_latency
            return LinkAnalysisResponse.model_validate(cached_result)

        # Step 3: Build Prompt and Call LLM
        prompt = self._build_prompt(extracted)
        llm_raw_data, model_name, in_tokens, out_tokens, llm_latency = await llm_service.generate_analysis(
            prompt, SYSTEM_PROMPT
        )

        # Step 4: Competitor & Service Normalization
        brand_data = llm_raw_data.get("brand", {})
        brand_name = brand_data.get("name", extracted.get("raw_title") or "Target Brand")
        category = brand_data.get("category", "General Business")

        sanitized_data = competitor_service.sanitize_and_normalize(llm_raw_data, brand_name, category)

        # Step 5: Pydantic Validation & Fallback Repair
        try:
            brand_obj = BrandInfo.model_validate(sanitized_data.get("brand", {}))
            analysis_obj = AnalysisContent.model_validate(sanitized_data.get("analysis", {}))
        except Exception as val_err:
            logger.warning("Pydantic validation warning: %s. Performing automated schema alignment.", val_err)
            # Re-run deep normalization to guarantee exact conformity
            sanitized_data = competitor_service.sanitize_and_normalize(sanitized_data, brand_name, category)
            brand_obj = BrandInfo.model_validate(sanitized_data.get("brand", {}))
            analysis_obj = AnalysisContent.model_validate(sanitized_data.get("analysis", {}))

        total_latency = int((time.perf_counter() - start_time) * 1000)

        meta_obj = MetaInfo(
            model=model_name,
            llm_latency_ms=llm_latency,
            total_latency_ms=total_latency,
            input_tokens=in_tokens,
            output_tokens=out_tokens,
            cached=False,
            disclaimer="Competitors are AI-generated suggestions, not verified research. No search-volume data is provided."
        )

        response = LinkAnalysisResponse(
            success=True,
            website=normalized_url,
            brand=brand_obj,
            analysis=analysis_obj,
            meta=meta_obj,
        )

        # Cache valid response
        self.cache.set(normalized_url, response.model_dump())

        return response


analysis_service = AnalysisService()
