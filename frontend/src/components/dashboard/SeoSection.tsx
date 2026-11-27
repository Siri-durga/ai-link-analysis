'use client';

import React from 'react';
import { SeoImprovements } from '@/types/analysis';
import { LineChart, Sparkles, FileText, CheckCircle, Tag, Layers } from 'lucide-react';

interface SeoSectionProps {
  data: SeoImprovements;
}

export const SeoSection: React.FC<SeoSectionProps> = ({ data }) => {
  return (
    <section id="section-seo" className="scroll-mt-24 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <div className="flex items-center gap-2">
            <div className="p-1.5 rounded-lg bg-emerald-500/10 text-emerald-400">
              <LineChart className="h-5 w-5" />
            </div>
            <h3 className="text-xl sm:text-2xl font-bold text-white tracking-tight">SEO Improvements & Architecture</h3>
          </div>
          <p className="mt-1 text-sm text-slate-400">
            Actionable on-page optimizations, metadata blueprints, and supporting content strategies.
          </p>
        </div>
      </div>

      {/* Keywords Blueprint Card */}
      <div className="rounded-2xl border border-slate-800 bg-slate-900/50 p-6 space-y-5">
        <div>
          <span className="text-xs font-semibold uppercase tracking-wider text-emerald-400 block mb-2">
            Primary Target Keyword
          </span>
          <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-xl bg-emerald-500/15 border border-emerald-500/30 text-emerald-200 text-sm font-bold">
            <Sparkles className="h-4 w-4 text-emerald-400" />
            <span>{data.primary_keyword}</span>
          </div>
        </div>

        {/* Supporting Keyword Clusters */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 pt-4 border-t border-slate-800/80">
          <div>
            <span className="text-xs font-semibold text-slate-400 block mb-2">Secondary Keywords</span>
            <div className="flex flex-wrap gap-1.5">
              {data.secondary_keywords.map((kw, i) => (
                <span key={i} className="px-2.5 py-1 rounded-md text-xs bg-slate-800 text-slate-200 border border-slate-700/60">
                  {kw}
                </span>
              ))}
            </div>
          </div>

          <div>
            <span className="text-xs font-semibold text-slate-400 block mb-2">High-Intent Long-Tail</span>
            <div className="flex flex-wrap gap-1.5">
              {data.long_tail_keywords.map((kw, i) => (
                <span key={i} className="px-2.5 py-1 rounded-md text-xs bg-slate-800 text-slate-200 border border-slate-700/60">
                  {kw}
                </span>
              ))}
            </div>
          </div>

          <div>
            <span className="text-xs font-semibold text-slate-400 block mb-2">Commercial Brand Terms</span>
            <div className="flex flex-wrap gap-1.5">
              {data.business_keywords.map((kw, i) => (
                <span key={i} className="px-2.5 py-1 rounded-md text-xs bg-slate-800 text-slate-200 border border-slate-700/60">
                  {kw}
                </span>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Title & Meta Description Blueprint */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        {/* Recommended Title */}
        <div className="rounded-2xl border border-slate-800 bg-slate-900/50 p-6 flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-2">
              <span className="text-xs font-semibold uppercase tracking-wider text-indigo-400">Recommended Title Tag</span>
              <span className="text-[11px] text-slate-400">{data.recommended_title.length} chars</span>
            </div>
            <p className="text-base font-bold text-white bg-slate-800/50 p-3 rounded-xl border border-slate-700/60">
              {data.recommended_title}
            </p>
          </div>
          <div className="mt-4 pt-3 border-t border-slate-800/80 text-xs text-slate-300">
            <span className="text-slate-400 font-medium block mb-0.5">Title Structure Notes:</span>
            <p>{data.title_structure_notes}</p>
          </div>
        </div>

        {/* Recommended Meta Description */}
        <div className="rounded-2xl border border-slate-800 bg-slate-900/50 p-6 flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-2">
              <span className="text-xs font-semibold uppercase tracking-wider text-blue-400">Optimized Meta Description</span>
              <span className={`text-[11px] font-mono ${data.meta_description.length <= 160 ? 'text-emerald-400' : 'text-amber-400'}`}>
                {data.meta_description.length} / 160 chars
              </span>
            </div>
            <p className="text-sm text-slate-200 bg-slate-800/50 p-3 rounded-xl border border-slate-700/60 leading-relaxed">
              {data.meta_description}
            </p>
          </div>
          <div className="mt-4 pt-3 border-t border-slate-800/80 text-xs text-slate-400 flex items-center gap-1.5">
            <CheckCircle className="h-4 w-4 text-emerald-400" />
            <span>Formulated for high CTR on modern search engines</span>
          </div>
        </div>
      </div>

      {/* Supporting Content Recommendations */}
      {data.supporting_content && data.supporting_content.length > 0 && (
        <div className="rounded-2xl border border-slate-800 bg-slate-900/50 p-6">
          <h4 className="text-base font-bold text-white mb-4 flex items-center gap-2">
            <Layers className="h-4 w-4 text-indigo-400" />
            <span>Supporting Content Architecture Recommendations</span>
          </h4>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {data.supporting_content.map((item, idx) => (
              <div key={idx} className="rounded-xl border border-slate-800/80 bg-slate-850 p-4 space-y-2">
                <div className="flex items-center gap-2">
                  <span className="rounded-md bg-indigo-500/10 border border-indigo-500/20 px-2 py-0.5 text-[10px] font-semibold text-indigo-300 uppercase">
                    {item.type}
                  </span>
                </div>
                <h5 className="text-sm font-bold text-white">{item.title}</h5>
                <p className="text-xs text-slate-300 leading-relaxed">{item.reason}</p>
              </div>
            ))}
          </div>
        </div>
      )}
    </section>
  );
};
