from __future__ import annotations

from typing import List, Optional, Literal, Any, Dict
from pydantic import BaseModel, Field, HttpUrl, field_validator


# ==============================================================================
# Request & Error Schemas
# ==============================================================================

class LinkAnalysisRequest(BaseModel):
    url: str = Field(..., description="The website URL to analyze (must be http or https)")

    @field_validator("url")
    @classmethod
    def validate_url_format(cls, v: str) -> str:
        v = v.strip()
        if not (v.startswith("http://") or v.startswith("https://")):
            raise ValueError("URL must start with http:// or https://")
        return v


class ErrorDetail(BaseModel):
    code: str = Field(..., description="Machine-readable error code")
    message: str = Field(..., description="Human-readable explanation of error")
    details: Optional[Any] = Field(None, description="Optional extra diagnostic details")


class ErrorResponse(BaseModel):
    success: Literal[False] = False
    error: ErrorDetail


# ==============================================================================
# Brand & 5-Section Analysis Schemas
# ==============================================================================

class BrandInfo(BaseModel):
    name: str = Field(..., description="Identified brand or business name")
    category: str = Field(..., description="Core business category / industry")
    summary: str = Field(..., description="Concise 1-2 sentence executive summary of the brand")


class CompetitorItem(BaseModel):
    name: str = Field(..., description="Competitor brand name")
    website: str = Field(..., description="Competitor official website domain or URL")
    main_service: str = Field(..., description="Primary service or product offering")
    target_market: str = Field(..., description="Primary market or demographic served")
    strengths: List[str] = Field(default_factory=list, description="Notable strengths")
    weaknesses: List[str] = Field(default_factory=list, description="Notable weaknesses")
    key_strength: str = Field(..., description="Single standout strength")
    opportunity: str = Field(..., description="Market opportunity or angle against this competitor")
    source: Literal["ai_generated_suggestion"] = "ai_generated_suggestion"


class ComparisonTableItem(BaseModel):
    attribute: str = Field(..., description="Comparison dimension e.g. Pricing, Target Market, Tech Stack")
    your_brand: str = Field(..., description="How target brand handles this")
    competitor: str = Field(..., description="How competitors handle this")


class CompetitorAnalysis(BaseModel):
    brand_overview: str = Field(..., description="Detailed overview of brand positioning")
    business_category: str = Field(..., description="Primary business sector")
    main_products_services: List[str] = Field(..., description="Main products or services offered")
    competitors: List[CompetitorItem] = Field(..., min_length=3, description="Minimum 3 key competitors")
    comparison_table: List[ComparisonTableItem] = Field(..., description="Structured attribute comparison")
    brand_competitive_advantages: List[str] = Field(..., description="Identified distinct competitive edges")
    positioning_opportunities: List[str] = Field(..., description="Market positioning white spaces")
    strengths: List[str] = Field(..., description="Brand internal strengths")
    opportunities: List[str] = Field(..., description="Strategic growth opportunities")


class TargetSearchQuery(BaseModel):
    query: str = Field(..., description="Exact search query string without invented volumes")
    platforms: List[Literal["Google", "Facebook", "Instagram", "LinkedIn", "X"]] = Field(
        ..., description="Platforms where this query or topic is most relevant"
    )
    intent: str = Field(..., description="Search intent: Informational, Commercial, Navigational, Transactional")
    business_relevance: str = Field(..., description="Why this query matters to the brand")
    target_audience: str = Field(..., description="Audience persona conducting this search")


class SupportingContentItem(BaseModel):
    type: str = Field(
        ..., 
        description="Type: service landing page | industry page | FAQ | blog topic | location page | article"
    )
    title: str = Field(..., description="Recommended content title")
    reason: str = Field(..., description="Strategic SEO/conversion reason for creating this content")


class SeoImprovements(BaseModel):
    primary_keyword: str = Field(..., description="Single highest-priority target keyword")
    secondary_keywords: List[str] = Field(default_factory=list, description="Supporting keywords")
    long_tail_keywords: List[str] = Field(default_factory=list, description="High-intent long-tail keywords")
    business_keywords: List[str] = Field(default_factory=list, description="Commercial & brand keywords")
    recommended_title: str = Field(..., description="Optimized page title tag")
    title_structure_notes: str = Field(..., description="Explanation of title tag keyword placement")
    meta_description: str = Field(..., description="Optimized click-worthy meta description (<160 chars)")
    supporting_content: List[SupportingContentItem] = Field(..., description="Recommended supporting content assets")


class TopServiceItem(BaseModel):
    name: str = Field(..., description="Name of the service or product")
    description: str = Field(..., description="Clear description of the service")
    target_industry: str = Field(..., description="Industry segment this service targets")
    target_customer: str = Field(..., description="Ideal customer persona")
    main_benefit: str = Field(..., description="Primary customer outcome or ROI")
    source: Literal["from_website", "inferred"] = Field(
        ..., description="Whether explicitly stated on website or logically inferred"
    )


class AudienceTableItem(BaseModel):
    audience: str = Field(..., description="Audience segment name")
    business_type: str = Field(..., description="B2B, B2C, D2C, Enterprise, SMB, etc.")
    requirement: str = Field(..., description="Core need, pain point, or requirement")


class TargetAudience(BaseModel):
    primary_audience: List[str] = Field(..., description="Core buyer personas")
    secondary_audience: List[str] = Field(default_factory=list, description="Secondary or influencer personas")
    industries: List[str] = Field(..., description="Target industries")
    business_types: List[str] = Field(..., description="Types of businesses served (B2B, B2C, SMB, etc.)")
    customer_profiles: List[str] = Field(..., description="Detailed profile characteristics")
    geographic_focus: str = Field(..., description="Geographic scope (e.g. Global, North America, UK, Local)")
    customer_needs: List[str] = Field(..., description="Core problems solved")
    customer_interests: List[str] = Field(..., description="Interests, topics, and affinity areas")
    recommended_marketing_segments: List[str] = Field(..., description="Recommended segments for campaign targeting")
    audience_table: List[AudienceTableItem] = Field(..., description="Structured audience matrix")


class AnalysisContent(BaseModel):
    competitor_analysis: CompetitorAnalysis
    target_search_queries: List[TargetSearchQuery] = Field(..., min_length=5, max_length=5)
    seo_improvements: SeoImprovements
    top_services: List[TopServiceItem] = Field(..., min_length=5, max_length=5)
    target_audience: TargetAudience


class MetaInfo(BaseModel):
    model: str = Field(..., description="Name of LLM model utilized")
    llm_latency_ms: int = Field(..., description="Time taken by LLM API call in milliseconds")
    total_latency_ms: int = Field(..., description="Total pipeline latency in milliseconds")
    input_tokens: int = Field(default=0, description="Tokens sent in LLM prompt")
    output_tokens: int = Field(default=0, description="Tokens received from LLM response")
    cached: bool = Field(default=False, description="Whether response was served from cache")
    disclaimer: str = Field(
        default="Competitors are AI-generated suggestions, not verified research. No search-volume data is provided."
    )


class LinkAnalysisResponse(BaseModel):
    success: Literal[True] = True
    website: str = Field(..., description="Cleaned, normalized URL analyzed")
    brand: BrandInfo
    analysis: AnalysisContent
    meta: MetaInfo
