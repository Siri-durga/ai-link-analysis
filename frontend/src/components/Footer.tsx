'use client';

import React from 'react';
import { Sparkles, ExternalLink, ShieldCheck } from 'lucide-react';

export const Footer: React.FC = () => {
  return (
    <footer className="border-t border-slate-800 bg-[#070B12] py-12 text-slate-400 text-xs">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 flex flex-col sm:flex-row items-center justify-between gap-6">
        <div className="flex items-center gap-2.5">
          <div className="flex h-7 w-7 items-center justify-center rounded-lg bg-indigo-600 text-white">
            <Sparkles className="h-4 w-4" />
          </div>
          <span className="font-bold text-white text-sm">LinkLens AI</span>
          <span className="text-slate-600">|</span>
          <span>Autonomous Website Intelligence</span>
        </div>

        <div className="flex flex-wrap items-center gap-6">
          <a
            href="https://ai-link-analysis-4jqt.onrender.com/docs"
            target="_blank"
            rel="noopener noreferrer"
            className="hover:text-white transition-colors flex items-center gap-1"
          >
            <span>FastAPI Docs</span>
            <ExternalLink className="h-3 w-3" />
          </a>

          <a
            href="https://ai-link-analysis-4jqt.onrender.com/health"
            target="_blank"
            rel="noopener noreferrer"
            className="hover:text-white transition-colors flex items-center gap-1"
          >
            <span>Health Check</span>
            <ExternalLink className="h-3 w-3" />
          </a>

          <span className="text-slate-500">
            Powered by FastAPI & Google Gemini
          </span>
        </div>
      </div>
    </footer>
  );
};
