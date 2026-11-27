'use client';

import React from 'react';
import { Swords, Search, LineChart, Users, ShieldAlert, Cpu } from 'lucide-react';

const FEATURES = [
  {
    icon: Swords,
    title: 'Autonomous Competitor Discovery',
    description: 'Extracts direct rivals, analyzes competitive strengths and vulnerabilities, and builds structured head-to-head comparison matrices.',
    color: 'text-indigo-400 bg-indigo-500/10 border-indigo-500/20',
  },
  {
    icon: Search,
    title: 'Target Search Intent Mapping',
    description: 'Generates exactly 5 high-intent buyer search queries mapped across Google, LinkedIn, X, and Instagram without invented volumes.',
    color: 'text-blue-400 bg-blue-500/10 border-blue-500/20',
  },
  {
    icon: LineChart,
    title: 'Strategic SEO Architecture',
    description: 'Identifies primary and long-tail keyword clusters, provides optimized title/meta tags, and recommends high-ROI supporting landing pages.',
    color: 'text-emerald-400 bg-emerald-500/10 border-emerald-500/20',
  },
  {
    icon: Users,
    title: 'Target Audience Segmentation',
    description: 'Profiles primary decision makers, secondary influencers, vertical industries, and pain point requirement tables.',
    color: 'text-pink-400 bg-pink-500/10 border-pink-500/20',
  },
  {
    icon: ShieldAlert,
    title: 'Multi-Layer SSRF Defense',
    description: 'Every analyzed URL is screened against private IPv4, IPv6, loopback, and cloud instance metadata (AWS/GCP/Azure) with hop-by-hop tracking.',
    color: 'text-amber-400 bg-amber-500/10 border-amber-500/20',
  },
  {
    icon: Cpu,
    title: 'Pydantic v2 Schema Enforcement',
    description: 'Zero hallucinated formats. All LLM responses are constrained to native JSON output and validated through strict type models.',
    color: 'text-violet-400 bg-violet-500/10 border-violet-500/20',
  },
];

export const FeaturesSection: React.FC = () => {
  return (
    <section id="features" className="py-20 border-t border-slate-800/80 bg-slate-950/40">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="text-center max-w-2xl mx-auto mb-16">
          <span className="text-xs uppercase tracking-wider text-indigo-400 font-bold">Capabilities</span>
          <h2 className="text-3xl sm:text-4xl font-extrabold text-white tracking-tight mt-2">
            Engineered for Deep Competitive Clarity
          </h2>
          <p className="mt-3 text-slate-400 text-sm sm:text-base">
            From raw DOM extraction to structured strategic intelligence in seconds.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {FEATURES.map((item, idx) => {
            const Icon = item.icon;
            return (
              <div
                key={idx}
                className="rounded-2xl border border-slate-800/80 bg-slate-900/40 p-6 hover:border-slate-700 transition-all group"
              >
                <div className={`p-2.5 rounded-xl border w-fit mb-4 ${item.color}`}>
                  <Icon className="h-5 w-5" />
                </div>
                <h3 className="text-lg font-bold text-white tracking-tight mb-2 group-hover:text-indigo-300 transition-colors">
                  {item.title}
                </h3>
                <p className="text-xs text-slate-400 leading-relaxed">
                  {item.description}
                </p>
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
};
