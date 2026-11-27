'use client';

import React from 'react';
import { AlertCircle } from 'lucide-react';

interface DisclaimerSectionProps {
  disclaimerText: string;
}

export const DisclaimerSection: React.FC<DisclaimerSectionProps> = ({ disclaimerText }) => {
  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900/40 p-5 backdrop-blur-md">
      <div className="flex items-start gap-3">
        <AlertCircle className="h-5 w-5 text-indigo-400 flex-shrink-0 mt-0.5" />
        <div className="text-xs text-slate-300 leading-relaxed">
          <span className="font-bold text-white block mb-0.5">Disclaimer & Integrity Standard:</span>
          <p>{disclaimerText}</p>
        </div>
      </div>
    </div>
  );
};
