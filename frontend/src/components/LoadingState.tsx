'use client';

import React, { useEffect, useState } from 'react';
import { Globe, Search, Layers, Compass, Cpu, Server, CheckCircle2 } from 'lucide-react';

interface LoadingStateProps {
  url: string;
}

const STEPS = [
  { label: 'Connecting to website...', icon: Globe, detail: 'Initiating SSRF-safe connection and validating DNS hops' },
  { label: 'Extracting website information...', icon: Search, detail: 'Parsing headings, meta tags, OpenGraph schemas, and subpages' },
  { label: 'Analyzing competitors...', icon: Compass, detail: 'Identifying category rivals, strengths, weaknesses, and market opportunities' },
  { label: 'Generating SEO insights...', icon: Layers, detail: 'Formulating high-intent search queries and title/meta recommendations' },
  { label: 'Preparing intelligence report...', icon: Cpu, detail: 'Validating response against Pydantic schema and structuring metrics' },
];

export const LoadingState: React.FC<LoadingStateProps> = ({ url }) => {
  const [currentStepIndex, setCurrentStepIndex] = useState(0);
  const [elapsedSeconds, setElapsedSeconds] = useState(0);

  // Progressive step animation
  useEffect(() => {
    const timer = setInterval(() => {
      setElapsedSeconds((prev) => prev + 1);
    }, 1000);

    const stepTimer = setInterval(() => {
      setCurrentStepIndex((prev) => (prev < STEPS.length - 1 ? prev + 1 : prev));
    }, 3800);

    return () => {
      clearInterval(timer);
      clearInterval(stepTimer);
    };
  }, []);

  return (
    <div className="mx-auto max-w-2xl px-4 py-16 text-center">
      <div className="relative mx-auto flex h-20 w-20 items-center justify-center rounded-3xl bg-indigo-500/10 border border-indigo-500/30 p-2 shadow-xl shadow-indigo-500/10">
        <div className="absolute inset-0 rounded-3xl bg-indigo-500/20 blur-xl animate-pulse" />
        <Server className="h-10 w-10 text-indigo-400 animate-bounce" />
      </div>

      <h2 className="mt-6 text-2xl font-bold tracking-tight text-white">
        Analyzing <span className="text-indigo-400">{url}</span>
      </h2>
      <p className="mt-2 text-sm text-slate-400">
        Our intelligence pipeline is inspecting the website content and synthesizing market data.
      </p>

      {/* Step Checklist */}
      <div className="mt-10 space-y-3 text-left max-w-md mx-auto">
        {STEPS.map((step, idx) => {
          const isDone = idx < currentStepIndex;
          const isCurrent = idx === currentStepIndex;
          const Icon = step.icon;

          return (
            <div
              key={step.label}
              className={`flex items-start gap-3.5 p-3.5 rounded-xl border transition-all duration-300 ${
                isCurrent
                  ? 'border-indigo-500/50 bg-indigo-500/10 shadow-lg shadow-indigo-500/5'
                  : isDone
                  ? 'border-emerald-500/30 bg-emerald-500/5 opacity-80'
                  : 'border-slate-800/40 bg-slate-900/30 opacity-40'
              }`}
            >
              <div className="mt-0.5">
                {isDone ? (
                  <CheckCircle2 className="h-5 w-5 text-emerald-400" />
                ) : isCurrent ? (
                  <div className="h-5 w-5 flex items-center justify-center">
                    <div className="h-4 w-4 animate-spin rounded-full border-2 border-indigo-400 border-t-transparent" />
                  </div>
                ) : (
                  <Icon className="h-5 w-5 text-slate-500" />
                )}
              </div>
              <div className="flex-1">
                <p className={`text-sm font-semibold ${isCurrent ? 'text-indigo-200' : isDone ? 'text-slate-200' : 'text-slate-400'}`}>
                  {step.label}
                </p>
                <p className="text-xs text-slate-400 mt-0.5">{step.detail}</p>
              </div>
            </div>
          );
        })}
      </div>

      {/* Render Cold-start note */}
      <div className="mt-8 mx-auto max-w-md rounded-xl border border-amber-500/20 bg-amber-500/5 p-4 text-xs text-amber-300/90 text-left">
        <p className="font-semibold flex items-center gap-1.5">
          <span>⚡ Cloud Instance Notice:</span>
        </p>
        <p className="mt-1 leading-relaxed text-amber-200/80">
          The backend runs on Render. If spinning up from a cold start, initial extraction may take 15–30 seconds. Elapsed time: <span className="font-mono font-bold text-amber-300">{elapsedSeconds}s</span>. Subsequent queries for the same site are served instantly via TTL cache.
        </p>
      </div>
    </div>
  );
};
