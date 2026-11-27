'use client';

import React, { useState } from 'react';
import { Search, ArrowRight, Globe, ShieldCheck, Zap, Sparkles, AlertCircle } from 'lucide-react';

interface HeroSectionProps {
  onAnalyze: (url: string) => void;
  isLoading: boolean;
  initialUrl?: string;
}

const EXAMPLE_URLS = [
  { name: 'Flipkart', url: 'https://www.flipkart.com', category: 'E-Commerce' },
  { name: 'Stripe', url: 'https://stripe.com', category: 'FinTech' },
  { name: 'Linear', url: 'https://linear.app', category: 'Productivity' },
  { name: 'FastAPI', url: 'https://fastapi.tiangolo.com', category: 'Developer Tools' },
];

export const HeroSection: React.FC<HeroSectionProps> = ({ onAnalyze, isLoading, initialUrl = '' }) => {
  const [inputUrl, setInputUrl] = useState(initialUrl);
  const [validationError, setValidationError] = useState<string | null>(null);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const trimmed = inputUrl.trim();

    if (!trimmed) {
      setValidationError('Please enter a website URL to begin analysis.');
      return;
    }

    if (!trimmed.startsWith('http://') && !trimmed.startsWith('https://')) {
      setValidationError('URL must start with http:// or https:// (e.g. https://example.com)');
      return;
    }

    setValidationError(null);
    onAnalyze(trimmed);
  };

  const handleSelectExample = (url: string) => {
    setInputUrl(url);
    setValidationError(null);
    onAnalyze(url);
  };

  return (
    <section id="hero" className="relative overflow-hidden pt-12 pb-20 md:pt-20 md:pb-28">
      {/* Background Decorative Mesh & Radial Glow */}
      <div className="absolute inset-0 bg-grid-mesh pointer-events-none opacity-40" />
      <div className="absolute top-1/4 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[350px] bg-gradient-to-tr from-indigo-600/15 via-blue-600/15 to-violet-600/10 blur-[120px] rounded-full pointer-events-none" />

      <div className="relative mx-auto max-w-5xl px-4 sm:px-6 lg:px-8 text-center">
        {/* Badge */}
        <div className="inline-flex items-center gap-2 rounded-full border border-indigo-500/30 bg-indigo-500/10 px-3.5 py-1.5 text-xs font-medium text-indigo-300 mb-6 shadow-sm">
          <Sparkles className="h-3.5 w-3.5 text-indigo-400" />
          <span>Autonomous Competitive Intelligence & SEO Engine</span>
        </div>

        {/* Heading */}
        <h1 className="text-4xl sm:text-5xl lg:text-6xl font-extrabold tracking-tight text-white max-w-4xl mx-auto leading-[1.15]">
          Understand Any Website.{' '}
          <span className="bg-gradient-to-r from-blue-400 via-indigo-300 to-purple-400 bg-clip-text text-transparent">
            Discover Its Competitive Advantage.
          </span>
        </h1>

        {/* Description */}
        <p className="mt-6 text-lg sm:text-xl text-slate-300 max-w-2xl mx-auto leading-relaxed font-normal">
          AI-powered website intelligence that uncovers competitors, SEO opportunities, target audiences, and business insights from any website URL.
        </p>

        {/* Input Form */}
        <form onSubmit={handleSubmit} className="mt-10 max-w-3xl mx-auto">
          <div className="relative flex flex-col sm:flex-row items-stretch sm:items-center gap-2.5 rounded-2xl border border-slate-700/80 bg-slate-900/90 p-2 shadow-2xl backdrop-blur-xl transition-all focus-within:border-indigo-500/80 focus-within:ring-4 focus-within:ring-indigo-500/20">
            <div className="flex flex-1 items-center gap-3 pl-3.5 py-1">
              <Globe className="h-5 w-5 text-indigo-400 flex-shrink-0" />
              <input
                type="text"
                value={inputUrl}
                onChange={(e) => {
                  setInputUrl(e.target.value);
                  if (validationError) setValidationError(null);
                }}
                disabled={isLoading}
                placeholder="https://example.com"
                className="w-full bg-transparent text-sm sm:text-base text-white placeholder-slate-500 focus:outline-none"
              />
            </div>

            <button
              type="submit"
              disabled={isLoading}
              className="inline-flex items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-blue-600 via-indigo-600 to-purple-600 px-6 py-3.5 text-sm font-semibold text-white shadow-lg shadow-indigo-600/30 hover:shadow-indigo-600/50 hover:brightness-110 active:scale-[0.98] transition-all disabled:opacity-60 disabled:cursor-not-allowed cursor-pointer"
            >
              {isLoading ? (
                <>
                  <div className="h-4 w-4 animate-spin rounded-full border-2 border-white border-t-transparent" />
                  <span>Analyzing...</span>
                </>
              ) : (
                <>
                  <span>Analyze Website</span>
                  <ArrowRight className="h-4 w-4" />
                </>
              )}
            </button>
          </div>

          {/* Validation Error Banner */}
          {validationError && (
            <div className="mt-3 flex items-center justify-center gap-2 text-xs font-medium text-rose-400">
              <AlertCircle className="h-3.5 w-3.5 flex-shrink-0" />
              <span>{validationError}</span>
            </div>
          )}
        </form>

        {/* Example URL Suggestions */}
        <div className="mt-6 flex flex-wrap items-center justify-center gap-2 text-xs text-slate-400">
          <span className="font-medium text-slate-500">Try real examples:</span>
          {EXAMPLE_URLS.map((item) => (
            <button
              key={item.url}
              type="button"
              disabled={isLoading}
              onClick={() => handleSelectExample(item.url)}
              className="inline-flex items-center gap-1.5 rounded-lg border border-slate-800 bg-slate-900/60 px-3 py-1.5 text-slate-300 hover:border-slate-700 hover:bg-slate-800 hover:text-white transition-all cursor-pointer"
            >
              <span className="font-semibold text-white">{item.name}</span>
              <span className="text-[10px] text-slate-500">({item.category})</span>
            </button>
          ))}
        </div>

        {/* Feature Highlights Pills */}
        <div className="mt-14 grid grid-cols-1 sm:grid-cols-3 gap-4 max-w-3xl mx-auto pt-8 border-t border-slate-800/60 text-left">
          <div className="flex items-start gap-3 p-3 rounded-xl border border-slate-800/40 bg-slate-900/30">
            <div className="p-2 rounded-lg bg-indigo-500/10 text-indigo-400">
              <ShieldCheck className="h-4 w-4" />
            </div>
            <div>
              <h3 className="text-xs font-semibold text-slate-200">SSRF-Protected</h3>
              <p className="text-[11px] text-slate-400 mt-0.5">Strict IP filtering & hop-by-hop verification</p>
            </div>
          </div>

          <div className="flex items-start gap-3 p-3 rounded-xl border border-slate-800/40 bg-slate-900/30">
            <div className="p-2 rounded-lg bg-blue-500/10 text-blue-400">
              <Zap className="h-4 w-4" />
            </div>
            <div>
              <h3 className="text-xs font-semibold text-slate-200">5-Section Intelligence</h3>
              <p className="text-[11px] text-slate-400 mt-0.5">Competitors, SEO, Services, Audiences & Queries</p>
            </div>
          </div>

          <div className="flex items-start gap-3 p-3 rounded-xl border border-slate-800/40 bg-slate-900/30">
            <div className="p-2 rounded-lg bg-violet-500/10 text-violet-400">
              <Sparkles className="h-4 w-4" />
            </div>
            <div>
              <h3 className="text-xs font-semibold text-slate-200">Zero Hallucinated Metrics</h3>
              <p className="text-[11px] text-slate-400 mt-0.5">Authentic extraction without fake volume numbers</p>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
};
