'use client';

import React from 'react';
import { MetaInfo } from '@/types/analysis';
import { Cpu, Clock, Database, Zap } from 'lucide-react';

interface MetadataSectionProps {
  meta: MetaInfo;
}

export const MetadataSection: React.FC<MetadataSectionProps> = ({ meta }) => {
  return (
    <section id="section-meta" className="scroll-mt-24 space-y-4">
      <div className="flex items-center gap-2">
        <div className="p-1.5 rounded-lg bg-slate-800 text-slate-300">
          <Cpu className="h-5 w-5" />
        </div>
        <h3 className="text-xl font-bold text-white tracking-tight">System & Execution Telemetry</h3>
      </div>

      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3.5">
        {/* Model */}
        <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
          <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider block">AI Model</span>
          <span className="text-sm font-bold text-white mt-1 block truncate">{meta.model}</span>
        </div>

        {/* Total Latency */}
        <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
          <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider block">Total Latency</span>
          <span className="text-sm font-bold text-indigo-400 mt-1 block">{(meta.total_latency_ms / 1000).toFixed(2)}s</span>
        </div>

        {/* LLM Latency */}
        <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
          <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider block">LLM Processing</span>
          <span className="text-sm font-bold text-blue-400 mt-1 block">{(meta.llm_latency_ms / 1000).toFixed(2)}s</span>
        </div>

        {/* Input Tokens */}
        <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
          <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider block">Input Tokens</span>
          <span className="text-sm font-bold text-white mt-1 block font-mono">{meta.input_tokens.toLocaleString()}</span>
        </div>

        {/* Output Tokens */}
        <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
          <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider block">Output Tokens</span>
          <span className="text-sm font-bold text-white mt-1 block font-mono">{meta.output_tokens.toLocaleString()}</span>
        </div>

        {/* Cache Status */}
        <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
          <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider block">Cache Status</span>
          <span className={`text-sm font-bold mt-1 block ${meta.cached ? 'text-emerald-400' : 'text-slate-400'}`}>
            {meta.cached ? 'HIT (Cached)' : 'MISS (Live)'}
          </span>
        </div>
      </div>
    </section>
  );
};
