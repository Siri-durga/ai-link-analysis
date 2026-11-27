from __future__ import annotations

import asyncio
import json
import logging
import time
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, Tuple

import httpx

from app.config import settings

logger = logging.getLogger("link_analysis.llm")


class LLMError(Exception):
    def __init__(self, message: str, code: str = "LLM_FAILED", status_code: int = 502):
        super().__init__(message)
        self.code = code
        self.status_code = status_code


class BaseLLMProvider(ABC):
    @abstractmethod
    async def generate_json(
        self,
        prompt: str,
        system_instruction: str,
        model_name: str,
    ) -> Tuple[Dict[str, Any], int, int, int]:
        """
        Executes prompt and returns:
        (parsed_json, input_tokens, output_tokens, latency_ms)
        """
        pass


class GeminiProvider(BaseLLMProvider):
    """
    Direct asynchronous HTTP client for Google Gemini REST API.
    Supports native JSON responseMimeType, exponential backoff, and robust error handling.
    """
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or settings.GEMINI_API_KEY
        self.base_url = "https://generativelanguage.googleapis.com/v1beta/models"

    async def generate_json(
        self,
        prompt: str,
        system_instruction: str,
        model_name: str,
    ) -> Tuple[Dict[str, Any], int, int, int]:
        if not self.api_key:
            raise LLMError(
                "Gemini API key is not configured. Please set GEMINI_API_KEY in your .env file.",
                code="AUTH_ERROR",
                status_code=500
            )

        url = f"{self.base_url}/{model_name}:generateContent?key={self.api_key}"
        headers = {"Content-Type": "application/json"}
        payload = {
            "systemInstruction": {
                "parts": [{"text": system_instruction}]
            },
            "contents": [
                {"role": "user", "parts": [{"text": prompt}]}
            ],
            "generationConfig": {
                "temperature": 0.2,
                "responseMimeType": "application/json"
            }
        }

        start_time = time.perf_counter()
        retries = 3
        backoff = 1.5

        async with httpx.AsyncClient(timeout=45.0) as client:
            for attempt in range(1, retries + 1):
                try:
                    resp = await client.post(url, headers=headers, json=payload)
                    latency_ms = int((time.perf_counter() - start_time) * 1000)

                    if resp.status_code == 200:
                        data = resp.json()
                        candidates = data.get("candidates", [])
                        if not candidates:
                            raise LLMError("Gemini returned empty candidate list.", code="EMPTY_RESPONSE")
                        
                        candidate = candidates[0]
                        finish_reason = candidate.get("finishReason", "")
                        if finish_reason in ("SAFETY", "RECITATION"):
                            raise LLMError(f"Gemini generation stopped due to: {finish_reason}", code="SAFETY_BLOCKED")

                        parts = candidate.get("content", {}).get("parts", [])
                        if not parts:
                            raise LLMError("Gemini response missing content parts.", code="EMPTY_CONTENT")

                        raw_text = parts[0].get("text", "").strip()
                        # Clean possible code markdown wrapper (```json ... ```)
                        if raw_text.startswith("```"):
                            raw_text = raw_text.strip("`")
                            if raw_text.lower().startswith("json"):
                                raw_text = raw_text[4:].strip()

                        parsed = json.loads(raw_text)

                        usage = data.get("usageMetadata", {})
                        input_tokens = usage.get("promptTokenCount", len(prompt) // 4)
                        output_tokens = usage.get("candidatesTokenCount", len(raw_text) // 4)

                        return parsed, input_tokens, output_tokens, latency_ms

                    elif resp.status_code in (429, 503, 504):
                        logger.warning("Gemini API rate limit or transient error %s on attempt %d: %s", resp.status_code, attempt, resp.text)
                        if attempt == retries:
                            raise LLMError(f"Gemini API rate limit or upstream failure ({resp.status_code}): {resp.text}", code="RATE_LIMIT_EXCEEDED", status_code=504)
                        await asyncio.sleep(backoff)
                        backoff *= 2
                    elif resp.status_code == 400:
                        raise LLMError(f"Gemini API bad request (400): {resp.text}", code="BAD_REQUEST", status_code=400)
                    elif resp.status_code == 403:
                        raise LLMError(f"Gemini API authentication failed (403). Check API key: {resp.text}", code="AUTH_ERROR", status_code=403)
                    else:
                        raise LLMError(f"Gemini API returned error {resp.status_code}: {resp.text}", code="API_ERROR", status_code=502)

                except httpx.TimeoutException:
                    logger.warning("Gemini API request timeout on attempt %d", attempt)
                    if attempt == retries:
                        raise LLMError("Gemini API request timed out after multiple retries.", code="LLM_TIMEOUT", status_code=504)
                    await asyncio.sleep(backoff)
                    backoff *= 2
                except json.JSONDecodeError as e:
                    logger.warning("Failed to decode JSON from Gemini output: %s", e)
                    raise LLMError(f"Model returned invalid JSON: {e}", code="MALFORMED_OUTPUT")
                except httpx.RequestError as e:
                    logger.warning("Network error calling Gemini: %s", e)
                    if attempt == retries:
                        raise LLMError(f"Network error calling Gemini: {e}", code="NETWORK_ERROR", status_code=502)
                    await asyncio.sleep(backoff)
                    backoff *= 2

        raise LLMError("Failed to generate response after retries.", code="LLM_EXHAUSTED")


class MockLLMProvider(BaseLLMProvider):
    """
    Deterministic Mock LLM provider for unit tests, offline development,
    and when live API keys are not supplied. Generates contextual data based on website summary.
    """
    async def generate_json(
        self,
        prompt: str,
        system_instruction: str,
        model_name: str,
    ) -> Tuple[Dict[str, Any], int, int, int]:
        # Extract website domain or name hint from prompt
        brand_name = "Target Brand"
        category = "Technology & Digital Services"
        
        for line in prompt.splitlines():
            if line.startswith("URL:"):
                raw_domain = line.replace("URL:", "").strip().split("/")[2] if "/" in line else "example.com"
                brand_name = raw_domain.replace("www.", "").split(".")[0].capitalize()
            elif line.startswith("Title:") and line.replace("Title:", "").strip():
                candidate = line.replace("Title:", "").strip().split("|")[0].split("-")[0].strip()
                if candidate:
                    brand_name = candidate

        mock_data = {
            "brand": {
                "name": brand_name,
                "category": category,
                "summary": f"{brand_name} is a leading provider in {category}, delivering innovative solutions to optimize workflows and scale operational impact."
            },
            "analysis": {
                "competitor_analysis": {
                    "brand_overview": f"{brand_name} delivers specialized services designed to simplify complexity and drive measurable performance outcomes.",
                    "business_category": category,
                    "main_products_services": [
                        f"{brand_name} Core Platform",
                        "Enterprise Integration Suite",
                        "Performance Analytics & Reporting",
                        "Automated Workflow Engine"
                    ],
                    "competitors": [
                        {
                            "name": f"{brand_name} Alpha Solutions",
                            "website": "https://alphasolutions-example.com",
                            "main_service": "Enterprise Cloud Architecture",
                            "target_market": "Fortune 500 Enterprises",
                            "strengths": ["Extensive enterprise customer base", "Global 24/7 support coverage"],
                            "weaknesses": ["Slow deployment velocity", "Higher total cost of ownership"],
                            "key_strength": "High brand trust in legacy industries",
                            "opportunity": "Undercut with agile self-serve onboarding and flexible pricing",
                            "source": "ai_generated_suggestion"
                        },
                        {
                            "name": "NovaMetrics Tech",
                            "website": "https://novametrics-example.io",
                            "main_service": "Self-Serve Digital Analytics",
                            "target_market": "High-growth startups and scale-ups",
                            "strengths": ["Modern intuitive UI", "Rapid 5-minute setup"],
                            "weaknesses": ["Limited custom enterprise reporting", "Basic API rate limits"],
                            "key_strength": "Product-led growth velocity",
                            "opportunity": "Win enterprise buyers requiring custom integrations and SLAs",
                            "source": "ai_generated_suggestion"
                        },
                        {
                            "name": "Apex Global Systems",
                            "website": "https://apexsystems-example.net",
                            "main_service": "Managed Infrastructure Consulting",
                            "target_market": "Mid-market corporations",
                            "strengths": ["High-touch professional services", "Long-term client retention"],
                            "weaknesses": ["Low software automation", "Labor-heavy delivery model"],
                            "key_strength": "Dedicated account management",
                            "opportunity": "Offer modern automated software alternative with lower overhead",
                            "source": "ai_generated_suggestion"
                        }
                    ],
                    "comparison_table": [
                        {
                            "attribute": "Pricing Model",
                            "your_brand": "Transparent tiered subscription with usage-based flexibility",
                            "competitor": "Annual high-minimum contracts with quote-only pricing"
                        },
                        {
                            "attribute": "Time to Value",
                            "your_brand": "Immediate self-service deployment with turnkey templates",
                            "competitor": "3-6 month professional services implementation"
                        },
                        {
                            "attribute": "Customizability",
                            "your_brand": "Modular API-first architecture with webhooks and SDKs",
                            "competitor": "Proprietary locked ecosystem"
                        }
                    ],
                    "brand_competitive_advantages": [
                        "Modern cloud-native developer experience",
                        "Lower total cost of ownership with faster ROI",
                        "Flexible modular integration architecture"
                    ],
                    "positioning_opportunities": [
                        "Position as the agile modern alternative to incumbent enterprise suites",
                        "Capture underserved mid-market companies needing high power without bureaucratic overhead"
                    ],
                    "strengths": [
                        "Lean architecture and fast execution speed",
                        "Clear transparent value proposition"
                    ],
                    "opportunities": [
                        "Expand partner marketplace integrations",
                        "Develop industry-specific vertical templates"
                    ]
                },
                "target_search_queries": [
                    {
                        "query": f"best {category.lower()} for scaling business",
                        "platforms": ["Google", "LinkedIn"],
                        "intent": "Commercial",
                        "business_relevance": "Captures high-intent decision makers evaluating software platforms",
                        "target_audience": "VP of Engineering, Operations Directors"
                    },
                    {
                        "query": f"{brand_name} alternatives and pricing comparison",
                        "platforms": ["Google", "X"],
                        "intent": "Commercial / Evaluation",
                        "business_relevance": "Addresses prospects comparing solutions near the bottom of the funnel",
                        "target_audience": "Procurement teams and Tech Leads"
                    },
                    {
                        "query": f"how to automate workflow efficiency in {category.lower()}",
                        "platforms": ["Google", "LinkedIn", "Facebook"],
                        "intent": "Informational",
                        "business_relevance": "Attracts top-of-funnel prospects experiencing operational bottlenecks",
                        "target_audience": "Operations Managers, Team Leads"
                    },
                    {
                        "query": f"enterprise {category.lower()} API integration guide",
                        "platforms": ["Google", "LinkedIn"],
                        "intent": "Technical / Commercial",
                        "business_relevance": "Engages architects evaluating technical feasibility and developer tooling",
                        "target_audience": "Software Architects, Senior Developers"
                    },
                    {
                        "query": f"top modern tools for modernizing {category.lower()}",
                        "platforms": ["Google", "LinkedIn", "Instagram"],
                        "intent": "Informational / Trend Exploration",
                        "business_relevance": "Builds brand awareness among modern tech enthusiasts and executives",
                        "target_audience": "Startup Founders, Digital Transformation Executives"
                    }
                ],
                "seo_improvements": {
                    "primary_keyword": f"{brand_name.lower()} {category.lower()} platform",
                    "secondary_keywords": [
                        f"best {category.lower()} solutions",
                        "automated operations platform",
                        "scalable cloud infrastructure tool",
                        "modern enterprise workflow software"
                    ],
                    "long_tail_keywords": [
                        f"how to choose the right {category.lower()} for fast growing teams",
                        f"best cloud platform for {brand_name.lower()} migration",
                        "automated integration platform with api first architecture"
                    ],
                    "business_keywords": [
                        f"{brand_name.lower()} pricing",
                        f"{brand_name.lower()} demo",
                        f"{brand_name.lower()} customer reviews",
                        f"{brand_name.lower()} vs competitors"
                    ],
                    "recommended_title": f"{brand_name} | Modern {category} Platform for High-Growth Teams",
                    "title_structure_notes": "Places high-volume brand anchor first, followed by primary capability descriptor and audience target.",
                    "meta_description": f"Accelerate your operations with {brand_name}. Explore our modern {category.lower()} platform built for high efficiency, seamless integration, and rapid ROI.",
                    "supporting_content": [
                        {
                            "type": "service landing page",
                            "title": f"Enterprise Solutions: Modern {category} at Scale",
                            "reason": "Directly targets high-ACV enterprise search queries and conversion journeys"
                        },
                        {
                            "type": "industry page",
                            "title": "Tailored Solutions for FinTech, Healthcare, and SaaS Leaders",
                            "reason": "Captures high-intent vertical industry traffic with specific compliance and feature needs"
                        },
                        {
                            "type": "FAQ",
                            "title": f"Frequently Asked Questions About {brand_name} Implementation & Pricing",
                            "reason": "Ranks for long-tail objection queries and qualifies inbound evaluation prospects"
                        },
                        {
                            "type": "blog topic",
                            "title": "The 2026 Guide to Streamlining Operations Without Expanding Headcount",
                            "reason": "Authoritative thought-leadership post driving organic backlinks and newsletter signups"
                        },
                        {
                            "type": "article",
                            "title": "Architecting Scalable Systems: Why API-First Design Beats Legacy Suites",
                            "reason": "Technical evergreen content winning respect and buy-in from engineering influencers"
                        }
                    ]
                },
                "top_services": [
                    {
                        "name": f"{brand_name} Core Automation Engine",
                        "description": "Centralized engine connecting distributed data sources and orchestrating business logic.",
                        "target_industry": "Cross-industry SaaS & Enterprise",
                        "target_customer": "Operations Directors & Engineering Leaders",
                        "main_benefit": "Reduces manual repetitive overhead by up to 75%",
                        "source": "from_website"
                    },
                    {
                        "name": "Custom Integration & API Connectors",
                        "description": "Pre-built connectors and custom webhooks for synchronizing CRM, ERP, and databases.",
                        "target_industry": "FinTech and B2B Commerce",
                        "target_customer": "Integration Engineers and IT Directors",
                        "main_benefit": "Eliminates data silos with real-time bidirectional syncing",
                        "source": "from_website"
                    },
                    {
                        "name": "Performance Analytics Dashboard",
                        "description": "Real-time telemetry and visualization of operational throughput and error rates.",
                        "target_industry": "Digital Scale-ups and E-Commerce",
                        "target_customer": "Product Managers and Operations Executives",
                        "main_benefit": "Instant transparency into system bottlenecks and ROI metrics",
                        "source": "from_website"
                    },
                    {
                        "name": "Enterprise Security & Compliance Governance",
                        "description": "SOC2, GDPR, and ISO-compliant data governance with role-based access control and audit trails.",
                        "target_industry": "Regulated Industries & Healthcare",
                        "target_customer": "Chief Information Security Officers (CISOs)",
                        "main_benefit": "Guarantees enterprise regulatory compliance out of the box",
                        "source": "inferred"
                    },
                    {
                        "name": "Managed Implementation & Strategic Advisory",
                        "description": "Expert onboarding and architecture consultation ensuring smooth migration from legacy systems.",
                        "target_industry": "Mid-market & Traditional Enterprise",
                        "target_customer": "Chief Technology Officers (CTOs)",
                        "main_benefit": "Accelerates time-to-value from months to days with zero downtime",
                        "source": "inferred"
                    }
                ],
                "target_audience": {
                    "primary_audience": [
                        "Technical Founders & CTOs",
                        "Directors of Engineering & Infrastructure",
                        "VPs of Operations"
                    ],
                    "secondary_audience": [
                        "Product Managers",
                        "DevOps Engineers",
                        "Procurement Officers"
                    ],
                    "industries": [
                        "Software & SaaS",
                        "Financial Services & FinTech",
                        "Modern E-Commerce",
                        "Healthcare Technology"
                    ],
                    "business_types": [
                        "B2B SaaS",
                        "High-growth tech scale-ups",
                        "Forward-thinking mid-market companies",
                        "Enterprise digital transformation teams"
                    ],
                    "customer_profiles": [
                        "Fast-moving organizations feeling operational bottlenecks",
                        "Teams modernizing legacy monoliths into cloud-native microservices",
                        "Companies looking to optimize OpEx without sacrificing velocity"
                    ],
                    "geographic_focus": "North America, Europe, and Global Tech Hubs",
                    "customer_needs": [
                        "Eliminate manual operational friction",
                        "Reliable, scalable infrastructure without complex maintenance",
                        "Predictable, transparent subscription costs"
                    ],
                    "customer_interests": [
                        "Cloud native architecture",
                        "Developer productivity",
                        "Automation best practices",
                        "Scalable engineering culture"
                    ],
                    "recommended_marketing_segments": [
                        "Series A-C Tech Scale-ups (50-500 employees)",
                        "Enterprise Innovation Labs",
                        "Digital-native agencies and consultancies"
                    ],
                    "audience_table": [
                        {
                            "audience": "CTO / VP Engineering",
                            "business_type": "B2B SaaS (Series A-C)",
                            "requirement": "Clean API-first architecture, 99.99% reliability SLA, low maintenance burden"
                        },
                        {
                            "audience": "Director of Operations",
                            "business_type": "Mid-market E-Commerce",
                            "requirement": "Automated cross-system synchronization without custom engineering sprints"
                        },
                        {
                            "audience": "Technical Product Manager",
                            "business_type": "Enterprise FinTech",
                            "requirement": "Robust reporting dashboards and auditable security compliance"
                        }
                    ]
                }
            }
        }

        # Simulate brief async delay
        await asyncio.sleep(0.05)
        input_tokens = len(prompt) // 4
        output_tokens = len(json.dumps(mock_data)) // 4
        return mock_data, input_tokens, output_tokens, 45


class LLMService:
    def __init__(self):
        self.primary_model = settings.PRIMARY_MODEL
        self.fallback_model = settings.FALLBACK_MODEL
        self.gemini_provider = GeminiProvider()
        self.mock_provider = MockLLMProvider()

    async def generate_analysis(
        self,
        prompt: str,
        system_instruction: str,
    ) -> Tuple[Dict[str, Any], str, int, int, int]:
        """
        Attempts execution via Primary Model (Gemini), then Fallback Model,
        then gracefully uses Mock Provider if no keys are provided or all live endpoints fail.
        
        Returns:
            (result_json, model_used, input_tokens, output_tokens, latency_ms)
        """
        # If no Gemini API key is configured, warn and return mock provider
        if not settings.GEMINI_API_KEY:
            logger.warning("No GEMINI_API_KEY configured. Using deterministic fallback/mock generator.")
            data, in_tok, out_tok, lat = await self.mock_provider.generate_json(
                prompt, system_instruction, "deterministic-model"
            )
            return data, "deterministic-model", in_tok, out_tok, lat

        # Try Primary Model
        try:
            logger.info("Calling primary model: %s", self.primary_model)
            data, in_tok, out_tok, lat = await self.gemini_provider.generate_json(
                prompt, system_instruction, self.primary_model
            )
            return data, self.primary_model, in_tok, out_tok, lat
        except LLMError as err:
            logger.warning("Primary model %s failed: %s. Attempting fallback model %s.", self.primary_model, err, self.fallback_model)
            
            # Try Fallback Model
            try:
                data, in_tok, out_tok, lat = await self.gemini_provider.generate_json(
                    prompt, system_instruction, self.fallback_model
                )
                return data, self.fallback_model, in_tok, out_tok, lat
            except LLMError as fallback_err:
                logger.error("Fallback model %s failed as well: %s", self.fallback_model, fallback_err)
                raise fallback_err


# Singleton instance
llm_service = LLMService()
