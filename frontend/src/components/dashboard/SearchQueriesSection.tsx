'use client';

import React, { useState } from 'react';
import { TargetSearchQuery } from '@/types/analysis';
import { Search, Copy, Check, Share2, Compass, Users } from 'lucide-react';

interface SearchQueriesSectionProps {
  queries: TargetSearchQuery[];
}

export const SearchQueriesSection: React.FC<SearchQueriesSectionProps> = ({ queries }) => {
  const [copiedIndex, setCopiedIndex] = useState<number | null>(null);
  const [copiedAll, setCopiedAll] = useState(false);

  const handleCopyOne = (queryText: string, index: number) => {
    navigator.clipboard.writeText(queryText);
    setCopiedIndex(index);
    setTimeout(() => setCopiedIndex(null), 2000);
  };

  const handleCopyAll = () => {
    const allText = queries.map((q, idx) => `${idx + 1}. ${q.query} (${q.intent}) - Platforms: ${q.platforms.join(', ')}`).join('\n');
    navigator.clipboard.writeText(allText);
    setCopiedAll(true);
    setTimeout(() => setCopiedAll(false), 2000);
  };

  return (
    <section id="section-queries" className="scroll-mt-24 space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <div className="p-1.5 rounded-lg bg-blue-500/10 text-blue-400">
              <Search className="h-5 w-5" />
            </div>
            <h3 className="text-xl sm:text-2xl font-bold text-white tracking-tight">Target Search Queries</h3>
          </div>
          <p className="mt-1 text-sm text-slate-400">
            High-intent queries targeted to buyer search intent across web and social platforms.
          </p>
        </div>

        {/* Copy All Button */}
        <button
          onClick={handleCopyAll}
          className="inline-flex items-center gap-2 rounded-xl border border-slate-700 bg-slate-800/80 px-4 py-2 text-xs font-semibold text-slate-200 hover:border-slate-600 hover:bg-slate-700 hover:text-white transition-all cursor-pointer shadow-sm self-start sm:self-auto"
        >
          {copiedAll ? <Check className="h-4 w-4 text-emerald-400" /> : <Copy className="h-4 w-4 text-slate-400" />}
          <span>{copiedAll ? 'All Copied to Clipboard!' : 'Copy All 5 Queries'}</span>
        </button>
      </div>

      {/* Query Cards */}
      <div className="grid grid-cols-1 gap-4">
        {queries.map((item, idx) => (
          <div
            key={idx}
            className="group rounded-2xl border border-slate-800 bg-slate-900/50 p-5 hover:border-blue-500/30 transition-all duration-200 shadow-lg"
          >
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-3">
              <div className="flex items-center gap-3">
                <span className="flex h-7 w-7 items-center justify-center rounded-lg bg-blue-500/10 text-xs font-bold text-blue-400 border border-blue-500/20">
                  #{idx + 1}
                </span>
                <span className="text-base sm:text-lg font-bold text-white tracking-tight group-hover:text-blue-300 transition-colors">
                  &ldquo;{item.query}&rdquo;
                </span>
              </div>

              <button
                onClick={() => handleCopyOne(item.query, idx)}
                className="inline-flex items-center gap-1.5 rounded-lg border border-slate-700/80 bg-slate-800/60 px-3 py-1.5 text-xs font-medium text-slate-300 hover:border-slate-600 hover:bg-slate-800 hover:text-white transition-all cursor-pointer self-start sm:self-auto"
              >
                {copiedIndex === idx ? (
                  <>
                    <Check className="h-3.5 w-3.5 text-emerald-400" />
                    <span className="text-emerald-400 font-semibold">Copied!</span>
                  </>
                ) : (
                  <>
                    <Copy className="h-3.5 w-3.5 text-slate-400" />
                    <span>Copy</span>
                  </>
                )}
              </button>
            </div>

            {/* Platform & Intent Badges */}
            <div className="flex flex-wrap items-center gap-2 mb-3">
              <span className="rounded-md bg-indigo-500/10 border border-indigo-500/20 px-2 py-0.5 text-[11px] font-semibold text-indigo-300">
                Intent: {item.intent}
              </span>

              {item.platforms.map((p) => (
                <span
                  key={p}
                  className="rounded-md bg-slate-800 px-2 py-0.5 text-[11px] font-medium text-slate-300 border border-slate-700/60"
                >
                  {p}
                </span>
              ))}
            </div>

            {/* Context & Audience */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3 pt-3 border-t border-slate-800/80 text-xs">
              <div>
                <span className="text-slate-400 font-medium block">Commercial Relevance:</span>
                <p className="text-slate-300 mt-0.5">{item.business_relevance}</p>
              </div>

              <div>
                <span className="text-slate-400 font-medium block">Target Persona:</span>
                <p className="text-slate-300 mt-0.5">{item.target_audience}</p>
              </div>
            </div>
          </div>
        ))}
      </div>
    </section>
  );
};
