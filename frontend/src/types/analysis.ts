export interface BrandInfo {
  name: string;
  category: string;
  summary: string;
}

export interface CompetitorItem {
  name: string;
  website: string;
  main_service: string;
  target_market: string;
  strengths: string[];
  weaknesses: string[];
  key_strength: string;
  opportunity: string;
  source: 'ai_generated_suggestion';
}

export interface ComparisonTableItem {
  attribute: string;
  your_brand: string;
  competitor: string;
}

export interface CompetitorAnalysis {
  brand_overview: string;
  business_category: string;
  main_products_services: string[];
  competitors: CompetitorItem[];
  comparison_table: ComparisonTableItem[];
  brand_competitive_advantages: string[];
  positioning_opportunities: string[];
  strengths: string[];
  opportunities: string[];
}

export type QueryPlatform = 'Google' | 'Facebook' | 'Instagram' | 'LinkedIn' | 'X';

export interface TargetSearchQuery {
  query: string;
  platforms: QueryPlatform[];
  intent: string;
  business_relevance: string;
  target_audience: string;
}

export interface SupportingContentItem {
  type: string;
  title: string;
  reason: string;
}

export interface SeoImprovements {
  primary_keyword: string;
  secondary_keywords: string[];
  long_tail_keywords: string[];
  business_keywords: string[];
  recommended_title: string;
  title_structure_notes: string;
  meta_description: string;
  supporting_content: SupportingContentItem[];
}

export interface TopServiceItem {
  name: string;
  description: string;
  target_industry: string;
  target_customer: string;
  main_benefit: string;
  source: 'from_website' | 'inferred';
}

export interface AudienceTableItem {
  audience: string;
  business_type: string;
  requirement: string;
}

export interface TargetAudience {
  primary_audience: string[];
  secondary_audience: string[];
  industries: string[];
  business_types: string[];
  customer_profiles: string[];
  geographic_focus: string;
  customer_needs: string[];
  customer_interests: string[];
  recommended_marketing_segments: string[];
  audience_table: AudienceTableItem[];
}

export interface AnalysisContent {
  competitor_analysis: CompetitorAnalysis;
  target_search_queries: TargetSearchQuery[];
  seo_improvements: SeoImprovements;
  top_services: TopServiceItem[];
  target_audience: TargetAudience;
}

export interface MetaInfo {
  model: string;
  llm_latency_ms: number;
  total_latency_ms: number;
  input_tokens: number;
  output_tokens: number;
  cached: boolean;
  disclaimer: string;
}

export interface LinkAnalysisResponse {
  success: true;
  website: string;
  brand: BrandInfo;
  analysis: AnalysisContent;
  meta: MetaInfo;
}

export interface ErrorDetail {
  code: string;
  message: string;
  details?: unknown;
}

export interface ErrorResponse {
  success: false;
  error: ErrorDetail;
}

export type AnalysisApiResponse = LinkAnalysisResponse | ErrorResponse;
