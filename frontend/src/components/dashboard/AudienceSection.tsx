'use client';

import React from 'react';
import { TargetAudience } from '@/types/analysis';
import { Users, Globe2, Briefcase, HeartHandshake, Target, CheckCircle2 } from 'lucide-react';

interface AudienceSectionProps {
  data: TargetAudience;
}

export const AudienceSection: React.FC<AudienceSectionProps> = ({ data }) => {
  return (
    <section id="section-audience" className="scroll-mt-24 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <div className="flex items-center gap-2">
            <div className="p-1.5 rounded-lg bg-pink-500/10 text-pink-400">
              <Users className="h-5 w-5" />
            </div>
            <h3 className="text-xl sm:text-2xl font-bold text-white tracking-tight">Target Audience & Market Segments</h3>
          </div>
          <p className="mt-1 text-sm text-slate-400">
            Buyer personas, industry verticals, geographic focus, and functional pain points.
          </p>
        </div>
      </div>

      {/* Personas & Demographics Grid */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
        {/* Core Buyer Personas */}
        <div className="rounded-2xl border border-slate-800 bg-slate-900/50 p-5 space-y-3">
          <span className="text-xs font-semibold uppercase tracking-wider text-pink-400 block">
            Primary Decision Makers
          </span>
          <div className="flex flex-wrap gap-1.5">
            {data.primary_audience.map((aud, i) => (
              <span key={i} className="px-2.5 py-1 rounded-md text-xs font-semibold bg-pink-500/10 text-pink-200 border border-pink-500/20">
                {aud}
              </span>
            ))}
          </div>

          {data.secondary_audience && data.secondary_audience.length > 0 && (
            <div className="pt-2 border-t border-slate-800">
              <span className="text-[11px] font-medium text-slate-400 block mb-1.5">Secondary Stakeholders:</span>
              <div className="flex flex-wrap gap-1.5">
                {data.secondary_audience.map((aud, i) => (
                  <span key={i} className="px-2 py-0.5 rounded text-[11px] bg-slate-800 text-slate-300 border border-slate-700/60">
                    {aud}
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Target Industries & Business Types */}
        <div className="rounded-2xl border border-slate-800 bg-slate-900/50 p-5 space-y-3">
          <span className="text-xs font-semibold uppercase tracking-wider text-indigo-400 block">
            Industries & Business Types
          </span>
          <div className="flex flex-wrap gap-1.5">
            {data.industries.map((ind, i) => (
              <span key={i} className="px-2.5 py-1 rounded-md text-xs bg-slate-800 text-slate-200 border border-slate-700/60">
                {ind}
              </span>
            ))}
          </div>

          <div className="pt-2 border-t border-slate-800">
            <span className="text-[11px] font-medium text-slate-400 block mb-1.5">Business Models:</span>
            <div className="flex flex-wrap gap-1.5">
              {data.business_types.map((bt, i) => (
                <span key={i} className="px-2 py-0.5 rounded text-[11px] bg-indigo-500/10 text-indigo-300 border border-indigo-500/20">
                  {bt}
                </span>
              ))}
            </div>
          </div>
        </div>

        {/* Geographic Focus & Segments */}
        <div className="rounded-2xl border border-slate-800 bg-slate-900/50 p-5 space-y-3 flex flex-col justify-between">
          <div>
            <span className="text-xs font-semibold uppercase tracking-wider text-blue-400 block mb-2">
              Geographic Focus
            </span>
            <div className="flex items-center gap-2 p-2.5 rounded-xl bg-slate-800/60 border border-slate-700/60 text-xs text-white">
              <Globe2 className="h-4 w-4 text-blue-400 flex-shrink-0" />
              <span>{data.geographic_focus || 'Global Market Focus'}</span>
            </div>
          </div>

          <div className="pt-2 border-t border-slate-800">
            <span className="text-[11px] font-medium text-slate-400 block mb-1.5">Recommended Campaign Segments:</span>
            <div className="flex flex-wrap gap-1">
              {data.recommended_marketing_segments.map((seg, i) => (
                <span key={i} className="px-2 py-0.5 rounded text-[10px] bg-slate-800 text-slate-300">
                  {seg}
                </span>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Customer Needs & Pain Points */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        <div className="rounded-2xl border border-slate-800 bg-slate-900/40 p-5">
          <h4 className="text-sm font-bold text-white mb-3 flex items-center gap-2">
            <Target className="h-4 w-4 text-emerald-400" />
            <span>Core Customer Pain Points & Needs</span>
          </h4>
          <ul className="space-y-2 text-xs text-slate-300">
            {data.customer_needs.map((need, idx) => (
              <li key={idx} className="flex items-start gap-2">
                <CheckCircle2 className="h-3.5 w-3.5 text-emerald-400 flex-shrink-0 mt-0.5" />
                <span>{need}</span>
              </li>
            ))}
          </ul>
        </div>

        <div className="rounded-2xl border border-slate-800 bg-slate-900/40 p-5">
          <h4 className="text-sm font-bold text-white mb-3 flex items-center gap-2">
            <HeartHandshake className="h-4 w-4 text-indigo-400" />
            <span>Customer Interest & Affinity Areas</span>
          </h4>
          <ul className="space-y-2 text-xs text-slate-300">
            {data.customer_interests.map((interest, idx) => (
              <li key={idx} className="flex items-start gap-2">
                <span className="text-indigo-400 font-bold">•</span>
                <span>{interest}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>

      {/* Structured Audience Matrix Table */}
      {data.audience_table && data.audience_table.length > 0 && (
        <div className="rounded-2xl border border-slate-800 bg-slate-900/50 p-6 overflow-hidden">
          <h4 className="text-base font-bold text-white mb-4">Audience Persona Requirement Matrix</h4>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm text-slate-300">
              <thead className="bg-slate-800/60 text-xs font-semibold uppercase tracking-wider text-slate-400 border-b border-slate-700">
                <tr>
                  <th className="py-3 px-4">Audience Segment</th>
                  <th className="py-3 px-4">Business / Organization Type</th>
                  <th className="py-3 px-4">Core Requirement & Objective</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800 text-xs">
                {data.audience_table.map((row, i) => (
                  <tr key={i} className="hover:bg-slate-800/30 transition-colors">
                    <td className="py-3.5 px-4 font-semibold text-white whitespace-nowrap">{row.audience}</td>
                    <td className="py-3.5 px-4 text-indigo-300">{row.business_type}</td>
                    <td className="py-3.5 px-4 text-slate-300">{row.requirement}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </section>
  );
};
