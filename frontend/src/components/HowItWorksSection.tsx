'use client';

import React from 'react';
import { ShieldCheck, FileCode, Cpu, Layers } from 'lucide-react';

const STEPS = [
  {
    step: '01',
    title: 'URL Ingestion & SSRF Screening',
    description: 'The API resolves hostnames, blocks private CIDRs, and evaluates manual redirect hops before any socket connection.',
    icon: ShieldCheck,
  },
  {
    step: '02',
    title: 'DOM Extraction & Pruning',
    description: 'BeautifulSoup extracts headings, meta tags, JSON-LD, nav links, and subpages while pruning scripts and styles to a ~7k token budget.',
    icon: FileCode,
  },
  {
    step: '03',
    title: 'LLM Intelligence Synthesis',
    description: 'Google Gemini Flash processes the summary document with native structured JSON output constraints.',
    icon: Cpu,
  },
  {
    step: '04',
    title: 'Validation & TTL Caching',
    description: 'Pydantic v2 verifies schema conformity, enforces item constraints, and caches results for zero-cost subsequent requests.',
    icon: Layers,
  },
];

export const HowItWorksSection: React.FC = () => {
  return (
    <section id="how-it-works" className="py-20 border-t border-slate-800/80">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="text-center max-w-2xl mx-auto mb-16">
          <span className="text-xs uppercase tracking-wider text-indigo-400 font-bold">Process Architecture</span>
          <h2 className="text-3xl sm:text-4xl font-extrabold text-white tracking-tight mt-2">
            How LinkLens AI Analyzes a URL
          </h2>
          <p className="mt-3 text-slate-400 text-sm sm:text-base">
            An end-to-end autonomous pipeline designed for security, accuracy, and performance.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {STEPS.map((step, idx) => {
            const Icon = step.icon;
            return (
              <div
                key={idx}
                className="relative rounded-2xl border border-slate-800 bg-slate-900/30 p-6 flex flex-col justify-between"
              >
                <div>
                  <div className="flex items-center justify-between mb-4">
                    <span className="text-2xl font-black text-indigo-400/40 font-mono">{step.step}</span>
                    <div className="p-2 rounded-lg bg-slate-800/80 text-indigo-400">
                      <Icon className="h-4 w-4" />
                    </div>
                  </div>
                  <h3 className="text-base font-bold text-white mb-2">{step.title}</h3>
                  <p className="text-xs text-slate-400 leading-relaxed">{step.description}</p>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
};
