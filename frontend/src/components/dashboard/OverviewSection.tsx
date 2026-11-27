'use client';

import React from 'react';
import { BrandInfo, AnalysisContent, MetaInfo } from '@/types/analysis';
import { Globe, Building2, ExternalLink, Zap, Users, ShieldAlert, Award } from 'lucide-react';

interface OverviewSectionProps {
  brand: BrandInfo;
  website: string;
  analysis: AnalysisContent;
  meta: MetaInfo;
}

export const OverviewSection: React.FC<OverviewSectionProps> = ({ brand, website, analysis, meta }) => {
  return (
    <section id="section-overview" className="scroll-mt-24 space-y-6">
      {/* Brand Header Card */}
      <div className="relative overflow-hidden rounded-2xl border border-slate-800 bg-gradient-to-b from-slate-900/90 to-slate-950/80 p-6 sm:p-8 backdrop-blur-xl shadow-xl">
        <div className="absolute top-0 right-0 -mr-16 -mt-16 w-64 h-64 bg-indigo-500/10 blur-3xl rounded-full pointer-events-none" />

        <div className="flex flex-col md:flex-row md:items-center justify-between gap-6">
          <div className="space-y-2">
            <div className="flex flex-wrap items-center gap-2.5">
              <span className="inline-flex items-center gap-1.5 rounded-full border border-indigo-500/30 bg-indigo-500/10 px-3 py-1 text-xs font-semibold text-indigo-300">
                <Building2 className="h-3.5 w-3.5" />
                {brand.category}
              </span>
              {meta.cached && (
                <span className="inline-flex items-center gap-1 rounded-full border border-blue-500/20 bg-blue-500/10 px-2.5 py-0.5 text-[11px] font-medium text-blue-300">
                  ⚡ Cached Result
                </span>
              )}
            </div>

            <h2 className="text-3xl sm:text-4xl font-extrabold tracking-tight text-white flex items-center gap-3">
              {brand.name}
            </h2>

            <a
              href={website}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-1.5 text-sm font-medium text-indigo-400 hover:text-indigo-300 transition-colors"
            >
              <Globe className="h-4 w-4" />
              <span>{website}</span>
              <ExternalLink className="h-3.5 w-3.5" />
            </a>
          </div>

          {/* Quick Metrics Badges */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
            <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-3.5 text-center">
              <span className="text-2xl font-bold text-white block">
                {analysis.competitor_analysis.competitors.length}
              </span>
              <span className="text-[11px] text-slate-400 font-medium">Competitors</span>
            </div>

            <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-3.5 text-center">
              <span className="text-2xl font-bold text-indigo-400 block">
                {analysis.target_search_queries.length}
              </span>
              <span className="text-[11px] text-slate-400 font-medium">Search Queries</span>
            </div>

            <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-3.5 text-center">
              <span className="text-2xl font-bold text-blue-400 block">
                {analysis.top_services.length}
              </span>
              <span className="text-[11px] text-slate-400 font-medium">Top Services</span>
            </div>

            <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-3.5 text-center">
              <span className="text-2xl font-bold text-emerald-400 block">
                {analysis.target_audience.primary_audience.length}
              </span>
              <span className="text-[11px] text-slate-400 font-medium">Core Personas</span>
            </div>
          </div>
        </div>

        {/* Executive Brand Summary */}
        <div className="mt-6 pt-6 border-t border-slate-800/80">
          <h3 className="text-xs uppercase tracking-wider text-slate-400 font-semibold mb-2">Executive Summary</h3>
          <p className="text-base text-slate-200 leading-relaxed font-normal">
            {brand.summary}
          </p>
        </div>
      </div>
    </section>
  );
};
