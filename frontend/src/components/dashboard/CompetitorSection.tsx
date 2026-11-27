'use client';

import React from 'react';
import { CompetitorAnalysis } from '@/types/analysis';
import { Swords, ExternalLink, Check, X, Sparkles, TrendingUp, ShieldCheck, Target } from 'lucide-react';

interface CompetitorSectionProps {
  data: CompetitorAnalysis;
  brandName: string;
}

export const CompetitorSection: React.FC<CompetitorSectionProps> = ({ data, brandName }) => {
  return (
    <section id="section-competitors" className="scroll-mt-24 space-y-6">
      {/* Section Header */}
      <div className="flex items-center justify-between">
        <div>
          <div className="flex items-center gap-2">
            <div className="p-1.5 rounded-lg bg-indigo-500/10 text-indigo-400">
              <Swords className="h-5 w-5" />
            </div>
            <h3 className="text-xl sm:text-2xl font-bold text-white tracking-tight">Competitor Analysis</h3>
          </div>
          <p className="mt-1 text-sm text-slate-400">
            Direct & category rivals with market positioning, strengths, and strategic counter-opportunities.
          </p>
        </div>
      </div>

      {/* Brand Market Overview Card */}
      <div className="rounded-2xl border border-slate-800 bg-slate-900/40 p-5 backdrop-blur-md">
        <h4 className="text-xs font-semibold uppercase tracking-wider text-indigo-400 mb-1.5">Brand Strategic Positioning</h4>
        <p className="text-sm text-slate-300 leading-relaxed">{data.brand_overview}</p>
        
        {data.main_products_services && data.main_products_services.length > 0 && (
          <div className="mt-4 pt-3 border-t border-slate-800/60">
            <span className="text-xs font-medium text-slate-400 block mb-2">Core Product Lines & Capabilities:</span>
            <div className="flex flex-wrap gap-2">
              {data.main_products_services.map((service, i) => (
                <span key={i} className="px-2.5 py-1 rounded-md text-xs font-medium bg-slate-800 text-slate-200 border border-slate-700/60">
                  {service}
                </span>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Competitor Cards Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
        {data.competitors.map((comp, idx) => (
          <div
            key={idx}
            className="flex flex-col justify-between rounded-2xl border border-slate-800 bg-slate-900/50 p-5 hover:border-indigo-500/30 transition-all duration-200 shadow-lg"
          >
            <div>
              {/* Top Meta */}
              <div className="flex items-start justify-between gap-3 mb-3">
                <div>
                  <h4 className="text-lg font-bold text-white tracking-tight">{comp.name}</h4>
                  <a
                    href={comp.website.startsWith('http') ? comp.website : `https://${comp.website}`}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-flex items-center gap-1 text-xs text-indigo-400 hover:text-indigo-300 transition-colors mt-0.5"
                  >
                    <span>{comp.website.replace(/^https?:\/\//, '')}</span>
                    <ExternalLink className="h-3 w-3" />
                  </a>
                </div>
                <span className="rounded-full bg-slate-800 px-2.5 py-0.5 text-[10px] font-semibold text-slate-300 border border-slate-700">
                  AI Suggestion
                </span>
              </div>

              {/* Service & Market */}
              <div className="space-y-2 text-xs text-slate-300 mb-4 pb-4 border-b border-slate-800">
                <div>
                  <span className="text-slate-400 block font-medium">Main Offering:</span>
                  <span className="text-slate-200 font-semibold">{comp.main_service}</span>
                </div>
                <div>
                  <span className="text-slate-400 block font-medium">Target Market:</span>
                  <span className="text-slate-200">{comp.target_market}</span>
                </div>
              </div>

              {/* Strengths & Weaknesses */}
              <div className="space-y-3 mb-4">
                <div>
                  <span className="text-[11px] font-semibold text-emerald-400 uppercase tracking-wider block mb-1">
                    Key Strengths
                  </span>
                  <ul className="space-y-1">
                    {comp.strengths.slice(0, 2).map((str, sIdx) => (
                      <li key={sIdx} className="flex items-start gap-1.5 text-xs text-slate-300">
                        <Check className="h-3.5 w-3.5 text-emerald-400 flex-shrink-0 mt-0.5" />
                        <span>{str}</span>
                      </li>
                    ))}
                  </ul>
                </div>

                <div>
                  <span className="text-[11px] font-semibold text-rose-400 uppercase tracking-wider block mb-1">
                    Identified Vulnerabilities
                  </span>
                  <ul className="space-y-1">
                    {comp.weaknesses.slice(0, 2).map((weak, wIdx) => (
                      <li key={wIdx} className="flex items-start gap-1.5 text-xs text-slate-300">
                        <X className="h-3.5 w-3.5 text-rose-400 flex-shrink-0 mt-0.5" />
                        <span>{weak}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              </div>
            </div>

            {/* Standout Advantage & Opportunity */}
            <div className="mt-2 pt-3 border-t border-slate-800/80 space-y-2">
              <div className="rounded-lg bg-indigo-950/30 border border-indigo-500/20 p-2.5">
                <span className="text-[11px] font-bold text-indigo-300 flex items-center gap-1 mb-0.5">
                  <Sparkles className="h-3 w-3 text-indigo-400" />
                  Strategic Opportunity
                </span>
                <p className="text-xs text-slate-300 leading-snug">{comp.opportunity}</p>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Comparison Matrix Table */}
      {data.comparison_table && data.comparison_table.length > 0 && (
        <div className="rounded-2xl border border-slate-800 bg-slate-900/50 p-6 overflow-hidden">
          <h4 className="text-base font-bold text-white mb-4 flex items-center gap-2">
            <span>Competitive Matrix Comparison</span>
          </h4>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm text-slate-300">
              <thead className="bg-slate-800/60 text-xs font-semibold uppercase tracking-wider text-slate-400 border-b border-slate-700">
                <tr>
                  <th className="py-3 px-4">Evaluation Dimension</th>
                  <th className="py-3 px-4 text-indigo-300">{brandName}</th>
                  <th className="py-3 px-4 text-slate-400">Industry / Competitors</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800 text-xs">
                {data.comparison_table.map((row, i) => (
                  <tr key={i} className="hover:bg-slate-800/30 transition-colors">
                    <td className="py-3.5 px-4 font-semibold text-white whitespace-nowrap">{row.attribute}</td>
                    <td className="py-3.5 px-4 text-slate-200">{row.your_brand}</td>
                    <td className="py-3.5 px-4 text-slate-400">{row.competitor}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Advantages & Positioning White Space */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        <div className="rounded-2xl border border-emerald-500/20 bg-emerald-500/5 p-5">
          <h4 className="text-sm font-bold text-emerald-400 mb-3 flex items-center gap-2">
            <ShieldCheck className="h-4 w-4" />
            <span>Brand Competitive Edges</span>
          </h4>
          <ul className="space-y-2 text-xs text-slate-200">
            {data.brand_competitive_advantages.map((adv, idx) => (
              <li key={idx} className="flex items-start gap-2">
                <span className="text-emerald-400 font-bold">•</span>
                <span>{adv}</span>
              </li>
            ))}
          </ul>
        </div>

        <div className="rounded-2xl border border-indigo-500/20 bg-indigo-500/5 p-5">
          <h4 className="text-sm font-bold text-indigo-400 mb-3 flex items-center gap-2">
            <Target className="h-4 w-4" />
            <span>Positioning White Spaces</span>
          </h4>
          <ul className="space-y-2 text-xs text-slate-200">
            {data.positioning_opportunities.map((opp, idx) => (
              <li key={idx} className="flex items-start gap-2">
                <span className="text-indigo-400 font-bold">•</span>
                <span>{opp}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </section>
  );
};
